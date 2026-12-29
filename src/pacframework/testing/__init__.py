"""Testing utilities and validation helpers for PACFramework and game implementations."""

from pacframework.testing.pytest_plugin import (
    PACComplianceFile,
    PACComplianceItem,
    pac_game_config,
    pac_game_root,
    pytest_addoption,
    pytest_collect_file,
)
from pacframework.testing.validators_advisories import (
    PACContentAdvisoryWarning,
    check_content_file_size_advisories,
    check_i18n_key_namespace_alignment,
    check_identical_to_default_translations,
    check_orphan_i18n_keys,
    check_unreferenced_ink_knots,
)
from pacframework.testing.validators_config import (
    validate_asset_catalog,
    validate_game_config_paths,
)
from pacframework.testing.validators_i18n import (
    collect_referenced_i18n_keys,
    flatten_translation_dict,
    load_language_keys,
    validate_i18n_key_references,
    validate_i18n_no_duplicate_keys,
    validate_i18n_parity,
    validate_i18n_values_and_placeholders,
)
from pacframework.testing.validators_items import (
    validate_item_narrative_duality,
)
from pacframework.testing.validators_media import (
    validate_object_sheet_manifests,
    validate_sprite_manifests,
)
from pacframework.testing.validators_parallax import (
    check_parallax_layer_coverage_advisories,
    validate_parallax_layer_coverage,
)
from pacframework.testing.validators_preproduction import (
    validate_asset_tracker_scene_coverage,
    validate_game_scope_config_sync,
    validate_lpc_sprite_credits,
    validate_preproduction_puzzle_sync,
    validate_storyboard_bundle_sync,
)
from pacframework.testing.validators_scenes import (
    validate_scene_drawing_ids,
)
from pacframework.testing.validators_story import (
    collect_ink_source_files,
    extract_ink_dialogue_keys,
    validate_ink_knots,
    validate_ink_story_freshness,
    validate_scene_visible_if_variables,
)

__all__ = [
    "PACComplianceFile",
    "PACComplianceItem",
    "PACContentAdvisoryWarning",
    "check_content_file_size_advisories",
    "check_i18n_key_namespace_alignment",
    "check_identical_to_default_translations",
    "check_orphan_i18n_keys",
    "check_parallax_layer_coverage_advisories",
    "check_unreferenced_ink_knots",
    "collect_ink_source_files",
    "collect_referenced_i18n_keys",
    "extract_ink_dialogue_keys",
    "flatten_translation_dict",
    "load_language_keys",
    "pac_game_config",
    "pac_game_root",
    "pytest_addoption",
    "pytest_collect_file",
    "validate_asset_catalog",
    "validate_asset_tracker_scene_coverage",
    "validate_game_config_paths",
    "validate_game_scope_config_sync",
    "validate_i18n_key_references",
    "validate_i18n_no_duplicate_keys",
    "validate_i18n_parity",
    "validate_i18n_values_and_placeholders",
    "validate_ink_knots",
    "validate_ink_story_freshness",
    "validate_item_narrative_duality",
    "validate_lpc_sprite_credits",
    "validate_object_sheet_manifests",
    "validate_parallax_layer_coverage",
    "validate_preproduction_puzzle_sync",
    "validate_scene_drawing_ids",
    "validate_scene_visible_if_variables",
    "validate_sprite_manifests",
    "validate_storyboard_bundle_sync",
]
