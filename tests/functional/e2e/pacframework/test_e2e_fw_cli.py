"""End-to-End tests for UC-FW-012: Developer CLI Workflows (info, schema, preview, sprite)."""

from __future__ import annotations

import json

import pytest
from tests.functional.e2e.pacframework.support.cli_driver import CliAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-012")
def test_cli_info_and_schema_export(cli_driver: CliAppDriver) -> None:
    """UC-FW-012 Scenario A & Boundary: pac info, schema export (JSON/YAML), and error handling.

    Steps:
    1. Run `pac --help` and `pac --version` to verify root group registration and version output.
    2. Run `pac info` and verify framework, Python, platform, and Arcade diagnostics.
    3. Run `pac schema export --out-dir <tmp>` and verify all 6 Draft-07 JSON schemas are written.
    4. Run `pac schema export --out-dir <tmp_yaml> --schema scene --format yaml` for single YAML export.
    5. Run an unknown subcommand and verify non-zero exit code with Click usage guidance.
    """
    driver = cli_driver

    # Step 1: Verify root CLI help and version
    driver.step("Step 1: Verify root pac CLI subcommands and --version flag")
    driver.run_pac(args=["--help"])
    driver.assert_exit_code(code=0)
    for subcmd in ("info", "schema", "preview", "sprite", "lpc-creator"):
        assert subcmd in driver.stdout

    driver.run_pac(args=["--version"])
    driver.assert_exit_code(code=0)
    assert "version" in driver.stdout.lower()

    # Step 2: Run pac info
    driver.step("Step 2: Run pac info and verify runtime environment diagnostics")
    driver.run_pac(args=["info"])
    driver.assert_exit_code(code=0)
    assert "PACFramework" in driver.stdout
    assert "Python" in driver.stdout
    assert "Arcade" in driver.stdout

    # Step 3: Export all 6 JSON schemas into isolated sandbox directory
    driver.step("Step 3: Export all 6 Draft-07 JSON schemas via pac schema export")
    out_dir = driver.schemas_dir
    driver.run_pac(args=["schema", "export", "--out-dir", str(out_dir)])
    driver.assert_exit_code(code=0)
    exported_json = sorted(out_dir.glob("*.json"))
    assert len(exported_json) == 6
    for schema_file in exported_json:
        payload = json.loads(schema_file.read_text(encoding="utf-8"))
        assert payload["$schema"] == "http://json-schema.org/draft-07/schema#"
        assert "$id" in payload
        assert "title" in payload

    # Step 4: Export a single schema in YAML format
    driver.step("Step 4: Export single 'scene' schema in YAML format")
    yaml_dir = driver.sandbox_root / "yaml_schemas"
    driver.run_pac(args=["schema", "export", "--out-dir", str(yaml_dir), "--schema", "scene", "--format", "yaml"])
    driver.assert_exit_code(code=0)
    exported_yaml = list(yaml_dir.glob("*.yaml"))
    assert len(exported_yaml) == 1

    # Step 5: Boundary — unknown subcommand returns non-zero exit code
    driver.step("Step 5: Invoke unknown subcommand and verify non-zero exit code with usage guidance")
    driver.run_pac(args=["nonexistent-command"])
    assert driver.exit_code != 0
    assert "Usage:" in driver.stdout or "No such command" in driver.stdout


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-012")
def test_cli_preview_validation_and_sprite_build(cli_driver: CliAppDriver) -> None:
    """UC-FW-012 Scenario B & Boundary: pac preview validation, sprite build CLI, and invalid paths.

    Steps:
    1. Run `pac preview --help` and verify expected preview options are exposed.
    2. Invoke `pac preview` without scene/state/scene-file and verify UsageError exit code.
    3. Run `pac sprite build --help` and verify `--config` option is exposed.
    4. Invoke `pac sprite build` with an incomplete config missing `output_path` and verify error exit.
    5. Invoke `pac schema export --out-dir <file_path>` against an invalid file target and verify clean failure.
    """
    driver = cli_driver

    # Step 1: Verify pac preview --help options
    driver.step("Step 1: Verify pac preview --help exposes expected options")
    driver.run_pac(args=["preview", "--help"])
    driver.assert_exit_code(code=0)
    for flag in ("--project", "--scene", "--state-file", "--scene-file", "--isolate-scene", "--disable-menu"):
        assert flag in driver.stdout

    # Step 2: Dry validation — missing scene identifier raises UsageError
    driver.step("Step 2: Run pac preview without scene/state/scene-file and verify actionable error")
    driver.run_pac(args=["preview", "--project", str(driver.sandbox_root)])
    assert driver.exit_code != 0

    # Step 3: Verify pac sprite build --help
    driver.step("Step 3: Verify pac sprite build --help exposes --config option")
    driver.run_pac(args=["sprite", "build", "--help"])
    driver.assert_exit_code(code=0)
    assert "--config" in driver.stdout

    # Step 4: Invoke pac sprite build with missing output_path
    driver.step("Step 4: Run pac sprite build with incomplete definition and verify controlled error")
    invalid_cfg = driver.write_yaml_file(
        relative_path="sprites/incomplete.yaml",
        payload={"character_id": "hero_only"},
    )
    driver.run_pac(args=["sprite", "build", "--config", str(invalid_cfg)])
    assert driver.exit_code != 0

    # Step 5: Boundary — unwritable/invalid --out-dir (occupied by a regular file) fails cleanly
    driver.step("Step 5: Run pac schema export against an invalid file target and verify clean failure")
    blocking_file = driver.sandbox_root / "not_a_directory"
    blocking_file.write_text("occupied", encoding="utf-8", newline="\n")
    driver.run_pac(args=["schema", "export", "--out-dir", str(blocking_file)])
    assert driver.exit_code != 0
    assert blocking_file.read_text(encoding="utf-8") == "occupied"
