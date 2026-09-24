"""Internationalization configuration model."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator


class I18nConfig(BaseModel):
    """Configuration for internationalization and localization."""

    i18n_dir: Path | None = Field(default=None, description="Directory containing translation manifests.")
    default_language: str = Field(default="en", description="Default ISO 639-1 language code.")
    fallback_language: str = Field(default="en", description="Fallback language code if key is missing.")

    @model_validator(mode="before")
    @classmethod
    def _resolve_paths(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Resolve path to absolute if given as relative or string."""
        if not isinstance(data, dict):
            return data

        raw_i18n = data.get("i18n_dir")
        if raw_i18n is not None:
            p = Path(raw_i18n)
            data["i18n_dir"] = p.resolve()
        return data
