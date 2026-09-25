"""Unit tests for I18nConfig language codes and path resolution."""

from pathlib import Path

from pacframework.core.engine.i18n_config import I18nConfig


def test_i18n_config_defaults() -> None:
    """Verifies default languages in I18nConfig."""
    cfg = I18nConfig()

    assert cfg.default_language == "en"
    assert cfg.fallback_language == "en"
    assert cfg.i18n_dir is None


def test_i18n_config_path_resolution(tmp_path: Path) -> None:
    """Verifies automatic path resolution for relative i18n_dir."""
    cfg = I18nConfig(i18n_dir=tmp_path / "locale", default_language="de", fallback_language="en")

    assert cfg.default_language == "de"
    assert cfg.fallback_language == "en"
    assert cfg.i18n_dir == (tmp_path / "locale").resolve()
