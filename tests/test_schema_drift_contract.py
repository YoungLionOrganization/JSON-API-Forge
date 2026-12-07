from __future__ import annotations

from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from framework import schema
from framework.cli import main
from framework.config import ProjectConfig


def test_generated_schemas_match_checked_in_files():
    directory = Path(__file__).resolve().parents[1] / "schemas"
    assert schema.check_schemas(directory) == []


def test_schema_check_detects_missing_and_changed_model_without_writes(tmp_path, monkeypatch):
    directory = tmp_path / "schemas"
    assert len(schema.check_schemas(directory)) == 3
    assert not directory.exists()
    paths = schema.write_schemas(directory)
    original = {path: path.read_bytes() for path in paths}
    assert schema.check_schemas(directory) == []

    class ChangedProject(ProjectConfig):
        new_required_setting: str

    monkeypatch.setattr(schema, "ProjectConfig", ChangedProject)
    assert set(schema.check_schemas(directory)) == set(paths)
    with pytest.raises(SystemExit, match="Missing or stale generated schemas"):
        main(["--root", str(tmp_path), "schema", "--check"])
    assert {path: path.read_bytes() for path in paths} == original
    schema.write_schemas(directory)
    main(["--root", str(tmp_path), "schema", "--check"])


@pytest.mark.parametrize(
    ("data", "valid"),
    [
        ({"slug": "demo", "name": "Demo", "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}}}, True),
        ({"slug": "demo", "name": "Demo"}, False),
        ({"slug": "demo", "name": "Demo", "databases": [], "unknown": True}, False),
    ],
)
def test_project_schema_and_runtime_agree_on_structural_examples(data, valid):
    generated = schema.project_schema()
    Draft202012Validator.check_schema(generated)
    assert Draft202012Validator(generated).is_valid(data) is valid
    if valid:
        ProjectConfig.model_validate(data)
    else:
        with pytest.raises(ValidationError):
            ProjectConfig.model_validate(data)
