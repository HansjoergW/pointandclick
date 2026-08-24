"""Data models for Internationalization (i18n) and Localization."""

from pydantic import BaseModel, Field


class LanguageInfo(BaseModel):
    """Metadata describing a supported language."""

    code: str = Field(..., description="ISO language code, e.g. 'en', 'de', 'es', 'ja'")
    name: str = Field(..., description="Localized or English display name of the language")
    english_name: str = Field(..., description="English name of the language")


class I18nManifest(BaseModel):
    """Manifest describing all supported languages and default settings."""

    default_language: str = Field(default="en", description="Default language code for fallback")
    languages: list[LanguageInfo] = Field(default_factory=list, description="List of supported languages")
