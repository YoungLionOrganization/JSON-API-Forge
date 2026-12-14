import pytest
from pydantic import ValidationError

from framework.config import ProjectConfig
from framework.db import build_registry


def declarations(tmp_path):
    resource = {
        "table": "items",
        "auto_create": True,
        "columns": {
            "id": {"type": "integer", "primary_key": True, "nullable": False},
            "name": {"type": "string"},
        },
    }
    return {
        "slug": "shared",
        "name": "Shared",
        "databases": {"primary": {"url": f"sqlite+aiosqlite:///{tmp_path / 'shared.db'}"}},
        "resources": [dict(resource, path="public"), dict(resource, path="staff", hidden_fields=["name"])],
    }


@pytest.mark.parametrize("change", [{"type": "integer"}, {"unique": True}, {"nullable": False}, {"index": True}, {"max_length": 8}])
@pytest.mark.parametrize("reverse", [False, True])
def test_conflicting_declarations_are_invalid(tmp_path, change, reverse):
    data = declarations(tmp_path)
    staff = data["resources"][1]
    staff["columns"] = {**staff["columns"], "name": change}
    if reverse:
        data["resources"].reverse()
    with pytest.raises(ValidationError, match="Conflicting.*primary.*items"):
        ProjectConfig.model_validate(data)


@pytest.mark.asyncio
async def test_late_conflict_stops_before_ddl(tmp_path):
    project = ProjectConfig.model_validate(declarations(tmp_path))
    project.resources[1].columns["name"].unique = True
    with pytest.raises(ValueError, match="Conflicting.*primary.*items"):
        registry = await build_registry(project)
        await registry.dispose()
    assert not (tmp_path / "shared.db").exists()


@pytest.mark.asyncio
async def test_matching_declarations_allow_separate_policies(tmp_path):
    data = declarations(tmp_path)
    data["resources"].append(dict(data["resources"][0], path="old", enabled=False, columns={}))
    registry = await build_registry(ProjectConfig.model_validate(data))
    try:
        assert list(registry.tables) == [("primary", "items")]
        assert list(registry.tables["primary", "items"].c.keys()) == ["id", "name"]
    finally:
        await registry.dispose()
