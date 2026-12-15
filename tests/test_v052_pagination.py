import asyncio
import json

import httpx
import pytest

from json_api_forge import AsyncForgeClient, ForgeClient, ForgeHTTPError, RetryPolicy


def traverse(handler, *, asynchronous=False, **kwargs):
    if asynchronous:

        async def run():
            async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
                return [item async for item in client.iter_items("p", "tasks", **kwargs)]

        return asyncio.run(run())
    with ForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
        return list(client.iter_items("p", "tasks", **kwargs))


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("mode", ["cursor", "offset"])
def test_bounded_lazy_traversal_preserves_filters(asynchronous, mode):
    seen = []
    params = {"status": "todo"}

    def handler(request):
        seen.append(dict(request.url.params))
        offset = int(request.url.params.get("offset", request.url.params.get("cursor", "0")))
        limit = int(request.url.params["limit"])
        items = [{"id": n} for n in range(offset, min(offset + limit, 8))]
        return httpx.Response(200, json={"items": items, "has_more": True, "next_cursor": str(offset + len(items))})

    items = traverse(handler, asynchronous=asynchronous, params=params, page_size=2, max_items=5, pagination=mode)
    assert [item["id"] for item in items] == list(range(5))
    assert [query["limit"] for query in seen] == ["2", "2", "1"]
    assert all(query["status"] == "todo" for query in seen)
    assert all(("offset" in query) == (mode == "offset") for query in seen)
    assert params == {"status": "todo"}


@pytest.mark.parametrize("asynchronous", [False, True])
def test_cursor_short_page_is_not_final_and_can_resume(asynchronous):
    pages = iter(
        [
            {"items": [{"id": 2}], "has_more": True, "next_cursor": "opaque&+="},
            {"items": [{"id": 3}], "has_more": False, "next_cursor": None},
        ]
    )
    seen = []

    def handler(request):
        seen.append(request.url.params.get("cursor"))
        return httpx.Response(200, json=next(pages))

    assert traverse(handler, asynchronous=asynchronous, pagination="cursor", params={"cursor": "start"}) == [{"id": 2}, {"id": 3}]
    assert seen == ["start", "opaque&+="]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"items": [1]},
        {"items": [{}, {}]},
        {"items": [], "has_more": True, "next_cursor": "a"},
        {"items": [{}], "has_more": 1, "next_cursor": "a"},
        {"items": [{}], "has_more": True, "next_cursor": "start"},
        {"items": [{}], "has_more": True, "next_cursor": "bad\n"},
        {"items": [{}], "has_more": False, "next_cursor": "a"},
    ],
)
@pytest.mark.parametrize("asynchronous", [False, True])
def test_malformed_cursor_pages_fail_before_yielding(payload, asynchronous):
    with pytest.raises(ForgeHTTPError) as error:
        traverse(
            lambda _: httpx.Response(200, json=payload, headers={"X-Request-ID": "bad-page"}),
            asynchronous=asynchronous,
            pagination="cursor",
            params={"cursor": "start"},
            page_size=1,
        )
    assert error.value.request_id == "bad-page"


def test_cursor_cycles_are_rejected():
    pages = iter([{"items": [{}], "has_more": True, "next_cursor": value} for value in ["a", "b", "a"]])
    with pytest.raises(ForgeHTTPError, match="advance"):
        traverse(lambda _: httpx.Response(200, json=next(pages)), pagination="cursor")


@pytest.mark.parametrize(
    "options",
    [
        {"page_size": True},
        {"max_items": 0},
        {"pagination": "unknown"},
        {"pagination": "cursor", "params": {"sort": "id"}},
        {"pagination": "cursor", "params": {"offset": 0}},
        {"params": {"cursor": "start"}},
        {"params": {"offset": -1}},
        {"pagination": "cursor", "params": {"cursor": None}},
    ],
)
def test_bad_pagination_options_do_not_send_requests(options):
    def handler(_):
        pytest.fail("invalid options reached the server")

    with pytest.raises(ValueError):
        traverse(handler, **options)


