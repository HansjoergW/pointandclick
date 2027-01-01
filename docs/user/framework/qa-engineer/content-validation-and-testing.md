---
id: UG-FW-QA-TESTING
title: Content Validation, Pytest Plugin & Hygiene Advisories
type: userguide
status: active
description: QA and Test Engineer guide for the zero-boilerplate pacframework.testing pytest plugin, hard content integrity and pre-production lifecycle sync validators, 6 PACContentAdvisoryWarning checks, and i18n parity validation.
tags: [userguide, framework, qa-engineer, testing, pytest, validation, advisories, i18n]
---

# Content Validation, Pytest Plugin & Hygiene Advisories

`pacframework.testing` ships a zero-boilerplate pytest plugin that automatically validates your game's declarative configuration, assets, scenes, inventory items, compiled Ink story, and localization catalogs in CI.

---

## 1. Activating the Pytest Plugin, CLI Options & Fixtures

The plugin is intentionally opt-in (no implicit `pytest11` entrypoint) so it never interferes with unrelated test suites. Activate it via CLI flag or `pytest_plugins` in your game's `tests/conftest.py`:

```powershell
poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=demo_game
```

```python
# demo_game/tests/conftest.py
pytest_plugins = ["pacframework.testing.pytest_plugin"]
```

### CLI Options & Fixtures

| Item | Kind | Description |
| :--- | :--- | :--- |
| `--pac-game-root <path>` | CLI Option | Explicit path to the game project root (overrides auto-discovery). |
| `--disable-pac-compliance` | CLI Option | Disables automatic `PACComplianceFile` / `PACComplianceItem` collection. |
| `pac_game_root` | Fixture | Resolved `Path` to the active game project root. |
| `pac_game_config` | Fixture | Loaded and validated `PACGameConfig` instance for the project. |

`pytest_collect_file` auto-discovers `game_config.{yaml,json}`, yields `PACComplianceFile` / `PACComplianceItem` test nodes, and deduplicates them in `pytest_collection_modifyitems` so each game root is validated once per test session.

---

## 2. Hard Content Integrity Validators (Config, Scenes, Items & Ink)

These deterministic checks fail the test run with descriptive assertions whenever structural integrity is broken:

| Rule ID | Validator Function | What It Enforces |
| :--- | :--- | :--- |
| `DOC-CFG-001` | `validate_game_config_paths` | Every configured asset directory and file path in `PACGameConfig` exists on disk. |
| `DOC-AST-001-C-01` | `validate_asset_catalog` | Every target file referenced in the asset catalog exists on disk. |
| `ARC-GAM-005-C-01` | `validate_scene_drawing_ids` | Every scene drawing has a non-empty string `id` with zero duplicates within a scene. |
| `CDE-ITM-001-C-01` | `validate_item_narrative_duality` | Every item follows canonical `item.<name>` naming and has a matching `has_<name>` global `VAR` in the compiled Ink story. |
| `CDE-INK-003-C-01` | `validate_ink_knots` | Every `ink:<knot>` reference in scenes resolves to a real knot/stitch in the compiled story. |
| `CDE-INK-003-C-02` | `validate_scene_visible_if_variables` | Every `visible_if` variable in scenes is declared in the Ink story (or inventory duality). |
| `CDE-INK-003-C-03` | `validate_ink_story_freshness` | Compiled `.ink.json` mtime is newer than all `.ink` sources across recursive `INCLUDE` trees. |
| `DOC-OBJ-001` | `validate_object_sheet_manifests` | Discovers `Object-Sheet Manifest` files (`assets/shared/objects/`, `assets/scenes/**/objects/`), validates `ObjectSheetManifestModel`, verifies backing PNG existence, and checks every `ObjectRegionModel` `(x, y, width, height)` lies strictly within the PNG dimensions. |
| `DOC-SPR-001` | `validate_sprite_manifests` | Discovers `Sprite-Sheet Manifest` files (`assets/shared/sprites/`, `assets/scenes/**/sprites/`, skipping `*_definition.{yaml,yml,json}`), validates `SpriteManifestModel`, verifies backing PNG existence, and checks frame grid coordinates fit within the PNG dimensions. |
| `DOC-PRX-001` | `validate_parallax_layer_coverage` | Inspects every Scene Bundle's `scenery.layers` via Pillow and `calculate_parallax_layer_size` and fails if any non-repeating full-span background layer (`z_index < 0`, `visible_if is None`, zero axis offset) is narrower/shorter than `virtual_extent + max(0, (world_extent - virtual_extent) * scroll_factor)`. |

---

## 3. Localization (i18n) Hard Validators

Four complementary validators guarantee multilingual catalog integrity:

| Rule ID | Validator Function | What It Enforces |
| :--- | :--- | :--- |
| *(Parity)* | `validate_i18n_parity` | 100% key parity across all target languages (discovered via `i18n_manifest.{yaml,yml,json}` or subdirectories) relative to `default_language`. Raises `FileNotFoundError` on missing directories, `ValueError` on empty default catalog, and `AssertionError` listing sorted missing/extra keys. |
| `I18N-DUP-001` | `validate_i18n_no_duplicate_keys` | Fails when duplicate keys appear within a single YAML/JSON file or across multiple catalog files for the same language. |
| `I18N-VAL-001` | `validate_i18n_values_and_placeholders` | Fails on empty/whitespace-only translations or mismatched `{placeholder}` variable sets relative to the default language. |
| `I18N-REF-001` | `validate_i18n_key_references` | Collects all i18n keys referenced across scenes, items, and Ink (`collect_referenced_i18n_keys`) and fails if any key is missing from the default catalog. |

