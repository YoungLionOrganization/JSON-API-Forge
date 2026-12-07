from __future__ import annotations

import json

import pytest

from framework.config import load_config, load_config_resilient


def write_project(directory, slug, *, manifest_name="app.json"):
    directory.mkdir()
    (directory / manifest_name).write_text(
        json.dumps({"slug": slug, "name": slug, "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}}}),
        encoding="utf-8",
    )


def test_project_names_are_casefolded_before_route_ownership(tmp_path):
    write_project(tmp_path / "Notes", "notes-one")
    if (tmp_path / "notes").exists():
        pytest.skip("case-insensitive filesystem prevents creating the collision")
    write_project(tmp_path / "notes", "notes-two")
    write_project(tmp_path / "Healthy", "healthy")
    with pytest.raises(RuntimeError, match="project directory collision"):
        load_config(tmp_path)
    config, issues = load_config_resilient(tmp_path)
    assert [project.slug for project in config.projects] == ["healthy"]
    assert issues == {"Notes": "ConfigurationPathCollision", "notes": "ConfigurationPathCollision"}


def test_fragment_case_collision_is_rejected_not_merged(tmp_path):
    project = tmp_path / "Notes"
    write_project(project, "notes")
    config = project / "config"
    config.mkdir()
    (config / "10-Security.json").write_text("{}", encoding="utf-8")
    if (config / "10-security.json").exists():
        pytest.skip("case-insensitive filesystem prevents creating the collision")
    (config / "10-security.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="configuration fragment collision"):
        load_config(tmp_path)
    loaded, issues = load_config_resilient(tmp_path)
    assert not loaded.projects and "Notes" in issues


def test_noncanonical_manifest_name_is_rejected_consistently(tmp_path):
    write_project(tmp_path / "Notes", "notes", manifest_name="APP.JSON")
    with pytest.raises(RuntimeError, match="canonical lowercase"):
        load_config(tmp_path)
    loaded, issues = load_config_resilient(tmp_path)
    assert not loaded.projects and "Notes" in issues


def test_noncanonical_fragment_extension_is_rejected(tmp_path):
    project = tmp_path / "Notes"
    write_project(project, "notes")
    config = project / "config"
    config.mkdir()
    (config / "10-settings.JSON").write_text("{}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="lowercase .json extension"):
        load_config(tmp_path)


def test_portable_mixed_case_fragment_stem_remains_supported(tmp_path):
    project = tmp_path / "Notes"
    write_project(project, "notes")
    config = project / "config"
    config.mkdir()
    (config / "10-Settings.json").write_text('{"audit_enabled": false}', encoding="utf-8")
    assert load_config(tmp_path).projects[0].audit_enabled is False