@pytest.mark.parametrize("asynchronous", [False, True])
def test_early_stop_does_not_prefetch(asynchronous):
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"items": [{"id": 1}], "has_more": True, "next_cursor": "a"})

    if asynchronous:

        async def run():
            async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
                iterator = client.iter_items("p", "tasks", pagination="cursor")
                assert await anext(iterator) == {"id": 1}
                await iterator.aclose()

        asyncio.run(run())
    else:
        with ForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
            iterator = client.iter_items("p", "tasks", pagination="cursor")
            assert next(iterator) == {"id": 1}
            iterator.close()
    assert len(seen) == 1


@pytest.mark.parametrize("asynchronous", [False, True])
def test_atomic_batch_body_and_no_unsafe_replay(asynchronous):
    seen = []

    def handler(request):
        seen.append(request)
        assert json.loads(request.content) == [{"title": "a"}, {"title": "b", "priority": 3}]
        assert request.url.path == "/api/p/v1/tasks/_batch"
        return httpx.Response(503, json={"detail": "busy"})

    async def run():
        async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handler), retry_policy=RetryPolicy()) as client:
            await client.batch_create_items("p", "tasks", [{"title": "a"}, {"title": "b", "priority": 3}])

    with pytest.raises(ForgeHTTPError):
        if asynchronous:
            asyncio.run(run())
        else:
            with ForgeClient("https://forge.test", transport=httpx.MockTransport(handler), retry_policy=RetryPolicy()) as client:
                client.batch_create_items("p", "tasks", [{"title": "a"}, {"title": "b", "priority": 3}])
    assert len(seen) == 1


@pytest.mark.parametrize("payloads", [[], [None], "bad", [{}] * 5001, iter([{}])])
def test_invalid_batches_are_rejected(payloads):
    with ForgeClient("https://forge.test") as client, pytest.raises(ValueError):
        client.batch_create_items("p", "tasks", payloads)


def test_starting_offset_and_empty_final_cursor():
    def handler(request):
        assert request.url.params["offset"] == "4"
        return httpx.Response(200, json={"items": [{"id": 4}]})

    assert traverse(handler, params={"offset": 4}) == [{"id": 4}]
    assert traverse(lambda _: httpx.Response(200, json={"items": [], "has_more": False, "next_cursor": None}), pagination="cursor") == []


def test_async_traversal_cancellation_propagates():
    async def run():
        started = asyncio.Event()

        async def handler(_):
            started.set()
            await asyncio.Future()

        async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:

            async def collect():
                return [item async for item in client.iter_items("p", "tasks")]

            task = asyncio.create_task(collect())
            await started.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

    asyncio.run(run())


@pytest.mark.parametrize("asynchronous", [False, True])
def test_server_page_size_cap_does_not_truncate_offset_results(asynchronous):
    def handler(request):
        offset = int(request.url.params["offset"])
        limit = min(2, int(request.url.params["limit"]))
        return httpx.Response(200, json={"items": [{"id": n} for n in range(offset, min(offset + limit, 5))], "limit": limit})

    assert traverse(handler, asynchronous=asynchronous, page_size=100) == [{"id": n} for n in range(5)]


@pytest.mark.parametrize("limit", [0, True, "1", 101])
def test_invalid_effective_page_limit_fails(limit):
    with pytest.raises(ForgeHTTPError, match="effective limit"):
        traverse(lambda _: httpx.Response(200, json={"items": [], "limit": limit}))


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "payload",
    [
        {"items": [{}], "offset": 0},
        {"items": [{}], "offset": True},
        {"items": [{}], "offset": "1"},
        {"items": [{}], "total": 1},
        {"items": [], "total": True},
        {"items": [], "total": -1},
        {"items": [], "total": None},
        {"items": [], "total": 2},
        {"items": [], "has_more": True},
        {"items": [{}], "has_more": 1},
        {"items": [{}], "total": 2, "has_more": True},
        {"items": [{}], "total": 3, "has_more": False},
    ],
)
def test_offset_metadata_must_match_request_and_rows(payload, asynchronous):
    def handler(_):
        return httpx.Response(200, json=payload, headers={"X-Request-ID": "bad-offset"})

    with pytest.raises(ForgeHTTPError) as error:
        traverse(handler, asynchronous=asynchronous, params={"offset": 1}, max_items=1)
    assert error.value.request_id == "bad-offset"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("field", ["total", "has_more"])
