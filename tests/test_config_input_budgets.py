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


@pytest.mark.parametrize("number", ["NaN", "Infinity", "-Infinity", "1e999", "-1e999"])
def test_nonfinite_numbers_rejected_before_merge(tmp_path, number):
    path = tmp_path / "numbers.json"
    path.write_text('{"private-value": [' + number + "]}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Invalid JSON") as error:
        config._load_json(path)
    assert "private-value" not in str(error.value)


@pytest.mark.parametrize(
    "document",
    [
        '{"private-value":1,"private-value":2}',
        r'{"nested":[{"private-value":1,"private-\u0076alue":2}]}',
    ],
)
def test_duplicate_decoded_names_are_rejected_without_echoing_them(tmp_path, document):
    path = tmp_path / "duplicate.json"
    path.write_text(document, encoding="utf-8")
    with pytest.raises(RuntimeError, match="duplicate") as error:
        config._load_json(path)
    assert "private-value" not in str(error.value)


def test_duplicate_in_fragment_isolated_from_independent_project(tmp_path):
    directory = project(tmp_path)
    fragment = directory / "config/10-settings.json"
    fragment.write_text('{"name":"before","name":"after"}', encoding="utf-8")
    healthy = tmp_path / "Healthy"
    healthy.mkdir()
    manifest = json.loads((directory / "app.json").read_text(encoding="utf-8"))
    (healthy / "app.json").write_text(json.dumps(dict(manifest, slug="healthy")), encoding="utf-8")
    with pytest.raises(RuntimeError, match="duplicate"):
        config.load_config(tmp_path)
    loaded, issues = config.load_config_resilient(tmp_path)
    assert [item.slug for item in loaded.projects] == ["healthy"]
    assert set(issues) == {"Notes"}
    fragment.write_text('{"name":"after"}', encoding="utf-8")
    assert {item.name for item in config.load_config(tmp_path).projects} == {"Notes", "after"}


def test_finite_numbers_and_distinct_objects_round_trip(tmp_path):
    path = tmp_path / "valid.json"
    path.write_text('{"items":[{"n":1.5e308},{"n":123456789012345678901}]}', encoding="utf-8")
    assert config._load_json(path) == {"items": [{"n": 1.5e308}, {"n": 123456789012345678901}]}
