"""Compliance tests for demo game internationalization parity (I18N-PAR-001)."""

from pathlib import Path

import pytest

from pacframework.testing import validate_i18n_parity

GAME_ROOT = Path(__file__).resolve().parent.parent.parent
I18N_DIR = GAME_ROOT / "assets" / "data" / "i18n"


@pytest.mark.compliance("I18N-PAR-001")
def test_all_languages_have_key_parity() -> None:
    """Verify that all demo game language files contain 100% parity with default English strings."""
    validate_i18n_parity(i18n_dir=I18N_DIR, default_language="en")