def test_offset_continuation_handles_short_and_full_pages(field, asynchronous):
    offsets = []

    def handler(request):
        offset = int(request.url.params["offset"])
        offsets.append(offset)
        assert offset in (1, 2)
        rows = [{"id": 1}] if offset == 1 else [{"id": 2}, {"id": 3}]
        return httpx.Response(200, json={"items": rows, "offset": offset, field: 4 if field == "total" else offset == 1})

    assert traverse(handler, asynchronous=asynchronous, params={"offset": 1}, page_size=2) == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert offsets == [1, 2]


@pytest.mark.parametrize("asynchronous", [False, True])
def test_offset_beyond_total_is_empty(asynchronous):
    assert (
        traverse(
            lambda _: httpx.Response(200, json={"items": [], "offset": 5, "total": 3}),
            asynchronous=asynchronous,
            params={"offset": 5},
        )
        == []
    )


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("mode", ["offset", "cursor"])
def test_multi_value_filters_are_snapshotted_on_first_fetch(asynchronous, mode):
    params = {"tag": ["a", "b"]}
    seen = []

    def handler(request):
        seen.append(request.url.params.get_list("tag"))
        params["tag"].append("c")
        more = len(seen) == 1
        return httpx.Response(200, json={"items": [{}], "has_more": more, "next_cursor": "next" if more else None})

    assert traverse(handler, asynchronous=asynchronous, pagination=mode, params=params, page_size=1) == [{}, {}]
    assert seen == [["a", "b"], ["a", "b"]]


@pytest.mark.parametrize("asynchronous", [False, True])
def test_httpx_query_params_keep_repeated_filters(asynchronous):
    params = httpx.QueryParams("tag=a&tag=b")

    def handler(request):
        assert request.url.params.get_list("tag") == ["a", "b"]
        return httpx.Response(200, json={"items": []})

    assert traverse(handler, asynchronous=asynchronous, params=params) == []


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("mode", ["offset", "cursor"])
def test_page_budget_stops_before_fetch_and_exposes_resume_position(asynchronous, mode):
    import json_api_forge as sdk

    calls = []

    def handler(request):
        calls.append(request.url.params)
        n = len(calls)
        return httpx.Response(200, json={"items": [{"id": n}], "has_more": n < 3, "next_cursor": f"opaque-{n}" if n < 3 else None})

    with pytest.raises(sdk.ForgePaginationLimit) as error:
        traverse(handler, asynchronous=asynchronous, pagination=mode, max_pages=2)
    assert len(calls) == 2
    assert error.value.reason == "max_pages"
    assert "opaque" not in str(error.value)
    resume = {"cursor": "opaque-2"} if mode == "cursor" else {"offset": 2}
    assert error.value.resume_params == resume
    assert traverse(handler, asynchronous=asynchronous, params=resume, pagination=mode, max_pages=1) == [{"id": 3}]
    assert calls[-1][mode] == str(resume[mode])


@pytest.mark.parametrize("asynchronous", [False, True])
def test_late_page_is_not_consumed(monkeypatch, asynchronous):
    import json_api_forge as sdk

    clock = [10.0]
    monkeypatch.setattr(sdk.pagination, "monotonic", lambda: clock[0])

    def handler(request):
        clock[0] += 1
        return httpx.Response(200, json={"items": [{"id": 1}]})

    with pytest.raises(sdk.ForgePaginationLimit) as error:
        traverse(handler, asynchronous=asynchronous, traversal_timeout=1, params={"offset": 42})
    assert error.value.reason == "traversal_timeout"
    assert error.value.resume_params == {"offset": 42}


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_pages": True},
        {"max_pages": 0},
        {"max_pages": 1.5},
        {"traversal_timeout": False},
        {"traversal_timeout": float("nan")},
        {"traversal_timeout": float("inf")},
        {"traversal_timeout": -1},
    ],
)
def test_invalid_traversal_budget_never_sends(kwargs):
    with pytest.raises(ValueError):
        traverse(lambda request: pytest.fail("unexpected request"), **kwargs)


