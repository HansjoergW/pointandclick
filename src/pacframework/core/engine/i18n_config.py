"""Internationalization configuration model."""

from pathlib import Path

from pydantic import BaseModel, Field


class I18nConfig(BaseModel):
    """Configuration for internationalization and localization."""

    i18n_dir: Path | None = Field(default=None, description="Directory containing translation manifests.")
    default_language: str = Field(default="en", description="Default ISO 639-1 language code.")
    fallback_language: str = Field(default="en", description="Fallback language code if key is missing.")
