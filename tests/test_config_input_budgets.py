from __future__ import annotations

import json

import pytest

from framework import config


def project(tmp_path):
    directory = tmp_path / "Notes"
    directory.mkdir()
    (directory / "app.json").write_text(
        json.dumps({"slug": "notes", "name": "Notes", "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}}}),
        encoding="utf-8",
    )
    (directory / "config").mkdir()
    return directory


def test_file_byte_limit_is_enforced_before_json_parsing(tmp_path, monkeypatch):
    path = tmp_path / "large.json"
    path.write_bytes(b"x" * 65)
    monkeypatch.setattr(config, "_CONFIG_FILE_MAX_BYTES", 64)
    with pytest.raises(RuntimeError, match="Configuration JSON exceeds"):
        config._load_json(path)


def test_aggregate_budget_is_checked_before_any_document_is_parsed(tmp_path, monkeypatch):
    directory = project(tmp_path)
    fragment = directory / "config/10-settings.json"
    fragment.write_bytes(b"{}" + b" " * 150)
    monkeypatch.setattr(config, "_CONFIG_PROJECT_MAX_BYTES", 200)

    def fail_if_called(*args):
        pytest.fail("parsing began before the aggregate budget was checked")

    monkeypatch.setattr(config, "_parse_config_json", fail_if_called)
    with pytest.raises(RuntimeError, match="Aggregate project configuration byte budget"):
        config.load_config(tmp_path)


def test_deep_json_is_rejected_before_recursive_parsing(tmp_path, monkeypatch):
    path = tmp_path / "deep.json"
    path.write_bytes(b'{"value":' + b"[" * 1000 + b"0" + b"]" * 1000 + b"}")

    def fail_if_called(*args):
        pytest.fail("deep input reached the recursive JSON parser")

    monkeypatch.setattr(config.json, "loads", fail_if_called)
    with pytest.raises(RuntimeError, match="nesting depth exceeded"):
        config._load_json(path)


def test_depth_scanner_ignores_escaped_quotes_and_brackets_in_strings(tmp_path):
    path = tmp_path / "quoted.json"
    value = {"text": '[{"' * 100 + chr(92) * 100}
    path.write_text(json.dumps(value), encoding="utf-8")
    assert config._load_json(path) == value


def test_fragment_count_is_checked_before_parsing(tmp_path, monkeypatch):
    directory = project(tmp_path)
    for index in range(3):
        (directory / "config" / f"{index}.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(config, "_CONFIG_MAX_FRAGMENTS", 2)
    with pytest.raises(RuntimeError, match="configuration fragments"):
        config.load_config(tmp_path)


def test_invalid_json_diagnostics_do_not_echo_payload(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_bytes(b'{"secret":"private-value"')
    with pytest.raises(RuntimeError, match="Invalid JSON") as error:
        config._load_json(path)
    assert "private-value" not in str(error.value)
