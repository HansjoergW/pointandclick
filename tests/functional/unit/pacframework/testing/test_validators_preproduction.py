"""Unit tests for pre-production lifecycle sync validators (F-FW-TESTING-005)."""

from pathlib import Path

import pytest

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.testing.validators_preproduction import (
    validate_asset_tracker_scene_coverage,
    validate_game_scope_config_sync,
    validate_preproduction_puzzle_sync,
)


def _create_minimal_game_config(
    *, root: Path, virtual_w: int = 640, virtual_h: int = 360, pixel_filter: bool = True
) -> PACGameConfig:
    """Create a minimal game_config.yaml and return loaded PACGameConfig."""
    config_dir = root / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    (root / "assets" / "scenes").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "shared" / "inventory").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "shared" / "story").mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "game_config.yaml"
    config_file.write_text(
        f"assets:\n  assets_dir: assets\nresolution:\n  virtual_width: {virtual_w}\n"
        f"  virtual_height: {virtual_h}\n  pixel_perfect_filter: {'true' if pixel_filter else 'false'}\n",
        encoding="utf-8",
    )
    return PACGameConfig.from_file(path=config_file, base_dir=root)


@pytest.mark.feature("F-FW-TESTING-005", hash="9b880")
@pytest.mark.constraint("F-FW-TESTING-005-C-002", hash="efb16")
class TestValidateGameScopeConfigSync:
    """Tests for validate_game_scope_config_sync (PRE-CFG-001)."""

    def test_missing_scope_file_is_noop(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        validate_game_scope_config_sync(game_root=tmp_path, config=config)

    def test_matching_resolution_and_filter_passes(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path, virtual_w=640, virtual_h=360, pixel_filter=True)
        scope_file = tmp_path / "doc" / "00_concept" / "game_scope.md"
        scope_file.parent.mkdir(parents=True)
        scope_file.write_text(
            "- **Virtual Resolution:** `640x360` (`pixel_perfect_filter: true`)\n",
            encoding="utf-8",
        )
        validate_game_scope_config_sync(game_root=tmp_path, config=config)

    def test_mismatched_resolution_raises(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path, virtual_w=1920, virtual_h=1080)
        scope_file = tmp_path / "doc" / "00_concept" / "game_scope.md"
        scope_file.parent.mkdir(parents=True)
        scope_file.write_text("- **Virtual Resolution:** `640x360`\n", encoding="utf-8")
        with pytest.raises(AssertionError, match="PRE-CFG-001"):
            validate_game_scope_config_sync(game_root=tmp_path, config=config)

    def test_mismatched_pixel_perfect_filter_raises(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path, virtual_w=640, virtual_h=360, pixel_filter=False)
        scope_file = tmp_path / "doc" / "00_concept" / "game_scope.md"
        scope_file.parent.mkdir(parents=True)
        scope_file.write_text(
            "- **Virtual Resolution:** `640x360` (`pixel_perfect_filter: true`)\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match="pixel_perfect_filter mismatch"):
            validate_game_scope_config_sync(game_root=tmp_path, config=config)


@pytest.mark.feature("F-FW-TESTING-005", hash="9b880")
@pytest.mark.constraint("F-FW-TESTING-005-C-003", hash="a2d9e")
class TestValidatePreproductionPuzzleSync:
    """Tests for validate_preproduction_puzzle_sync (PRE-PUZ-001)."""

    def test_placeholder_stage0_templates_pass_cleanly(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        puzzles = tmp_path / "doc" / "02_puzzles"
        puzzles.mkdir(parents=True)
        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `item.example_key` | `has_item_example_key` |\n",
            encoding="utf-8",
        )
        (puzzles / "state_flags.md").write_text(
            "| Variable Name | Type |\n| :--- | :--- |\n| `example_door_unlocked` | `bool` |\n",
            encoding="utf-8",
        )
        validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

    def test_valid_sync_with_items_yaml_and_common_ink_passes(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        puzzles = tmp_path / "doc" / "02_puzzles"
        puzzles.mkdir(parents=True)
        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `item.brass_key` | `has_item_brass_key` |\n",
            encoding="utf-8",
        )
        (puzzles / "state_flags.md").write_text(
            "| Variable Name | Type |\n| :--- | :--- |\n| `saloon_door_open` | `bool` |\n",
            encoding="utf-8",
        )
        (tmp_path / "assets" / "shared" / "inventory" / "items.yaml").write_text(
            "items:\n  - id: item.brass_key\n    name: Brass Key\n",
            encoding="utf-8",
        )
        (tmp_path / "assets" / "shared" / "story" / "common.ink").write_text(
            "VAR has_item_brass_key = false\nVAR saloon_door_open = false\n",
            encoding="utf-8",
        )
        validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

    def test_bad_item_prefix_or_ink_var_name_raises(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        puzzles = tmp_path / "doc" / "02_puzzles"
        puzzles.mkdir(parents=True)
        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `brass_key` | `has_item_brass_key` |\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match="violates DR-006"):
            validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `item.brass_key` | `wrong_var` |\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match="expected 'has_item_brass_key'"):
            validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

    def test_missing_item_in_runtime_or_missing_var_in_common_ink_raises(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        puzzles = tmp_path / "doc" / "02_puzzles"
        puzzles.mkdir(parents=True)
        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `item.brass_key` | `has_item_brass_key` |\n",
            encoding="utf-8",
        )
        (puzzles / "state_flags.md").write_text(
            "| Variable Name | Type |\n| :--- | :--- |\n| `saloon_door_open` | `bool` |\n",
            encoding="utf-8",
        )
        (tmp_path / "assets" / "shared" / "inventory" / "items.yaml").write_text(
            "items:\n  - id: item.other_key\n    name: Other\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match=r"missing from items\.yaml"):
            validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

        (tmp_path / "assets" / "shared" / "inventory" / "items.yaml").write_text(
            "items:\n  - id: item.brass_key\n    name: Brass Key\n",
            encoding="utf-8",
        )
        (tmp_path / "assets" / "shared" / "story" / "common.ink").write_text(
            "VAR has_item_brass_key = false\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match="saloon_door_open"):
            validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)

    def test_undocumented_runtime_item_raises_even_when_design_has_only_placeholder(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        puzzles = tmp_path / "doc" / "02_puzzles"
        puzzles.mkdir(parents=True)
        (puzzles / "items_design.md").write_text(
            "| Item ID | Ink Variable |\n| :--- | :--- |\n| `item.example_key` | `has_item_example_key` |\n",
            encoding="utf-8",
        )
        (tmp_path / "assets" / "shared" / "inventory" / "items.yaml").write_text(
            "items:\n  - id: item.secret_coin\n    name: Secret Coin\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError, match=r"missing from items_design\.md"):
            validate_preproduction_puzzle_sync(game_root=tmp_path, config=config)


@pytest.mark.feature("F-FW-TESTING-005", hash="9b880")
@pytest.mark.constraint("F-FW-TESTING-005-C-004", hash="b5fce")
class TestValidateAssetTrackerSceneCoverage:
    """Tests for validate_asset_tracker_scene_coverage (PRE-TRK-001)."""

    def test_all_scene_bundles_tracked_passes(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        scene_dir = tmp_path / "assets" / "scenes" / "town" / "saloon_int"
        scene_dir.mkdir(parents=True)
        (scene_dir / "scene.yaml").write_text("id: saloon_int\n", encoding="utf-8")

        tracker = tmp_path / "doc" / "06_production" / "asset_tracker.md"
        tracker.parent.mkdir(parents=True)
        tracker.write_text("| Zone | Scene ID |\n| :--- | :--- |\n| `town` | `saloon_int` |\n", encoding="utf-8")
        validate_asset_tracker_scene_coverage(game_root=tmp_path, config=config)

    def test_untracked_scene_bundle_raises(self, tmp_path: Path) -> None:
        config = _create_minimal_game_config(root=tmp_path)
        scene_dir = tmp_path / "assets" / "scenes" / "town" / "saloon_int"
        scene_dir.mkdir(parents=True)
        (scene_dir / "scene.yaml").write_text("id: saloon_int\n", encoding="utf-8")

        tracker = tmp_path / "doc" / "06_production" / "asset_tracker.md"
        tracker.parent.mkdir(parents=True)
        tracker.write_text("| Zone | Scene ID |\n| :--- | :--- |\n| `town` | `street_west` |\n", encoding="utf-8")
        with pytest.raises(AssertionError, match="saloon_int"):
            validate_asset_tracker_scene_coverage(game_root=tmp_path, config=config)
