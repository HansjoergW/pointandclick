"""Testing utilities and validation helpers for PACFramework and game implementations."""

from pacframework.testing.pytest_plugin import (
    PACComplianceFile,
    PACComplianceItem,
    pac_game_config,
    pac_game_root,
    pytest_addoption,
    pytest_collect_file,
)
from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)
from pacframework.testing.validators_i18n import (
    flatten_translation_dict,
    load_language_keys,
    validate_i18n_parity,
)
from pacframework.testing.validators_items import (
    validate_item_narrative_duality,
)
from pacframework.testing.validators_scenes import (
    validate_scene_drawing_ids,
)
from pacframework.testing.validators_story import (
    validate_ink_knots,
    validate_scene_visible_if_variables,
)

__all__ = [
    "PACComplianceFile",
    "PACComplianceItem",
    "flatten_translation_dict",
    "load_language_keys",
    "pac_game_config",
    "pac_game_root",
    "pytest_addoption",
    "pytest_collect_file",
    "validate_asset_catalog",
    "validate_game_config_paths",
    "validate_i18n_parity",
    "validate_ink_knots",
    "validate_item_narrative_duality",
    "validate_scene_drawing_ids",
    "validate_scene_visible_if_variables",
]
