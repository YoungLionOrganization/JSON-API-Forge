"""Project lookup and body limits must agree on path segment ownership."""

import json

import pytest
from pydantic import ValidationError

from framework.config import ForgeConfig, ProjectConfig, load_config, load_config_resilient
from framework.runtime import RuntimeManager


def project(slug, prefix, limit):
    return {
        "slug": slug,
        "name": slug,
        "api_prefix": prefix,
        "protection": {"max_request_body_bytes": limit},
        "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}},
    }


@pytest.mark.parametrize("reverse", [False, True])
def test_runtime_uses_longest_complete_prefix_for_both_lookups(reverse):
    projects = [project("parent", "a/", 1024), project("child", "/a/b/", 2048), project("neighbor", "/ab", 4096)]
    if reverse:
        projects.reverse()
    manager = RuntimeManager(ForgeConfig(projects=projects))
    for path, slug, limit in [
        ("/a", "parent", 1024),
        ("/a/", "parent", 1024),
        ("/a/b", "child", 2048),
        ("/a/b/items", "child", 2048),
        ("/a/beta", "parent", 1024),
        ("/ab/items", "neighbor", 4096),
    ]:
        assert manager.for_path(path) is manager.runtimes[slug]
        assert manager.body_limit_for_path(path) == limit
    for path in ("/", "/abc", "/missing", "/health", "/ready", "/__forge/editor"):
        assert manager.for_path(path) is None
        assert manager.body_limit_for_path(path) is None


@pytest.mark.parametrize("overlap", ["a/", "/a/b"])
def test_loaders_reject_both_conflicting_owners_and_keep_neighbors(tmp_path, overlap):
    for config in [project("a", "/a", 1024), project("b", overlap, 2048), project("ab", "/ab", 4096)]:
        directory = tmp_path / config["slug"]
        directory.mkdir()
        (directory / "app.json").write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(RuntimeError, match="api_prefix"):
        load_config(tmp_path)
    forge, issues = load_config_resilient(tmp_path)
    assert issues == {"a": "RouteOwnershipConflict", "b": "RouteOwnershipConflict"}
    assert [p.slug for p in forge.projects] == ["ab"]
    manager = RuntimeManager(forge)
    assert manager.for_path("/a/b") is None
    assert manager.body_limit_for_path("/ab") == 4096


@pytest.mark.parametrize("prefix", ["/", "/health", "/ready/check", "/__forge/editor", "/a//b", "//a", "/a/./b", "/a/{name}"])
def test_project_prefix_must_be_a_literal_nonreserved_path(prefix):
    with pytest.raises(ValidationError, match="api_prefix"):
        ProjectConfig.model_validate(project("app", prefix, 1024))
