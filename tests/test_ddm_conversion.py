import httpx
import pytest

from json_api_forge import AsyncForgeClient, ForgeClient, ForgeIntegrationError
from json_api_forge.integrations import AsyncDDMForgeClient, YoungLionForgeClient, ddm


class Adapter:
    def __init__(self, value):
        self.value = value

    def to_dict(self):
        return self.value


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("payload", [{1: "first", "1": "last"}, {"nested": [Adapter({None: 1})]}])
async def test_ambiguous_keys_rejected_before_io(asynchronous, payload):
    transport = httpx.MockTransport(lambda request: pytest.fail("ambiguous payload dispatched"))
    with pytest.raises(ForgeIntegrationError, match="string"):
        if asynchronous:
            async with AsyncDDMForgeClient(AsyncForgeClient("https://forge.test", transport=transport)) as client:
                await client.call_operation("p", "save", payload)
        else:
            with YoungLionForgeClient(ForgeClient("https://forge.test", transport=transport)) as client:
                client.create_item("p", "items", payload)


def test_active_path_cycles_do_not_reject_shared_values():
    shared = Adapter({"n": (1, None, True)})
    assert ddm._plain([shared, shared]) == [{"n": [1, None, True]}] * 2
    items = []
    items.append(items)
    mapping = {"items": []}
    mapping["items"].append(mapping)
    left = Adapter(None)
    left.value = Adapter(left)
    for cyclic in (items, mapping, left):
        with pytest.raises(ForgeIntegrationError, match="cycle"):
            ddm._plain(cyclic)


def test_conversion_budgets(monkeypatch):
    monkeypatch.setattr(ddm, "_MAX_DEPTH", 2)
    assert ddm._plain([[0]]) == [[0]]
    with pytest.raises(ForgeIntegrationError, match="depth"):
        ddm._plain([[[0]]])
    monkeypatch.setattr(ddm, "_MAX_ITEMS", 3)
    assert ddm._plain([0, 1]) == [0, 1]
    with pytest.raises(ForgeIntegrationError, match="item"):
        ddm._plain([0, 1, 2])
    monkeypatch.setattr(ddm, "_MAX_TEXT_BYTES", 4)
    assert ddm._plain({"é": "é"}) == {"é": "é"}
    with pytest.raises(ForgeIntegrationError, match="byte"):
        ddm._plain({"é": "éx"})


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), b"raw", object(), "\ud800"])
def test_unsupported_values_are_typed_errors(bad):
    with pytest.raises(ForgeIntegrationError):
        ddm._plain({"value": bad})


def test_adapters_that_keep_generating_children_are_bounded():
    class Fresh:
        def to_dict(self):
            return Fresh()

    class Recursive:
        def to_dict(self):
            return self.to_dict()

    with pytest.raises(ForgeIntegrationError, match="depth"):
        ddm._plain(Fresh())
    with pytest.raises(ForgeIntegrationError, match="recursion"):
        ddm._plain(Recursive())


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "raw,kind",
    [
        ('{"value":null}', "object"),
        ('{"value":[1]}', "object"),
        ('[1,{"value":false}]', "array"),
        ('"hello"', "string"),
        ("false", "boolean"),
        ("0", "number"),
        ("1.5", "number"),
        ("null", "null"),
    ],
)
async def test_response_root_and_metadata(monkeypatch, asynchronous, raw, kind):
    import json

    from json_api_forge import ForgeResponse

    monkeypatch.setattr(ddm, "_ddm_type", lambda: Adapter)
    headers = {"X-Request-ID": "saved", "X-Forge-Cache": "hit", "X-Forge-Idempotent-Replay": "true", "Content-Type": "application/json"}
    transport = httpx.MockTransport(lambda _: httpx.Response(201, content=raw, headers=headers))
    if asynchronous:
        async with AsyncDDMForgeClient(AsyncForgeClient("https://forge.test", transport=transport)) as client:
            response = await client.call_operation("p", "op", {})
    else:
        with YoungLionForgeClient.connect("https://forge.test", transport=transport) as client:
            response = client.call_operation("p", "op", {})

    value = json.loads(raw)
    assert isinstance(response, ForgeResponse)
    assert response.root_kind == kind
    assert response.data.to_dict() == (value if kind == "object" else {"value": value})
    assert response.to_json_value() == value
    assert type(response.to_json_value()) is type(value)
    assert (response.status_code, response.request_id, response.cache_status, response.idempotent_replay) == (201, "saved", "hit", True)