---

## 4. Non-Blocking Content Hygiene Advisories (`PACContentAdvisoryWarning`)

Six hygiene checks emit `PACContentAdvisoryWarning(UserWarning)` warnings without failing tests by default. Promote them to hard CI failures at any time with:

```powershell
poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=demo_game -W error::pacframework.testing.PACContentAdvisoryWarning
```

| Advisory ID | Function | What It Reports |
| :--- | :--- | :--- |
| `ADV-SIZE-001` | `check_content_file_size_advisories` | Scene, item, i18n, or Ink source files exceeding recommended authoring size thresholds. |
| `ADV-I18N-001` | `check_orphan_i18n_keys` | Translation keys defined in catalogs but never referenced in scenes, items, or Ink. |
| `ADV-I18N-002` | `check_i18n_key_namespace_alignment` | Translation keys whose prefix does not match their catalog file/domain namespace. |
| `ADV-I18N-003` | `check_identical_to_default_translations` | Target-language entries left identical to the default language (possible untranslated copy-paste). |
| `ADV-INK-001` | `check_unreferenced_ink_knots` | Compiled Ink knots never referenced by scenes or other story paths. |
| `ADV-PRX-001` | `check_parallax_layer_coverage_advisories` | Non-repeating foreground (`z_index >= 0`), offset (`offset_x != 0` / `offset_y != 0`), or conditional (`visible_if`) parallax layers that do not span the full camera scroll range. |

---

## 5. Pre-Production Lifecycle Sync Validators (`doc/` to `assets/`)

When a standalone game project follows the official Game Production Ecosystem layout (`<game_root>/doc/`), `pytest_plugin.py` automatically activates five lifecycle sync validators (remaining a silent no-op when `doc/` is absent):

| Rule ID | Validator Function | What It Enforces |
| :--- | :--- | :--- |
| `PRE-CFG-001` | `validate_game_scope_config_sync` | Non-template `doc/00_concept/game_scope.md` (`Virtual Resolution`, `pixel_perfect_filter`) matches `assets/config/game_config.{yaml,json}`. |
| `PRE-PUZ-001` | `validate_preproduction_puzzle_sync` | Non-placeholder rows in `doc/02_puzzles/items_design.md` and `state_flags.md` match `assets/shared/inventory/items.{yaml,yml,json}` and `assets/shared/story/common.ink` (`DR-006`). |
| `PRE-TRK-001` | `validate_asset_tracker_scene_coverage` | Every discovered `Scene Bundle` (`scene_id`) under `assets/scenes/` is tracked in `doc/06_production/asset_tracker.md`. |
| `PRE-STB-001` | `validate_storyboard_bundle_sync` | Non-placeholder `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` entries are listed in `doc/06_production/asset_tracker.md` (when present) and match the `<zone>` of any corresponding runtime `Scene Bundle` under `assets/scenes/`. |
| `PRE-LPC-001` | `validate_lpc_sprite_credits` | Any `Sprite-Sheet Manifest` under `assets/` whose backing PNG is a standard `832x1344` LPC sheet has non-empty companion `<stem>_credits.csv` and `<stem>_credits.txt` files when canonical pre-production directories (`doc/03_art_bible/` or `doc/06_production/`) exist. |

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-TESTING-001` | [FW-TESTING](../../../product/specs/fw/FW-TESTING.md) | Zero-boilerplate pytest plugin, `--pac-game-root`, `--disable-pac-compliance`, fixtures, and auto-discovery. |
| `F-FW-TESTING-002` | [FW-TESTING](../../../product/specs/fw/FW-TESTING.md) | 10 hard content integrity validators across config, assets, scenes, parallax layers, items, Ink story, Object Sheets, and Sprite Sheets. |
| `F-FW-TESTING-003` | [FW-TESTING](../../../product/specs/fw/FW-TESTING.md) | Extended i18n hard validators (`I18N-DUP-001`, `I18N-VAL-001`, `I18N-REF-001`). |
| `F-FW-TESTING-004` | [FW-TESTING](../../../product/specs/fw/FW-TESTING.md) | 6 non-blocking `PACContentAdvisoryWarning` hygiene checks (`ADV-SIZE-001`, `ADV-I18N-001..003`, `ADV-INK-001`, `ADV-PRX-001`). |
| `F-FW-TESTING-005` | [FW-TESTING](../../../product/specs/fw/FW-TESTING.md) | Auto-detected pre-production lifecycle sync validators (`PRE-CFG-001`, `PRE-PUZ-001`, `PRE-TRK-001`, `PRE-STB-001`, `PRE-LPC-001`) when `<game_root>/doc/` exists. |
| `F-FW-I18N-004` | [FW-I18N](../../../product/specs/fw/FW-I18N.md) | `validate_i18n_parity` automated translation completeness & parity validation. |

---

## Item Examine & Fallback Look Ink Knot Validation (`F-FW-TESTING-002`)

Both `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) automatically inspect `ink:<knot>` / `ink_knot:<knot>` payloads declared in:
- `ItemModel.look_action` inside `items.yaml` / `items.json`, and
- `GameplayConfig.fallback_look_payload` inside `game_config.yaml` / `game_config.json`.

Missing knots fail `test_ink_knots`, and valid examine/fallback knots are recognized as referenced by `test_advisory_unreferenced_ink_knots`.
