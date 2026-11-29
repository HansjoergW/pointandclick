"""Unit tests for 'pac sprite' CLI command group."""

from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from paccli.commands.sprite import generate_lpc_manifest_dict, sprite_group


def test_sprite_group_help() -> None:
    """Verify that 'pac sprite --help' displays sprite command options."""
    runner = CliRunner()
    result = runner.invoke(sprite_group, ["--help"])
    assert result.exit_code == 0
    assert "build" in result.output


@pytest.mark.constraint("F-FW-CLI-004-C-003", hash="a6298")
def test_generate_lpc_manifest_dict() -> None:
    """Verify standard LPC manifest dictionary structure and animation keys."""
    data = generate_lpc_manifest_dict(character_id="hero", image_filename="hero_sheet.png")

    assert data["sprite_id"] == "hero"
    assert data["image"] == "hero_sheet.png"
    assert data["frame_size"]["width"] == 64
    assert data["frame_size"]["height"] == 64

    anims = data["animations"]
    # 1-frame idles
    assert anims["idle_south"]["frames"] == [[0, 10]]
    assert anims["idle_east"]["frames"] == [[0, 11]]
    assert anims["idle_north"]["frames"] == [[0, 8]]
    assert anims["idle_west"]["frames"] == [[0, 9]]

    # Multi-frame wait
    assert anims["wait_south"]["frames"] == [[0, 2], [0, 2], [0, 2], [1, 2]]

    # Turntable 360 loop
    assert anims["loop"]["frames"] == [[0, 10], [0, 11], [0, 8], [0, 9]]

    # 4-way walk
    assert len(anims["walk_south"]["frames"]) == 9


@pytest.mark.feature("F-FW-CLI-004", hash="65178")
@pytest.mark.constraint("F-FW-CLI-004-C-001", hash="c356f")
@pytest.mark.constraint("F-FW-CLI-004-C-002", hash="78f58")
def test_sprite_build_command(tmp_path: Path) -> None:
    """Verify 'pac sprite build' generates manifest from config without lpcg-build installed."""
    config_file = tmp_path / "char_def.yaml"
    assets_dir = tmp_path / "lpc_assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    png_out = tmp_path / "sprites" / "hero" / "hero_sheet.png"
    config_content = {
        "character_id": "hero",
        "output_path": str(png_out),
        "assets_dir": str(assets_dir),
        "layers": ["body::bodies::male::light"],
    }
    with config_file.open("w", encoding="utf-8") as f:
        yaml.safe_dump(config_content, f)

    from unittest.mock import patch

    runner = CliRunner()
    with patch("subprocess.run", side_effect=FileNotFoundError):
        result = runner.invoke(sprite_group, ["build", "--config", str(config_file)])
    assert result.exit_code == 0
    assert "Successfully generated companion manifest" in result.output

    manifest_file = tmp_path / "sprites" / "hero" / "hero.yaml"
    assert manifest_file.is_file()
    with manifest_file.open("r", encoding="utf-8") as f:
        manifest_data = yaml.safe_load(f)
    assert manifest_data["sprite_id"] == "hero"
    assert manifest_data["image"] == "hero_sheet.png"