async def test_younglion_crud_matches_sync_transport_and_lifecycle(monkeypatch):
    import json

    from json_api_forge import ForgeHTTPError
    from json_api_forge.integrations import AsyncYoungLionForgeClient

    monkeypatch.setattr(ddm, "_ddm_type", lambda: Adapter)
    calls = []

    def handle(request):
        calls.append(
            (
                request.method,
                request.url.raw_path,
                json.loads(request.content) if request.content else None,
                request.headers.get("Idempotency-Key"),
            )
        )
        if request.url.path.endswith("/missing"):
            return httpx.Response(404, json={"detail": "missing"}, headers={"X-Request-ID": "missing"})
        return httpx.Response(200, json={"ok": True}, headers={"X-Request-ID": "ok"})

    args = ("demo", "nested/tasks")
    value = Adapter({"a": Adapter({"b": 1})})
    with YoungLionForgeClient.connect("https://forge.test", transport=httpx.MockTransport(handle)) as sync:
        expected = [
            sync.create_item(*args, value, idempotency_key="test"),
            sync.list_items(*args, params={"filter": "todo"}),
            sync.get_item(*args, "a b"),
            sync.update_item(*args, "1", value),
            sync.update_item(*args, "1", value, replace=True),
            sync.delete_item(*args, "1"),
        ]
        with pytest.raises(ForgeHTTPError) as sync_error:
            sync.get_item(*args, "missing")
    assert sync.client._client.is_closed

    async with AsyncYoungLionForgeClient.connect("https://forge.test", transport=httpx.MockTransport(handle)) as client:
        actual = [
            await client.create_item(*args, value, idempotency_key="test"),
            await client.list_items(*args, params={"filter": "todo"}),
            await client.get_item(*args, "a b"),
            await client.update_item(*args, "1", value),
            await client.update_item(*args, "1", value, replace=True),
            await client.delete_item(*args, "1"),
        ]
        with pytest.raises(ForgeHTTPError) as async_error:
            await client.get_item(*args, "missing")
        with pytest.raises(ValueError):
            await client.delete_item(*args, "a/b")
        with pytest.raises(ForgeIntegrationError):
            await client.create_item(*args, {1: "invalid"})
    assert client.client._client.is_closed
    assert sync_error.value == async_error.value
    for left, right in zip(expected, actual, strict=True):
        assert left.to_json_value() == right.to_json_value() == {"ok": True}
        assert left.request_id == right.request_id == "ok"
    prefix = b"/api/demo/v1/nested/tasks"
    assert (
        calls[:7]
        == calls[7:]
        == [
            ("POST", prefix, {"a": {"b": 1}}, "test"),
            ("GET", prefix + b"?filter=todo", None, None),
            ("GET", prefix + b"/a%20b", None, None),
            ("PATCH", prefix + b"/1", {"a": {"b": 1}}, None),
            ("PUT", prefix + b"/1", {"a": {"b": 1}}, None),
            ("DELETE", prefix + b"/1", None, None),
            ("GET", prefix + b"/missing", None, None),
        ]
    )


async def test_cancelled_younglion_call_releases_owned_transport():
    import asyncio

    from json_api_forge.integrations import AsyncYoungLionForgeClient

    started = asyncio.Event()

    async def handle(_):
        started.set()
        await asyncio.Future()

    client = AsyncYoungLionForgeClient.connect("https://forge.test", transport=httpx.MockTransport(handle))

    async def fetch():
        async with client:
            await client.list_items("p", "tasks")

    task = asyncio.create_task(fetch())
    await asyncio.wait_for(started.wait(), timeout=2)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert client.client._client.is_closed
