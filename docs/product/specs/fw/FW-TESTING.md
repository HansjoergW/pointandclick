---
id: SPEC-FW-TESTING
context_id: FW-TESTING
title: "Framework Content Validation, Pytest Plugin & Hygiene Advisories"
type: specification
status: ACTIVE
description: "Defines the zero-boilerplate pytest plugin (CLI options, fixtures, and auto-discovery), hard content integrity validators (config, assets, scenes, items, Ink story, extended i18n, and optional pre-production doc-to-asset sync), and non-blocking PACContentAdvisoryWarning hygiene checks in pacframework.testing."
last_updated: 2027-01-02
tags: [specification, framework, testing, pytest, validation, advisories, i18n, ink]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-I18N
  - SPEC-FW-NARRATIVE-CUTSCENES
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-INTERACTION-INVENTORY
---

# SPEC-FW-TESTING: Framework Content Validation, Pytest Plugin & Hygiene Advisories

## Context

### Scope & Boundaries
- **In Scope:** Zero-boilerplate pytest compliance plugin (`pytest_plugin.py`, CLI options `--pac-game-root` and `--disable-pac-compliance`, `PACComplianceFile`, `PACComplianceItem`, fixtures `pac_game_root` and `pac_game_config`), hard content validators (`validators_config.py`, `validators_scenes.py`, `validators_items.py`, `validators_story.py`, `validators_i18n.py`, `validators_media.py`, `validators_parallax.py`, `validators_preproduction.py`), and non-blocking content hygiene advisories (`validators_advisories.py`, `validators_parallax.py`, `PACContentAdvisoryWarning`).
- **Out of Scope:** Core `LocalizationManager` runtime translation and `validate_i18n_parity` contract (`SPEC-FW-I18N`), runtime Ink evaluation (`SPEC-FW-NARRATIVE-CUTSCENES`), and framework-internal `ase_compliance` repository rules.

### Narrative Story
> **As a** game developer or QA engineer building a game on `pacframework`,
> **I want to** activate a zero-boilerplate pytest plugin that automatically discovers my game project and runs hard content integrity validators alongside non-blocking hygiene advisories,
> **So that** broken asset paths, duplicate drawing IDs, missing Ink knots/variables, invalid i18n placeholders, and stale compiled stories are caught automatically in CI before shipping.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Defines `PACGameConfig` and `AssetCatalogModel` validated by `validators_config.py`.
- [SPEC-FW-I18N](./FW-I18N.md) — Defines `F-FW-I18N-004` (`validate_i18n_parity`) complemented by `F-FW-TESTING-003`.
- [SPEC-FW-NARRATIVE-CUTSCENES](./FW-NARRATIVE-CUTSCENES.md) — Defines compiled Ink story structures validated by `validators_story.py`.
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Defines scene drawing IDs and `visible_if` conditions validated by `validators_scenes.py` and `validators_story.py`.
- [SPEC-FW-INTERACTION-INVENTORY](./FW-INTERACTION-INVENTORY.md) — Defines inventory `item.*` naming and Ink `has_*` duality validated by `validators_items.py`.

---

## Features

### F-FW-TESTING-001: Zero-Boilerplate Pytest Plugin Auto-Discovery, CLI Options & Fixtures
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `c4995`

`pacframework.testing.pytest_plugin` integrates with pytest via explicit plugin activation (`-p pacframework.testing.pytest_plugin` or `pytest_plugins`), auto-discovers game configurations, exposes project fixtures, and schedules all content compliance checks automatically.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-TESTING-001-C-001` | Registers `--pac-game-root` and `--disable-pac-compliance` CLI options and provides `pac_game_root` and `pac_game_config` fixtures via explicit plugin activation (no implicit `pytest11` entry point). | `IMPLEMENTED` | `true` | `d197e` |
| `F-FW-TESTING-001-C-002` | Auto-discovers `game_config.{yaml,json}` via `pytest_collect_file` (unless `--disable-pac-compliance` is set) and yields `PACComplianceFile` / `PACComplianceItem` nodes for all hard validators and advisory checks. | `IMPLEMENTED` | `true` | `05030` |
| `F-FW-TESTING-001-C-003` | Respects explicit `--pac-game-root` overrides and deduplicates collected compliance items via `pytest_collection_modifyitems` so each game root is validated once per test session. | `IMPLEMENTED` | `true` | `894ca` |

---

### F-FW-TESTING-002: Hard Content Integrity Validators (Config, Scenes, Items & Ink Story)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3918f`

