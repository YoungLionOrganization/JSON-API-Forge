import json

import pytest

from framework.config import load_config, load_config_resilient


@pytest.mark.parametrize(
    "section,entry,field",
    [
        ("resources", {"table": "items", "path": "items"}, "create_schema"),
        ("resources", {"table": "items", "path": "items"}, "update_schema"),
        ("mongo_resources", {"collection": "items", "path": "items"}, "create_schema"),
        ("mongo_resources", {"collection": "items", "path": "items"}, "update_schema"),
        ("operations", {"name": "list", "public": True, "statements": [{"sql": "SELECT 1", "mode": "scalar"}]}, "input_schema"),
        ("custom_endpoints", {"path": "items", "public": True, "handler": "hooks.items:run"}, "input_schema"),
        ("webhook_docs", {"name": "order"}, "payload_schema"),
    ],
)
def test_declared_schema_checked_after_merge_without_echoing_invalid_value(tmp_path, section, entry, field):
    project = tmp_path / "Notes"
    config = project / "config"
    config.mkdir(parents=True)
    manifest = {"name": "Notes", "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}}}
    (project / "app.json").write_text(json.dumps(manifest), encoding="utf-8")
    fragment = config / "01-schema.json"

    def write_schema(kind):
        schema = {"type": "object", "properties": {"count": {"type": kind}}, "required": ["count"]}
        fragment.write_text(json.dumps({section: [{**entry, field: schema}]}), encoding="utf-8")

    write_schema("private-invalid-value")
    with pytest.raises(RuntimeError) as error:
        load_config(tmp_path)
    assert f"{section}.0.{field}" in str(error.value)
    assert "properties.count.type" in str(error.value)
    assert "private-invalid-value" not in str(error.value)
    forge, issues = load_config_resilient(tmp_path)
    assert not forge.projects and issues == {"Notes": "RuntimeError"}
    write_schema("integer")
    assert [p.slug for p in load_config(tmp_path).projects] == ["notes"]
