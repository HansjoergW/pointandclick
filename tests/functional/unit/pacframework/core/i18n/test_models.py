"""Unit tests for core.i18n.models language info and manifest."""

from pacframework.core.i18n.models import I18nManifest, LanguageInfo


def test_language_info_instantiation() -> None:
    """Verifies LanguageInfo fields."""
    info = LanguageInfo(code="de", name="Deutsch", english_name="German")
    assert info.code == "de"
    assert info.name == "Deutsch"
    assert info.english_name == "German"


def test_i18n_manifest_validation() -> None:
    """Verifies I18nManifest supported languages list and default fallback."""
    manifest = I18nManifest(
        default_language="en",
        languages=[
            LanguageInfo(code="en", name="English", english_name="English"),
            LanguageInfo(code="de", name="Deutsch", english_name="German"),
        ],
    )
    assert manifest.default_language == "en"
    assert len(manifest.languages) == 2
