from datetime import datetime, timezone

from sqlalchemy import insert

from framework.security import api_keys_table

ENDPOINT = "/api/test/v1/admin/api-keys"


def seed(client, count):
    async def populate():
        rows = [
            {
                "name": f"worker-{i}",
                "project_slug": "test" if i % 5 else "other",
                "prefix": "example",
                "key_hash": f"{i:064d}",
                "tenant_id": "north" if i % 2 else "south",
                "enabled": i % 3 != 0,
                "created_at": datetime.now(timezone.utc),
            }
            for i in range(1, count + 1)
        ]
        async with client.app.state.internal_engine.begin() as conn:
            await conn.execute(insert(api_keys_table), rows)

    client.portal.call(populate)


def test_bounded_inventory_and_stable_cursor(integration_client):
    client, admin, _, _ = integration_client
    headers = {"X-API-Key": admin}
    seed(client, 400)
    first = client.get(ENDPOINT, headers=headers)
    assert first.status_code == 200
    page = first.json()
    assert len(page["items"]) == 100
    assert admin not in first.text and "key_hash" not in first.text
    original = [f"worker-{i}" for i in range(400, 0, -1) if i % 5] + ["integration-admin"]
    assert client.post(ENDPOINT, headers=headers, json={"name": "later", "permissions": ["accounts.read"]}).status_code == 200
    names = []
    for _ in range(4):
        names.extend(item["name"] for item in page["items"])
        if not page["has_more"]:
            assert page["next_cursor"] is None
            break
        assert page["next_cursor"] == page["items"][-1]["id"]
        page = client.get(ENDPOINT, headers=headers, params={"cursor": page["next_cursor"]}).json()
    else:
        raise AssertionError("inventory did not terminate")
    assert names == original


def test_filters_apply_before_pagination_and_require_permission(integration_client):
    client, admin, _, _ = integration_client
    headers = {"X-API-Key": admin}
    seed(client, 45)
    params = {"enabled": "false", "tenant_id": "north", "limit": 3}
    first = client.get(ENDPOINT, headers=headers, params=params).json()
    assert [item["name"] for item in first["items"]] == ["worker-39", "worker-33", "worker-27"]
    second = client.get(ENDPOINT, headers=headers, params={**params, "cursor": first["next_cursor"]}).json()
    assert [item["name"] for item in second["items"]] == ["worker-21", "worker-9", "worker-3"]
    assert not second["has_more"] and second["next_cursor"] is None
    reader = client.post(ENDPOINT, headers=headers, json={"name": "reader", "permissions": ["accounts.read"]}).json()
    assert client.get(ENDPOINT, headers={"X-API-Key": reader["api_key"]}, params=params).status_code == 403
    assert client.get(ENDPOINT, params=params).status_code == 401


def test_inventory_rejects_invalid_bounds(integration_client):
    client, admin, _, _ = integration_client
    for params in [{"limit": 0}, {"limit": 201}, {"cursor": 0}, {"cursor": 2**63}, {"enabled": "unknown"}, {"tenant_id": "x" * 129}]:
        response = client.get(ENDPOINT, headers={"X-API-Key": admin}, params=params)
        assert response.status_code == 422