def test_paused_consumer_reaches_deadline_before_next_page(monkeypatch):
    import json_api_forge as sdk

    clock = [0.0]
    monkeypatch.setattr(sdk.pagination, "monotonic", lambda: clock[0])
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"items": [{"id": 1}], "has_more": True, "next_cursor": "opaque"})

    with ForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
        items = client.iter_items("p", "tasks", pagination="cursor", traversal_timeout=2)
        assert next(items) == {"id": 1}
        clock[0] = 2
        with pytest.raises(sdk.ForgePaginationLimit) as error:
            next(items)
        assert error.value.resume_params == {"cursor": "opaque"}
        assert len(calls) == 1


def collect_pages(handler, asynchronous, *, url="https://forge.test", project="p", resource="tasks", **kwargs):
    if asynchronous:

        async def run():
            async with AsyncForgeClient(url, transport=httpx.MockTransport(handler)) as client:
                return [page async for page in client.iter_pages(project, resource, **kwargs)]

        return asyncio.run(run())
    with ForgeClient(url, transport=httpx.MockTransport(handler)) as client:
        return list(client.iter_pages(project, resource, **kwargs))


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("mode", ["offset", "cursor"])
def test_resume_committed_page_across_clients(asynchronous, mode):
    seen = []

    def handler(request):
        seen.append(request.url.params.get(mode))
        first = len(seen) == 1
        return httpx.Response(200, json={"items": [{"id": len(seen)}], "has_more": first, "next_cursor": "next.a+&" if first else None})

    (first,) = collect_pages(handler, asynchronous, pagination=mode, max_items=1, params={"tag": ["x", "y"], "status": "private"})
    assert first.items == [{"id": 1}]
    assert first.checkpoint and "private" not in first.checkpoint
    assert "next.a+&" not in repr(first)
    assert len(seen) == 1
    saved = json.loads(json.dumps(first.checkpoint))
    (last,) = collect_pages(handler, not asynchronous, pagination=mode, params={"status": "private", "tag": ["x", "y"]}, checkpoint=saved)
    assert last.items == [{"id": 2}]
    assert last.checkpoint is None
    assert seen == (["0", "1"] if mode == "offset" else [None, "next.a+&"])


@pytest.mark.parametrize("asynchronous", [False, True])
def test_checkpoint_mismatch_fails_before_fetch(asynchronous):
    def fail(_):
        pytest.fail("checkpoint mismatch sent a request")

    params = {"sort": "name", "tag": ["x", "y"]}
    (first,) = collect_pages(
        lambda _: httpx.Response(200, json={"items": [{}], "has_more": True}), asynchronous, params=params, max_items=1
    )
    saved = first.checkpoint
    for changed in [
        {"url": "https://other.test"},
        {"project": "other"},
        {"resource": "other"},
        {"pagination": "cursor", "params": {}},
        {"params": {**params, "tag": ["y", "x"]}},
        {"params": {**params, "sort": "-name"}},
        {"params": {**params, "offset": 1}},
        {"checkpoint": saved + "0"},
        {"checkpoint": ""},
        {"checkpoint": "x" * 9000},
    ]:
        with pytest.raises(ValueError, match="checkpoint"):
            collect_pages(fail, asynchronous, **{"params": params, "checkpoint": saved, **changed})


@pytest.mark.parametrize("asynchronous", [False, True])
def test_interrupted_page_iterator_never_prefetches(asynchronous):
    seen = []

    def handler(request):
        offset = int(request.url.params["offset"])
        seen.append(offset)
        return httpx.Response(200, json={"items": [{"id": offset}], "total": 2})

    if asynchronous:

        async def run():
            async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
                pages = client.iter_pages("p", "tasks")
                first = await anext(pages)
                await pages.aclose()
                return first

        first = asyncio.run(run())
    else:
        with ForgeClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
            pages = client.iter_pages("p", "tasks")
            first = next(pages)
            pages.close()
    assert seen == [0]
    (last,) = collect_pages(handler, asynchronous, checkpoint=first.checkpoint)
    assert first.items + last.items == [{"id": 0}, {"id": 1}]
    assert last.checkpoint is None
    assert seen == [0, 1]
