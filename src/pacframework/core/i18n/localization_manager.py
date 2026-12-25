"""Localization Manager — Handles loading and resolving translation keys across languages.

Supports modular domain-partitioned JSON files, fallback resolution, and runtime language changes.
"""

import logging
from collections.abc import Callable
from pathlib import Path

from pacframework.core.i18n.models import I18nManifest, LanguageInfo
from pacframework.core.json.loader import SceneLoader, load_data_file

logger = logging.getLogger(__name__)


class LocalizationManager:
    """Centralized i18n service resolving translation keys to localized strings."""

    def __init__(
        self,
        *,
        i18n_dir: Path | str,
        default_language: str = "en",
        scenes_dir: Path | str | None = None,
    ) -> None:
        """Initialize LocalizationManager with root i18n directory path and optional scenes directory.

        Args:
            i18n_dir: Directory containing global i18n manifest and language directories.
            default_language: Fallback language code if manifest is missing or key is absent.
            scenes_dir: Optional root scenes directory for discovering distributed scene-local i18n catalogs.
        """
        self.i18n_dir: Path = Path(i18n_dir).resolve()
        self.scenes_dir: Path | None = Path(scenes_dir).resolve() if scenes_dir is not None else None
        self.default_language: str = default_language
        self.current_language: str = default_language
        self._manifest: I18nManifest = I18nManifest(default_language=default_language)
        self._default_strings: dict[str, str] = {}
        self._current_strings: dict[str, str] = {}
        self._listeners: list[Callable[[str], None]] = []

        self._load_manifest()
        self._load_default_strings()
        self.set_language(lang_code=self.current_language, notify=False)

    def _load_manifest(self) -> None:
        """Load manifest file (YAML or JSON) if present, otherwise populate default."""
        for candidate in ("i18n_manifest.yaml", "i18n_manifest.yml", "i18n_manifest.json"):
            manifest_path = self.i18n_dir / candidate
            if manifest_path.is_file():
                try:
                    data = load_data_file(path=manifest_path)
                    self._manifest = I18nManifest.model_validate(data)
                    self.default_language = self._manifest.default_language
                    self.current_language = self.default_language
                    logger.info(
                        "Loaded i18n manifest from %s with %d languages",
                        manifest_path.name,
                        len(self._manifest.languages),
                    )
                    return
                except Exception:
                    logger.exception("Failed to load i18n manifest from %s", manifest_path)

    def _load_domain_strings_from_dir(self, *, lang_dir: Path) -> dict[str, str]:
        """Recursively load and flatten all YAML and JSON translation files in a language folder."""
        strings: dict[str, str] = {}
        if not lang_dir.exists() or not lang_dir.is_dir():
            return strings

        # Load both YAML and JSON files
        file_paths: list[Path] = []
        for ext in ("*.yaml", "*.yml", "*.json"):
            file_paths.extend(lang_dir.rglob(ext))

        for file_path in sorted(file_paths):
            try:
                data = load_data_file(path=file_path)
                if isinstance(data, dict):
                    self._flatten_json_dict(data=data, target_dict=strings)
            except Exception:
                logger.exception("Error reading translation file %s", file_path)

        return strings

    def _flatten_json_dict(self, *, data: dict, target_dict: dict[str, str], prefix: str = "") -> None:
        """Flatten nested dictionary keys with dot-notation or store leaf strings directly."""
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                # Check if it has a 'text' property or is a nested key dict
                if "text" in value and isinstance(value["text"], str):
                    target_dict[full_key] = value["text"]
                else:
                    self._flatten_json_dict(data=value, target_dict=target_dict, prefix=full_key)
            elif isinstance(value, str):
                target_dict[full_key] = value

    def _iter_scene_i18n_files(self, *, lang_code: str) -> list[Path]:
        """Discover scene-local translation catalogs at `<scene_bundle>/i18n/<lang>.{yaml,yml,json}`."""
        if self.scenes_dir is None or not self.scenes_dir.is_dir():
            return []
        files: list[Path] = []
        for bundle in SceneLoader.discover_scene_bundles(scenes_path=self.scenes_dir):
            scene_i18n_dir = bundle.bundle_dir / "i18n"
            if not scene_i18n_dir.is_dir():
                continue
            for ext in ("yaml", "yml", "json"):
                candidate = scene_i18n_dir / f"{lang_code}.{ext}"
                if candidate.is_file():
                    files.append(candidate)
        return files

    def _load_language_strings(self, *, lang_code: str) -> dict[str, str]:
        """Load global language strings merged with distributed scene-local catalogs."""
        strings = self._load_domain_strings_from_dir(lang_dir=self.i18n_dir / lang_code)
        for file_path in self._iter_scene_i18n_files(lang_code=lang_code):
            try:
                data = load_data_file(path=file_path)
                if isinstance(data, dict):
                    self._flatten_json_dict(data=data, target_dict=strings)
            except Exception:
                logger.exception("Error reading scene translation file %s", file_path)
        return strings

    def _load_default_strings(self) -> None:
        """Load default language strings used for fallback resolution."""
        self._default_strings = self._load_language_strings(lang_code=self.default_language)

    def set_language(self, *, lang_code: str, notify: bool = True) -> None:
        """Switch the active language and reload active translation strings.

        Args:
            lang_code: Target ISO language code (e.g. 'en', 'de', 'es', 'ja').
            notify: If True, invokes all registered language change listeners.
        """
        self.current_language = lang_code
        if lang_code == self.default_language:
            self._current_strings = self._default_strings
        else:
            self._current_strings = self._load_language_strings(lang_code=lang_code)

        logger.info("Switched language to '%s' (%d active strings)", lang_code, len(self._current_strings))

        if notify:
            for listener in self._listeners:
                try:
                    listener(lang_code)
                except Exception:
                    logger.exception("Error in language change listener for language '%s'", lang_code)

    def add_language_changed_listener(self, *, listener: Callable[[str], None]) -> None:
        """Register a callback invoked when the active language changes.

        Args:
            listener: Callable taking the new language code string.
        """
        if listener not in self._listeners:
            self._listeners.append(listener)

    def remove_language_changed_listener(self, *, listener: Callable[[str], None]) -> None:
        """Unregister a language change callback.

        Args:
            listener: The listener callable to remove.
        """
        if listener in self._listeners:
            self._listeners.remove(listener)

    def t(self, *, key: str, default: str | None = None) -> str:
        """Translate a key into the active language, falling back to default language or key.

        Args:
            key: Translation key (e.g. 'ui.inventory.title', 'item.key.name').
            default: Optional explicit default string if key is not found anywhere.

        Returns:
            Resolved localized string or fallback.
        """
        if not key:
            return ""

        # 1. Lookup in current language
        if key in self._current_strings:
            return self._current_strings[key]

        # 2. Fallback to default language
        if key in self._default_strings:
            return self._default_strings[key]

        # 3. Explicit fallback or original key
        if default is not None:
            return default

        return key

    def get_available_languages(self) -> list[LanguageInfo]:
        """Return the list of all supported languages from the manifest.

        Returns:
            List of supported LanguageInfo objects.
        """
        return list(self._manifest.languages)
