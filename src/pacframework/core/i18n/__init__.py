"""i18n and localization core package."""

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.i18n.models import I18nManifest, LanguageInfo

__all__ = ["I18nManifest", "LanguageInfo", "LocalizationManager"]
