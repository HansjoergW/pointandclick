"""End-to-End tests for UC-FW-012: Developer CLI Workflows (info, schema, preview, sprite)."""

from __future__ import annotations

import json
import subprocess
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.cli_driver import CliAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import create_synthetic_game_sandbox

import pacframework.presentation.preview_bootstrap as preview_bootstrap


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-012")
def test_cli_info_and_schema_export(cli_driver: CliAppDriver) -> None:
    """UC-FW-012 Scenario A & Boundary: pac info, schema export (JSON/YAML), and error handling."""
    driver = cli_driver

    driver.step("Step 1: Verify root pac CLI subcommands and --version flag")
    driver.run_pac(args=["--help"])
    driver.assert_exit_code(code=0)
    for subcmd in ("info", "schema", "preview", "sprite", "lpc-creator", "docs"):
        assert subcmd in driver.stdout

    driver.run_pac(args=["--version"])
    driver.assert_exit_code(code=0)
    assert "version" in driver.stdout.lower()

    driver.step("Step 2: Run pac info and verify runtime environment diagnostics")
    driver.run_pac(args=["info"])
    driver.assert_exit_code(code=0)
    assert "PACFramework" in driver.stdout
    assert "Python" in driver.stdout
    assert "Arcade" in driver.stdout

    driver.step("Step 3: Export all 7 Draft-07 JSON schemas via pac schema export (including object_sheet)")
    out_dir = driver.schemas_dir
    driver.run_pac(args=["schema", "export", "--out-dir", str(out_dir)])
    driver.assert_exit_code(code=0)
    exported_json = sorted(out_dir.glob("*.json"))
    assert len(exported_json) == 7
    assert (out_dir / "object_sheet.schema.json").is_file()
    for schema_file in exported_json:
        payload = json.loads(schema_file.read_text(encoding="utf-8"))
        assert payload["$schema"] == "http://json-schema.org/draft-07/schema#"
        assert "$id" in payload
        assert "title" in payload

    driver.step("Step 4: Export single 'scene' and 'object_sheet' schemas in YAML format")
    yaml_dir = driver.sandbox_root / "yaml_schemas"
    driver.run_pac(args=["schema", "export", "--out-dir", str(yaml_dir), "--schema", "scene", "--format", "yaml"])
    driver.assert_exit_code(code=0)
    driver.run_pac(
        args=["schema", "export", "--out-dir", str(yaml_dir), "--schema", "object_sheet", "--format", "yaml"]
    )
    driver.assert_exit_code(code=0)
    assert (yaml_dir / "scene.schema.yaml").is_file()
    assert (yaml_dir / "object_sheet.schema.yaml").is_file()

    driver.step("Step 5: Invoke unknown subcommand and verify non-zero exit code with usage guidance")
    driver.run_pac(args=["nonexistent-command"])
    assert driver.exit_code != 0
    assert "Usage:" in driver.stdout or "No such command" in driver.stdout


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-012")
def test_cli_preview_precedence_and_valid_sprite_build(
    cli_driver: CliAppDriver,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """UC-FW-012 Scenario B: pac preview 3-tier scene precedence + malformed state, and valid YAML/JSON sprite build."""
    driver = cli_driver
    assets_dir = create_synthetic_game_sandbox(tmp_path=driver.sandbox_root)
    scene_file = assets_dir / "scenes" / "scene_primary" / "scene.json"
    launched_calls: list[dict[str, Any]] = []

    def _fake_launch_preview_window(**kwargs: Any) -> None:
        launched_calls.append(kwargs)

    monkeypatch.setattr(preview_bootstrap, "launch_preview_window", _fake_launch_preview_window)

    state_payload = {
        "metadata": {
            "slot_id": "preview",
            "scene_id": "scene_secondary",
            "timestamp": "2026-12-12T08:00:00",
            "game_version": "0.1.0",
        },
        "scene_id": "scene_secondary",
        "player_position": [100.0, 50.0],
        "player_facing": "south",
        "inventory": ["key_secondary"],
        "ink_state": "",
        "custom_data": {},
    }
    state_file = driver.sandbox_root / "preview_state.json"
    state_file.write_text(json.dumps(state_payload), encoding="utf-8", newline="\n")

    driver.step("Step 1: Verify pac preview 3-tier scene precedence (--scene > --state-file > --scene-file)")
    driver.run_pac(
        args=[
            "preview",
            "--project",
            str(driver.sandbox_root),
            "--scene",
            "explicit_scene",
            "--state-file",
            str(state_file),
            "--scene-file",
            str(scene_file),
        ]
    )
    driver.assert_exit_code(code=0)
    assert launched_calls[-1]["scene_id"] == "explicit_scene"

    driver.run_pac(
        args=[
            "preview",
            "--project",
            str(driver.sandbox_root),
            "--state-file",
            str(state_file),
            "--scene-file",
            str(scene_file),
        ]
    )
    driver.assert_exit_code(code=0)
    assert launched_calls[-1]["scene_id"] == "scene_secondary"

    driver.run_pac(args=["preview", "--project", str(driver.sandbox_root), "--scene-file", str(scene_file)])
    driver.assert_exit_code(code=0)
    assert launched_calls[-1]["scene_id"] == "scene_primary"

    driver.step("Step 2: Verify malformed --state-file and missing scene arguments fail cleanly")
    bad_state = driver.sandbox_root / "bad_state.json"
    bad_state.write_text("{not valid json", encoding="utf-8", newline="\n")
    driver.run_pac(args=["preview", "--project", str(driver.sandbox_root), "--state-file", str(bad_state)])
    assert driver.exit_code != 0

    driver.run_pac(args=["preview", "--project", str(driver.sandbox_root)])
    assert driver.exit_code != 0

    driver.step("Step 3: Verify pac sprite build succeeds for both valid YAML and JSON configs")
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda **kwargs: subprocess.CompletedProcess(args=kwargs.get("args", []), returncode=0, stdout="", stderr=""),
    )
    out_yaml_png = driver.sandbox_root / "out_yaml" / "hero_yaml.png"
    yaml_cfg = driver.write_yaml_file(
        relative_path="sprites/hero.yaml",
        payload={"character_id": "hero_yaml", "output_path": str(out_yaml_png), "layers": ["body/male.png"]},
    )
    driver.run_pac(args=["sprite", "build", "--config", str(yaml_cfg)])
    driver.assert_exit_code(code=0)
    assert (out_yaml_png.parent / "hero_yaml.yaml").is_file()

    out_json_png = driver.sandbox_root / "out_json" / "hero_json.png"
    json_cfg = driver.sandbox_root / "sprites" / "hero.json"
    json_cfg.write_text(
        json.dumps({"character_id": "hero_json", "output_path": str(out_json_png), "layers": ["body/male.png"]}),
        encoding="utf-8",
        newline="\n",
    )
    driver.run_pac(args=["sprite", "build", "--config", str(json_cfg)])
    driver.assert_exit_code(code=0)
    assert (out_json_png.parent / "hero_json.yaml").is_file()

    driver.step("Step 4: Verify invalid sprite config and invalid schema out-dir fail cleanly")
    invalid_cfg = driver.write_yaml_file(relative_path="sprites/incomplete.yaml", payload={"character_id": "hero_only"})
    driver.run_pac(args=["sprite", "build", "--config", str(invalid_cfg)])
    assert driver.exit_code != 0

    blocking_file = driver.sandbox_root / "not_a_directory"
    blocking_file.write_text("occupied", encoding="utf-8", newline="\n")
    driver.run_pac(args=["schema", "export", "--out-dir", str(blocking_file)])
    assert driver.exit_code != 0
    assert blocking_file.read_text(encoding="utf-8") == "occupied"


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-012")
def test_cli_docs_lookup_and_guardrails(
    cli_driver: CliAppDriver,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """UC-FW-012 Scenario C: pac docs path, list, read, search, PAC_DOCS_DIR override, and traversal guardrails."""
    driver = cli_driver
    monkeypatch.delenv("PAC_DOCS_DIR", raising=False)

    driver.step("Step 1: Verify pac docs path resolves the repository user docs root by default")
    driver.run_pac(args=["docs", "path"])
    driver.assert_exit_code(code=0)
    resolved_root = driver.stdout.strip()
    assert resolved_root.endswith("user")

    driver.step("Step 2: Verify pac docs list and --section filtering against live docs")
    driver.run_pac(args=["docs", "list", "--section", "gamedev"])
    driver.assert_exit_code(code=0)
    assert "gamedev/README.md" in driver.stdout
    assert "framework/cli-reference.md" not in driver.stdout

    driver.step("Step 3: Verify pac docs read (with/without .md) and path-traversal / unknown-topic rejection")
    driver.run_pac(args=["docs", "read", "framework/cli-reference"])
    driver.assert_exit_code(code=0)
    assert "pac docs" in driver.stdout

    driver.run_pac(args=["docs", "read", "../README.md"])
    assert driver.exit_code != 0

    driver.run_pac(args=["docs", "read", "gamedev/does-not-exist"])
    assert driver.exit_code != 0

    driver.step("Step 4: Verify pac docs search with --section, --max-results, and no-match output")
    driver.run_pac(args=["docs", "search", "PAC_DOCS_DIR", "--section", "framework", "--max-results", "3"])
    driver.assert_exit_code(code=0)
    assert "framework/cli-reference.md:" in driver.stdout

    driver.run_pac(args=["docs", "search", "definitely_unmatched_token_xyz_999"])
    driver.assert_exit_code(code=0)
    assert "No matches found" in driver.stdout

    driver.step("Step 5: Verify PAC_DOCS_DIR override precedence and invalid override fail-fast")
    custom_docs = driver.sandbox_root / "custom_docs"
    (custom_docs / "gamedev").mkdir(parents=True)
    (custom_docs / "gamedev" / "custom.md").write_text("# Custom Guide\nCustom body.\n", encoding="utf-8", newline="\n")
    monkeypatch.setenv("PAC_DOCS_DIR", str(custom_docs))

    driver.run_pac(args=["docs", "path"])
    driver.assert_exit_code(code=0)
    assert driver.stdout.strip() == str(custom_docs.resolve())

    driver.run_pac(args=["docs", "read", "gamedev/custom"])
    driver.assert_exit_code(code=0)
    assert "Custom body." in driver.stdout

    monkeypatch.setenv("PAC_DOCS_DIR", str(driver.sandbox_root / "missing_docs_dir"))
    driver.run_pac(args=["docs", "path"])
    assert driver.exit_code != 0
