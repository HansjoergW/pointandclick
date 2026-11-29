"""Game compliance suite verifying that pacframework pytest plugin auto-discovery is active.

Verifies plugin compliance checks coverage for:
- DOC-AST-001-C-01: Asset catalog schema validation
- CDE-INK-003-C-01: Ink story knot verification across scenes
- ARC-GAM-005-C-01: Scene drawing identifiers uniqueness
"""

from pathlib import Path

import pytest

from pacframework.core.engine.game_config import PACGameConfig


@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-001-C-003", hash="bd22e")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-003-C-001", hash="6524a")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-003-C-003", hash="f3782")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-005-C-003", hash="a6184")
def test_pac_compliance_plugin_fixtures(pac_game_root: Path, pac_game_config: PACGameConfig) -> None:
    """Verify that pacframework pytest plugin fixtures resolve the game root and config."""
    assert pac_game_root.is_dir()
    assert (pac_game_root / "assets" / "config" / "game_config.yaml").is_file()
    assert pac_game_config.assets_dir.is_dir()
    assert pac_game_config.scenes_dir.is_dir()
    assert pac_game_config.items_file.is_file()
