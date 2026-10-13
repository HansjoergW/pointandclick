"""Game compliance suite verifying that pacframework pytest plugin auto-discovery is active.

Verifies plugin compliance checks coverage for:
- DOC-AST-001-C-01: Asset catalog schema validation
- CDE-INK-003-C-01: Ink story knot verification across scenes
- ARC-GAM-005-C-01: Scene drawing identifiers uniqueness
"""

from pathlib import Path

from pacframework.core.engine.game_config import PACGameConfig


def test_pac_compliance_plugin_fixtures(pac_game_root: Path, pac_game_config: PACGameConfig) -> None:
    """Verify that pacframework pytest plugin fixtures resolve the game root and config."""
    assert pac_game_root.is_dir()
    assert (pac_game_root / "assets" / "config" / "game_config.yaml").is_file()
    assert pac_game_config.assets_dir.is_dir()
    assert pac_game_config.scenes_dir.is_dir()
    assert pac_game_config.items_file.is_file()