Deterministic hard validators verify cross-file structural integrity across game configuration, asset catalogs, scene drawings, inventory items, and Ink narrative sources.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-TESTING-002-C-001` | `validate_game_config_paths` (`DOC-CFG-001`) and `validate_asset_catalog` (`DOC-AST-001-C-01`) fail with descriptive assertions if any configured asset directory, file path, or asset catalog target is missing on disk. | `IMPLEMENTED` | `true` | `e74f4` |
| `F-FW-TESTING-002-C-002` | `validate_scene_drawing_ids` (`ARC-GAM-005-C-01`) fails if any scene drawing lacks a non-empty string `id` or duplicates an `id` within the same scene file. | `IMPLEMENTED` | `true` | `c52ea` |
| `F-FW-TESTING-002-C-003` | `validate_item_narrative_duality` (`CDE-ITM-001-C-01`) enforces `item.<name>` canonical item IDs and requires a corresponding `has_<name>` global `VAR` in the compiled Ink story. | `IMPLEMENTED` | `true` | `b3941` |
| `F-FW-TESTING-002-C-004` | `validate_ink_knots` (`CDE-INK-003-C-01`), `validate_scene_visible_if_variables` (`CDE-INK-003-C-02`), and `validate_ink_story_freshness` (`CDE-INK-003-C-03`) verify Ink knot references, `visible_if` variable declarations, and compiled `.ink.json` mtime freshness across recursive `INCLUDE` trees. | `IMPLEMENTED` | `true` | `39889` |
| `F-FW-TESTING-002-C-005` | `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) include `ink:<knot>` payloads declared in `InventoryDatabaseModel.combinations[*].action` so item combination knots are validated for existence and not flagged as unreferenced. | `IMPLEMENTED` | `true` | `912b0` |
| `F-FW-TESTING-002-C-006` | `validate_object_sheet_manifests` (`DOC-OBJ-001`) discovers `Object-Sheet Manifest` files under `assets/shared/objects/` and `assets/scenes/**/objects/`, validates `ObjectSheetManifestModel`, verifies backing PNG existence, and verifies via Pillow that every `ObjectRegionModel` `(x, y, width, height)` lies strictly within the backing PNG dimensions. | `IMPLEMENTED` | `true` | `102c5` |
| `F-FW-TESTING-002-C-007` | `validate_sprite_manifests` (`DOC-SPR-001`) discovers `Sprite-Sheet Manifest` files under `assets/shared/sprites/` and `assets/scenes/**/sprites/` (skipping `*_definition.{yaml,yml,json}`), validates `SpriteManifestModel`, verifies backing PNG existence, and checks that all declared frame grid coordinates fit within the backing PNG dimensions. | `IMPLEMENTED` | `true` | `5fc2d` |
| `F-FW-TESTING-002-C-008` | `validate_parallax_layer_coverage` (`DOC-PRX-001`) inspects every discovered Scene Bundle's `scenery.layers` via Pillow and `calculate_parallax_layer_size` and fails if any non-repeating full-span background layer (`z_index < 0`, `visible_if is None`, zero axis offset) has insufficient world-space coverage for the camera scroll span (`scaled_w < virtual_width + max(0, (world_width - virtual_width) * scroll_factor_x)` for X when `not repeat_x`, and symmetrically for Y when `world_height > virtual_height` and `not repeat_y`). | `IMPLEMENTED` | `true` | `64852` |
| `F-FW-TESTING-002-C-009` | `validate_ink_knots` (`CDE-INK-003-C-01`) and `check_unreferenced_ink_knots` (`ADV-INK-001`) include `ink:<knot>` payloads declared in `ItemModel.look_action` and `GameplayConfig.fallback_look_payload` so item-examine and fallback-look knots are validated for existence and not flagged as unreferenced. | `IMPLEMENTED` | `true` | `28bba` |
| `F-FW-TESTING-002-C-010` | `validate_pickup_actions` (`CDE-PCK-001`) inspects every `pickup:` payload across all discovered Scene Bundles (standalone and embedded Hotspots), enforcing canonical `pickup:item.<id>` or `pickup:item.<id>:<i18n_key>` syntax (non-empty `<id>` and non-empty `<i18n_key>` when `:` is present), verifying that `item.<id>` exists in the inventory database and `has_item_<id>` exists in the compiled Ink story when loaded (`DR-006`), and ensuring any optional `<i18n_key>` is included in `collect_referenced_i18n_keys` (`I18N-REF-001`). | `DEFINED` | `false` | `a5d21` |

