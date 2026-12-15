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
