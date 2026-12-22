"""Unit and functional tests for 'pac schema export' CLI command."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from paccli.commands.schema import SCHEMA_REGISTRY, schema_group


def test_schema_group_help() -> None:
    """Verify that 'pac schema --help' and '-h' display schema management options."""
    runner = CliRunner()
    result = runner.invoke(schema_group, ["--help"])
    assert result.exit_code == 0
    assert "Manage and export JSON and YAML schemas" in result.output
    assert "export" in result.output

    result_short = runner.invoke(schema_group, ["-h"])
    assert result_short.exit_code == 0
    assert "export" in result_short.output


@pytest.mark.feature("F-FW-CLI-002", hash="30d58")
@pytest.mark.constraint("F-FW-CLI-002-C-001", hash="608fb")
@pytest.mark.constraint("F-FW-CLI-002-C-002", hash="6d742")
@pytest.mark.constraint("F-FW-CLI-002-C-003", hash="7479f")
def test_schema_export_all_schemas(tmp_path: Path) -> None:
    """Verify that 'pac schema export' exports all registered schemas to the specified directory."""
    runner = CliRunner()
    out_dir = tmp_path / "schemas"
    result = runner.invoke(schema_group, ["export", "--out-dir", str(out_dir)])

    assert result.exit_code == 0
    assert f"Successfully exported {len(SCHEMA_REGISTRY)} schema(s)" in result.output

    for name, (_model_cls, file_stem, _title) in SCHEMA_REGISTRY.items():
        filename = f"{file_stem}.json"
        schema_file = out_dir / filename
        assert schema_file.is_file(), f"Expected exported schema file '{filename}' for '{name}'"

        data = json.loads(schema_file.read_text(encoding="utf-8"))
        assert "$schema" in data
        assert "$id" in data
        assert data["$id"] == filename
        assert "type" in data or "properties" in data or "$defs" in data


def test_schema_export_single_schema(tmp_path: Path) -> None:
    """Verify that 'pac schema export --schema <name>' exports only the requested schema."""
    runner = CliRunner()
    out_dir = tmp_path / "single_schema"
    result = runner.invoke(schema_group, ["export", "-o", str(out_dir), "-s", "scene"])

    assert result.exit_code == 0
    assert "Exported schema 'scene'" in result.output
    assert "Successfully exported 1 schema(s)" in result.output

    assert (out_dir / "scene.schema.json").is_file()
    assert not (out_dir / "inventory.schema.json").exists()
    assert not (out_dir / "sprite.schema.json").exists()


def test_schema_export_yaml_format(tmp_path: Path) -> None:
    """Verify that 'pac schema export --format yaml' exports YAML schemas."""
    runner = CliRunner()
    out_dir = tmp_path / "yaml_schemas"
    result = runner.invoke(schema_group, ["export", "-o", str(out_dir), "-f", "yaml", "-s", "scene"])

    assert result.exit_code == 0
    assert (out_dir / "scene.schema.yaml").is_file()
    content = (out_dir / "scene.schema.yaml").read_text(encoding="utf-8")
    assert "$schema: http://json-schema.org/draft-07/schema#" in content


def test_schema_export_invalid_schema_name(tmp_path: Path) -> None:
    """Verify that exporting an invalid schema name fails with a validation error."""
    runner = CliRunner()
    result = runner.invoke(schema_group, ["export", "-s", "non_existent_schema"])
    assert result.exit_code != 0
    assert "Invalid value for" in result.output


@pytest.mark.constraint("F-FW-CLI-002-C-004", hash="5f831")
def test_schema_export_object_sheet_schema(tmp_path: Path) -> None:
    """Verify object_sheet is registered and exportable in JSON and YAML formats."""
    assert "object_sheet" in SCHEMA_REGISTRY
    runner = CliRunner()
    out_dir = tmp_path / "object_sheet_schemas"

    res_json = runner.invoke(schema_group, ["export", "-o", str(out_dir), "-s", "object_sheet"])
    assert res_json.exit_code == 0
    json_file = out_dir / "object_sheet.schema.json"
    assert json_file.is_file()
    data = json.loads(json_file.read_text(encoding="utf-8"))
    assert data["$schema"] == "http://json-schema.org/draft-07/schema#"
    assert data["$id"] == "object_sheet.schema.json"
    assert "sheet_id" in data["properties"]
    assert "objects" in data["properties"]

    res_yaml = runner.invoke(schema_group, ["export", "-o", str(out_dir), "-s", "object_sheet", "-f", "yaml"])
    assert res_yaml.exit_code == 0
    assert (out_dir / "object_sheet.schema.yaml").is_file()