---

### F-FW-TESTING-003: Extended i18n Hard Validators (Duplicates, Values, Placeholders & References)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `8191c`

Extended localization validators complement `F-FW-I18N-004` (`validate_i18n_parity`) by catching duplicate keys, empty values, mismatched format placeholders, and broken cross-content i18n key references.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-TESTING-003-C-001` | `validate_i18n_no_duplicate_keys` (`I18N-DUP-001`) fails when duplicate translation keys appear within a single YAML/JSON file or across multiple catalog files for the same language. | `IMPLEMENTED` | `true` | `6d74c` |
| `F-FW-TESTING-003-C-002` | `validate_i18n_values_and_placeholders` (`I18N-VAL-001`) fails on empty/whitespace-only translation strings or mismatched `{placeholder}` variable sets relative to the default language. | `IMPLEMENTED` | `true` | `cd32e` |
| `F-FW-TESTING-003-C-003` | `validate_i18n_key_references` (`I18N-REF-001`) collects referenced keys from scenes, items, and Ink sources (`collect_referenced_i18n_keys`) and fails if any referenced key is missing from the default language catalog. | `IMPLEMENTED` | `true` | `f0f7b` |

---

### F-FW-TESTING-004: Non-Blocking Content Hygiene Advisories (`PACContentAdvisoryWarning`)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a4e48`

