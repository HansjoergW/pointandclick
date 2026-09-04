"""Compliance tests for demo game internationalization parity (I18N-PAR-001)."""

from pathlib import Path

import pytest

from pacframework import PACGameConfig
from pacframework.testing import validate_i18n_parity

GAME_ROOT = Path(__file__).resolve().parent.parent.parent
YAML_CONFIG = GAME_ROOT / "assets" / "config" / "game_config.yaml"
CONFIG_PATH = YAML_CONFIG if YAML_CONFIG.is_file() else (GAME_ROOT / "assets" / "config" / "game_config.json")


@pytest.mark.compliance("I18N-PAR-001")
def test_all_languages_have_key_parity() -> None:
    """Verify that all demo game language files contain 100% parity with default English strings."""
    config = PACGameConfig.from_file(path=CONFIG_PATH, base_dir=GAME_ROOT)
    assert config.i18n_dir is not None, "i18n_dir must be configured in game_config"
    validate_i18n_parity(i18n_dir=config.i18n_dir, default_language=config.default_language)
