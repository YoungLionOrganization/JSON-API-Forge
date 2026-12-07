from __future__ import annotations

import pytest
from pydantic import ValidationError

from framework.config import ProjectConfig
from framework.security import _expand_role_permissions


def project(roles):
    return ProjectConfig.model_validate(
        {
            "slug": "roles",
            "name": "Roles",
            "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}},
            "roles": roles,
        }
    )


@pytest.mark.parametrize(
    ("roles", "reason", "chain"),
    [
        ({"a": {"inherits": ["a"]}}, "role inheritance cycle", "'a' -> 'a'"),
        ({"a": {"inherits": ["b"]}, "b": {"inherits": ["a"]}}, "role inheritance cycle", "'a' -> 'b' -> 'a'"),
        ({"a": {"inherits": ["b"]}}, "unknown inherited role", "'a' -> 'b'"),
    ],
)
def test_invalid_inheritance_is_rejected_at_load(roles, reason, chain):
    with pytest.raises(ValidationError) as error:
        project(roles)
    assert reason in str(error.value)
    assert chain in str(error.value)


def test_diamond_inheritance_and_unknown_principal_roles():
    config = project(
        {
            "top": {"permissions": ["top.read"], "inherits": ["left", "right"]},
            "left": {"permissions": ["left.read"], "inherits": ["base"]},
            "right": {"permissions": ["right.read"], "inherits": ["base"]},
            "base": {"permissions": ["base.read"]},
        }
    )
    assert _expand_role_permissions(config, {"top", "unconfigured"}) == {"top.read", "left.read", "right.read", "base.read"}


def test_deep_valid_inheritance_does_not_require_python_recursion():
    roles = {f"r{i}": {"inherits": [f"r{i + 1}"]} for i in range(1200)}
    roles["r1200"] = {"permissions": ["deep.read"]}
    assert _expand_role_permissions(project(roles), {"r0"}) == {"deep.read"}