Content hygiene checks emit non-blocking `PACContentAdvisoryWarning` warnings for maintainability issues so teams can monitor content drift and optionally promote warnings to CI errors.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-TESTING-004-C-001` | Emits `PACContentAdvisoryWarning(UserWarning)` warnings without failing tests by default, supporting strict promotion via `-W error::pacframework.testing.PACContentAdvisoryWarning`. | `IMPLEMENTED` | `true` | `3661d` |
| `F-FW-TESTING-004-C-002` | `check_content_file_size_advisories` (`ADV-SIZE-001`) warns when scene, item, localization, or Ink source files exceed recommended authoring size thresholds. | `IMPLEMENTED` | `true` | `c1e6d` |
| `F-FW-TESTING-004-C-003` | `check_orphan_i18n_keys` (`ADV-I18N-001`), `check_i18n_key_namespace_alignment` (`ADV-I18N-002`), `check_identical_to_default_translations` (`ADV-I18N-003`), and `check_unreferenced_ink_knots` (`ADV-INK-001`) warn on unused keys, misaligned key namespaces, untranslated strings, and dead Ink knots. | `IMPLEMENTED` | `true` | `b1e3b` |
| `F-FW-TESTING-004-C-004` | `check_parallax_layer_coverage_advisories` (`ADV-PRX-001`) emits a `PACContentAdvisoryWarning` when any non-repeating foreground, offset, or conditional parallax layer (`z_index >= 0`, non-zero axis offset, or `visible_if is not None`) does not cover the full camera scroll span along an unrepeated axis. | `IMPLEMENTED` | `true` | `c8c3c` |
| `F-FW-TESTING-004-C-005` | `check_i18n_key_namespace_alignment` (`ADV-I18N-002`) additionally validates Scene Bundle localization catalogs (`assets/scenes/[<zone>/]<scene_id>/i18n/<lang>.yaml`) against `DR-008` type-first prefixes (`hotspot.<scene_id>.`, `dialogue.<scene_id>.`, `scene.<scene_id>.`), while retaining `dialogue.<scope>.` / `scene.<scope>.` checks for shared `dialogues/<scope>.yaml` and `scenes/<scope>.yaml` files. | `DEFINED` | `false` | `775b7` |

---

### F-FW-TESTING-005: Pre-Production Lifecycle Sync Validators (`doc/` to `assets/`)
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `9b880`

Optional, auto-detected lifecycle validators verify consistency between canonical pre-production design documents (`doc/00_concept/`, `doc/02_puzzles/`, `doc/06_production/`) and runtime project assets (`assets/config/`, `assets/shared/`, `assets/scenes/`) whenever `<game_root>/doc/` is present, acting as a silent no-op for projects without `doc/`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-TESTING-005-C-001` | `pytest_plugin.py` automatically registers pre-production lifecycle compliance items when `<game_root>/doc/` exists, and emits zero checks or errors when `<game_root>/doc/` is absent. | `IMPLEMENTED` | `true` | `46a66` |
| `F-FW-TESTING-005-C-002` | `validate_game_scope_config_sync` (`PRE-CFG-001`) parses `doc/00_concept/game_scope.md` (when present and non-template) and fails if its declared `Virtual Resolution` or `pixel_perfect_filter` contradicts `assets/config/game_config.{yaml,json}`. | `IMPLEMENTED` | `true` | `efb16` |
| `F-FW-TESTING-005-C-003` | `validate_preproduction_puzzle_sync` (`PRE-PUZ-001`) parses non-placeholder rows from `doc/02_puzzles/items_design.md` and `doc/02_puzzles/state_flags.md` and verifies `DR-006` consistency (`item.<id>` and `VAR has_item_<id>`) against `assets/shared/inventory/items.{yaml,yml,json}` and `assets/shared/story/common.ink` when those runtime files exist. | `IMPLEMENTED` | `true` | `a2d9e` |
| `F-FW-TESTING-005-C-004` | `validate_asset_tracker_scene_coverage` (`PRE-TRK-001`) verifies that every discovered `Scene Bundle` (`scene_id`) under `assets/scenes/` is listed in `doc/06_production/asset_tracker.md` when `asset_tracker.md` exists. | `IMPLEMENTED` | `true` | `b5fce` |
| `F-FW-TESTING-005-C-005` | `validate_storyboard_bundle_sync` (`PRE-STB-001`) verifies that non-placeholder `doc/04_storyboard/zones/<zone>/<scene_id>/scene_brief.md` entries are listed in `doc/06_production/asset_tracker.md` (when present) and match the `<zone>` of any corresponding runtime `Scene Bundle` under `assets/scenes/`. | `IMPLEMENTED` | `true` | `48531` |
| `F-FW-TESTING-005-C-006` | `validate_lpc_sprite_credits` (`PRE-LPC-001`) verifies that any `Sprite-Sheet Manifest` under `assets/` whose backing PNG is a standard `832x1344` LPC sheet has non-empty companion `<stem>_credits.csv` and `<stem>_credits.txt` attribution files in the same directory when `<game_root>/doc/` exists. | `IMPLEMENTED` | `true` | `fc3a3` |

---

## References

### Ref: Implementation Modules
- `src/pacframework/testing/__init__.py`
- `src/pacframework/testing/pytest_plugin.py`
- `src/pacframework/testing/validators_config.py`
- `src/pacframework/testing/validators_scenes.py`
- `src/pacframework/testing/validators_items.py`
- `src/pacframework/testing/validators_story.py`
- `src/pacframework/testing/validators_i18n.py`
- `src/pacframework/testing/validators_advisories.py`
- `src/pacframework/testing/validators_media.py`
- `src/pacframework/testing/validators_parallax.py`
- `src/pacframework/testing/validators_preproduction.py`
