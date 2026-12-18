---
id: DOC-FW-SPEC-COMPLETENESS-AUDIT
title: Framework Public Surface & FW Spec Completeness Audit Report
type: general
status: approved
description: Reverse-traceability audit (Public Surface -> FW-* Specs) across all 27 packages in src/pacframework/ and src/paccli/, pyproject.toml entrypoints, Pydantic authoring models, and developer extension hooks, providing gap classification and remediation inputs for TASK-307 and TASK-308.
tags: [documentation, engineering, report, audit, specification, framework, traceability]
---

# Framework Public Surface & `FW-*` Spec Completeness Audit Report

> **Audit Task:** [TASK-306](../tasks/active/TASK-306-audit-framework-public-surface-and-fw-spec-completeness.md)
> **Scope:** Read-only reverse-traceability audit of **100%** of packages under `src/pacframework/` (25 packages + `exceptions.py`), `src/paccli/` (2 packages + `main.py`/`__main__.py`), and `pyproject.toml` entrypoints against all **12** `FW-*` specifications in [docs/product/specs/fw/](../../product/specs/fw/README.md).
> **Follow-Up Tasks:** [TASK-307](../tasks/planned/TASK-307-remediate-fw-spec-gaps-and-add-spec-surface-anti-drift-compliance-rule.md) (Spec Remediation & Anti-Drift Rule), [TASK-308](../tasks/planned/TASK-308-author-framework-user-documentation-from-complete-fw-spec-catalog.md) (Framework User Documentation).

---

## 1. Executive Summary & Scorecard

The existing 12 `FW-*` specifications cover core runtime subsystems well, but reverse-traceability reveals one **entirely unspecified public package** (`src/pacframework/testing/`, ~1,797 LOC, 28 public exports) and **13 concrete feature/contract gaps** across existing `FW-*` specs — most notably keyboard shortcuts / `InputActionRegistry`, `SceneDebugRenderer`, the `EngineError` exception hierarchy, `PACGameConfig` sub-config fields, and `FW-LPC-CLI` path/command drift.

| Audit Classification | Package Count | Share | Summary |
| :--- | :---: | :---: | :--- |
| **`COVERED`** | 14 | 51.9% | Public surface matches existing `F-FW-*` features 1:1 (excluding `INTERNAL_ONLY` plumbing). |
| **`MISSING_FEATURE_IN_EXISTING_SPEC`** | 12 | 44.4% | Owning `FW-*` spec exists, but 1+ public symbols, config fields, hooks, or behaviors are undocumented (or drifted in `FW-LPC-CLI`). |
| **`MISSING_SPEC_CONTEXT`** | 1 | 3.7% | `src/pacframework/testing/` has no dedicated `FW-*` spec (only `validate_i18n_parity` is covered in `FW-I18N-004`). |
| **Total Audited Packages** | **27** | **100%** | 25 packages in `src/pacframework/` (+ `exceptions.py`) + 2 packages in `src/paccli/` + `pyproject.toml`. |

---

## 2. Complete Package & Entrypoint Reverse-Traceability Matrix

### 2.1 Framework Core & Top-Level (`src/pacframework/`)

| Package / Module | Key Public Surface, Models & Extension Hooks | Owning `FW-*` Spec & `F-FW-*` IDs | Classification |
| :--- | :--- | :--- | :--- |
| `src/pacframework/__init__.py` | `GameContext`, `GameEnvironmentBuilder`, `PACGameConfig`, `PACGameplayView`, `__version__`; built-in drawable & movement controller auto-registration | `FW-ENGINE-BOOTSTRAP` (`001`, `004`, `005`) | `COVERED` |
| `src/pacframework/exceptions.py` | `EngineError` + 12 subclasses (`SceneNotFoundError`, `HotspotError`, `InkEvaluationError`, `InventoryError`, `AssetNotFoundError`, `InvalidAssetManifestError`, `SchemaValidationError`, `ActionNotAvailableError`, `SaveGameError`, `SaveGameCorruptedError`, `SaveSlotNotFoundError`, `UIComponentNotFoundError`) | Distributed (`FW-ENGINE-BOOTSTRAP`, `FW-SCENE-RENDERING`, `FW-INTERACTION-INVENTORY`, `FW-NARRATIVE-CUTSCENES`, `FW-SAVEGAME`, `FW-UI-HUD`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/builder` | `GameEnvironmentBuilder`, `GameContextBuilder`, `GameUIBuilder` | `FW-ENGINE-BOOTSTRAP` (`004`), `FW-UI-HUD` (`005-C-002`) | `COVERED` |
| `src/pacframework/core` | `GameContext` (13 subsystem refs + `evaluate_condition_variable`) | `FW-ENGINE-BOOTSTRAP` (`004`), `FW-SCENE-RENDERING` (`002-C-003`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/assets` | `AssetCatalogModel`, `AssetItemModel` | `FW-ENGINE-BOOTSTRAP` (`002-C-003`) | `COVERED` |
| `src/pacframework/core/audio` | `AudioManager`, `AudioDriver`, `ArcadeAudioDriver`, `HeadlessAudioDriver`, `AudioBus`, `AttenuationModel`, `AudioEmitterModel` | `FW-AUDIO` (`001`..`004`) | `COVERED` |
| `src/pacframework/core/engine` | `PACGameConfig` (`from_file`, `from_dict`, `find_config_in_project`, `resolve_asset_path`), `AssetConfig`, `WindowConfig`, `ResolutionConfig`, `ControlsConfig`, `GameplayConfig`, `I18nConfig`, `AudioConfig` | `FW-ENGINE-BOOTSTRAP` (`001`, `002`), `FW-I18N` (`001`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/events` | `EventBus` (`subscribe`, `unsubscribe`, `publish`), `DialogType`, 22 immutable event dataclasses | `FW-ENGINE-BOOTSTRAP` (`006`) + domain specs | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/i18n` | `LocalizationManager` (`t`, `set_language`, `get_available_languages`, language listeners), `I18nManifest`, `LanguageInfo` | `FW-I18N` (`001`..`003`) | `COVERED` |
| `src/pacframework/core/inventory` | `InventoryManager`, `ItemModel`, `InventoryDatabaseModel`, `InventoryStateModel`, `item_id_to_var_name`, `var_name_to_item_id` | `FW-INTERACTION-INVENTORY` (`004`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/json` | `load_data_file` (`BINARY_IMAGE_EXTENSIONS` guard), `SceneLoader`, `create_registry_validator` | `FW-ENGINE-BOOTSTRAP` (`003`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/narrative` | `InkRunner` (`load_story`, `load_story_string`, `evaluate_knot`, `choose_choice`, `get/set_variable`, `export/import_state`), `parse_ink_events`, `CutsceneRunner` (`start/stop/skip_cutscene`), 12 `CutsceneStep*` models | `FW-NARRATIVE-CUTSCENES` (`001`, `002`, `005`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/navigation` | `Point`, `Dimension`, `Polygon`, `BoundingBox`, `PixelPoint`, `PixelPolygon`, `PixelBoundingBox`, `Direction`, `find_path`, `clamp_point_to_walkbox`, `clamp_point_outside_obstacles`, `create_ground_obstacle` | `FW-NAVIGATION-MOVEMENT` (`001`, `002`) | `COVERED` |
| `src/pacframework/core/navigation/controllers` | `MovementController`, `BaseMovementConfig`, `Destination*`, `Patrol*`, `Ellipse*`, `Stationary*` | `FW-NAVIGATION-MOVEMENT` (`003`, `004`) | `COVERED` |
| `src/pacframework/core/registries` | `ComponentRegistry`, `ComponentRegistration`, `drawable_registry`, `movement_registry`, `HotspotActionRegistry`, `InkEventRegistry`, `CutsceneStepRegistry`, `InputActionRegistry`, `KeyBinding` | `FW-ENGINE-BOOTSTRAP` (`005`), `FW-INTERACTION-INVENTORY` (`003`), `FW-NARRATIVE-CUTSCENES` (`003`, `005`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/core/savegame` | `SaveGameManager`, `SaveGameDataModel`, `SaveMetadataModel` | `FW-SAVEGAME` (`001`, `002`) | `COVERED` |
| `src/pacframework/core/scene` | `SceneModel` (`cutscenes`, `initial_cutscene`), `SceneryModel`, `SceneryLayerModel`, `WorldBoundsModel`, `PlayerSceneModel`, `SceneAudioConfig`, `SceneAudioTrackModel`, `DrawingBaseModel`, `PerspectiveScalingModel`, `SceneManager`, `evaluate_condition`, `PlayerCharacterEntity` | `FW-SCENE-RENDERING` (`001`..`004`), `FW-AUDIO` (`002`, `003`), `FW-INTERACTION-INVENTORY` (`001`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |

### 2.2 Presentation & Rendering (`src/pacframework/presentation/`, `src/pacframework/rendering/`)

| Package | Key Public Surface, Hooks & Drawables | Owning `FW-*` Spec & `F-FW-*` IDs | Classification |
| :--- | :--- | :--- | :--- |
| `src/pacframework/presentation` | `ViewportManager`, `ViewportRect`, `CameraController`, `PositionalTarget`, `CameraControllerProtocol`, `launch_preview_window` | `FW-VIEWPORT-CAMERA` (`001`..`004`), `FW-CLI` (`003-C-003`) | `COVERED` |
| `src/pacframework/presentation/commands` | `GameCommand`, `CommandContext`, `CommandDispatcher`, and 9 built-in commands (`ChangeScene`, `TogglePause`, `ToggleFullscreen`, `QuitGame`, `OpenSaveDialog`, `OpenLoadDialog`, `CloseModalDialog`, `SaveGame`, `LoadGame`) | `FW-INTERACTION-INVENTORY` (`006`) | `COVERED` |
| `src/pacframework/presentation/coordinators` | `GameplayAudioCoordinator`, `InteractionCoordinator`, `NarrativeCoordinator`, `SaveLoadCoordinator`, `GameplayViewportCoordinator`, `SceneTransitionCoordinator`, `WindowLifecycleCoordinator` | `FW-AUDIO` (`002`, `003`), `FW-INTERACTION-INVENTORY` (`003`, `005`), `FW-NARRATIVE-CUTSCENES` (`002`, `004`), `FW-SAVEGAME` (`003`, `004`), `FW-VIEWPORT-CAMERA` (`002`), `FW-SCENE-RENDERING` (`001`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/presentation/ui` | `PriorityUIManager`, `UIElementProtocol`, `InventoryUIProtocol`, `MenuUIProtocol`, `DialogUIProtocol`, `UIContainer`, `ArcadeGUIElement`, `HUDVisibilityController`, `DefaultInventoryUI`, `InventoryLayout`, `DefaultMenuUI`, `MenuAction`, `DefaultDialogUI`, `PauseModalUI`, `SaveLoadModalUI`, `SaveLoadMode`, `SaveSlotCard`, `SceneDebugRenderer` | `FW-UI-HUD` (`001`..`005`), `FW-SAVEGAME` (`004`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/presentation/views` | `PACGameplayView` | `FW-ENGINE-BOOTSTRAP` (`004`), `FW-UI-HUD` (`002-C-002`) | `COVERED` |
| `src/pacframework/rendering` | `EntitySpriteRenderer`, `StaticImageRenderer`, `calculate_entity_sprite_rect`, `calculate_entity_shadow_rect`, `calculate_drawbox_rect`, `project_bottom_left_to_top_left` | `FW-SCENE-RENDERING` (`004-C-003`, `006`) | `COVERED` |
| `src/pacframework/rendering/animation` | `ManifestSpriteSheet`, `SpriteManifestModel`, `SpriteSheetAnimationProvider`, `AnimationAction` | `FW-SCENE-RENDERING` (`005`) | `MISSING_FEATURE_IN_EXISTING_SPEC` |
| `src/pacframework/rendering/drawables` | `BaseDrawable`, `StaticImageDrawable`/`Model`, `AnimatedSpriteDrawable`/`Model`, `MovingImageDrawable`/`Model`, `PlayerDrawable` | `FW-SCENE-RENDERING` (`004`) | `COVERED` |

### 2.3 Testing, CLI & Packaging Entrypoints (`src/pacframework/testing/`, `src/paccli/`, `pyproject.toml`)

| Package / Entrypoint | Key Public Surface, Commands & Validators | Owning `FW-*` Spec & `F-FW-*` IDs | Classification |
| :--- | :--- | :--- | :--- |
| `src/pacframework/testing` | `pytest_plugin.py` (`--pac-game-root`, `--disable-pac-compliance`, `PACComplianceFile`, `PACComplianceItem`, `pac_game_root`, `pac_game_config`), 11 hard validators (`validators_config`, `validators_scenes`, `validators_items`, `validators_story`, `validators_i18n`), 5 advisory checks + `PACContentAdvisoryWarning` (`validators_advisories`) | *(None — only `validate_i18n_parity` is in `FW-I18N-004`)* | `MISSING_SPEC_CONTEXT` |
| `src/paccli` | Root Click group `pac` (`-h`/`--help`, `--version`), `python -m paccli`, subcommands `info`, `schema`, `preview`, `sprite`, `lpc-creator` | `FW-CLI` (`001`) | `COVERED` |
| `src/paccli/commands` | `info_cmd`, `schema_cmd` (`export`, 6-model `SCHEMA_REGISTRY`), `preview_cmd`, `sprite_cmd` (`build`), `lpc_creator_cmd` | `FW-CLI` (`001`..`004`), `FW-LPC-CLI` (`002`) | `MISSING_FEATURE_IN_EXISTING_SPEC` *(drift in `FW-LPC-CLI`)* |
| `pyproject.toml` (`[project.scripts]`, `[tool.poetry.packages]`) | `pac = "paccli.main:main"`, `pac-designer = "pacdesigner.main:main"`, packages `pacframework`, `pacdesigner`, `paccli`. *(Note: no `[project.entry-points."pytest11"]` declared; `pacframework.testing.pytest_plugin` requires explicit `-p` / `pytest_plugins` activation.)* | `FW-CLI` (`001-C-001`); `pac-designer` is `DSN-*` scope | `COVERED` |

---

## 3. 4-Bucket Gap Catalog

### 3.1 `MISSING_SPEC_CONTEXT` — Proposed New Spec: `FW-TESTING`

**Package:** `src/pacframework/testing/` (8 modules, ~1,797 LOC, 28 symbols in `__all__`).

This is a primary user-facing developer & QA capability of the framework — enabling zero-boilerplate validation of any PAC game project — yet it has no dedicated specification:

1. **Zero-Boilerplate Pytest Plugin & Fixtures (`pytest_plugin.py`):**
   - CLI options: `--pac-game-root`, `--disable-pac-compliance`.
   - Collection hooks: `pytest_collect_file`, `pytest_collection_modifyitems`, `PACComplianceFile`, `PACComplianceItem`.
   - Fixtures: `pac_game_root`, `pac_game_config`.
   - Auto-discovery of `game_config.{yaml,json}` and automatic execution of 11 hard checks + 5 advisory checks.
   - Explicit activation contract (`pytest_plugins = ["pacframework.testing.pytest_plugin"]` or `-p`, since no `pytest11` entry point is registered in `pyproject.toml`).
2. **Hard Content Integrity Validators:**
   - `validators_config.py`: `validate_game_config_paths` (`DOC-CFG-001`), `validate_asset_catalog` (`DOC-AST-001-C-01`).
   - `validators_scenes.py`: `validate_scene_drawing_ids` (`ARC-GAM-005-C-01`).
   - `validators_items.py`: `validate_item_narrative_duality` (`CDE-ITM-001-C-01` / DR-006 `item.*` ↔ Ink `VAR`).
   - `validators_story.py`: `validate_ink_knots` (`CDE-INK-003-C-01`), `validate_scene_visible_if_variables` (`CDE-INK-003-C-02`), `validate_ink_story_freshness` (`CDE-INK-003-C-03`), `collect_ink_source_files`, `extract_ink_dialogue_keys`.
   - `validators_i18n.py`: `validate_i18n_parity` (cross-referenced with `FW-I18N-004`), `validate_i18n_no_duplicate_keys` (`I18N-DUP-001`), `validate_i18n_values_and_placeholders` (`I18N-VAL-001`), `validate_i18n_key_references` (`I18N-REF-001`), `collect_referenced_i18n_keys`, `flatten_translation_dict`, `load_language_keys`.
3. **Non-Blocking Content Hygiene Advisories (`validators_advisories.py`):**
   - Warning class: `PACContentAdvisoryWarning(UserWarning)` (promotable to error via `-W error::pacframework.testing.PACContentAdvisoryWarning`).
   - Advisory checks: `check_content_file_size_advisories` (`ADV-SIZE-001`), `check_orphan_i18n_keys` (`ADV-I18N-001`), `check_i18n_key_namespace_alignment` (`ADV-I18N-002`), `check_identical_to_default_translations` (`ADV-I18N-003`), `check_unreferenced_ink_knots` (`ADV-INK-001`).

### 3.2 `MISSING_FEATURE_IN_EXISTING_SPEC` (13 Gaps Across Existing `FW-*` Specs)

| # | Target Spec | Gap Summary | Exact Unspecified Symbols / Fields |
| :-: | :--- | :--- | :--- |
| 1 | `FW-ENGINE-BOOTSTRAP` *(or `FW-UI-HUD`)* | **Input Action Registry, Keybinding Chords & Default Shortcuts** | `InputActionRegistry` (`register`, `bind_key`, `get_binding`, `apply_config`, `handle_key_press`), `register_input_action`, `InputActionContext`, `KeyBinding.from_str`, `ControlsConfig.keybindings` defaults (`quick_save: F5`, `quick_load: F9`, `toggle_debug: F3`, `toggle_fullscreen: F11`, `toggle_pause: P`), built-in handlers, and `WindowLifecycleCoordinator` event-to-window/modal wiring. |
| 2 | `FW-UI-HUD` | **Scene Debug Overlay Rendering** | `SceneDebugRenderer` (listed in *Scope & Boundaries* of `FW-UI-HUD.md`, but missing any `F-FW-UI-HUD-*` feature/constraint for walkbox, hotspot, and obstacle debug rendering). |
| 3 | `FW-ENGINE-BOOTSTRAP` *(+ owning domain specs)* | **Public Exception Hierarchy (`EngineError`)** | `EngineError` + 11 unspecified subclasses (`AssetNotFoundError`, `InvalidAssetManifestError`, `SchemaValidationError`, `SceneNotFoundError`, `ActionNotAvailableError`, `HotspotError`, `InventoryError`, `SaveGameError`, `SaveGameCorruptedError`, `SaveSlotNotFoundError`, `UIComponentNotFoundError`). Only `InkEvaluationError` is currently specified. |
| 4 | `FW-ENGINE-BOOTSTRAP` *(+ `FW-I18N`)* | **Declarative `PACGameConfig` Discovery & Sub-Config Fields** | `PACGameConfig.find_config_in_project`, `from_dict`, `resolve_asset_path`; `GameplayConfig` (`allow_scene_transitions`, `scene_file_override`, `starting_scene`, `player_start_position`, `initial_items`, `save_directory`, `max_slots`); `AssetConfig.player_spritesheet` alias; `I18nConfig.fallback_language`. |
| 5 | `FW-ENGINE-BOOTSTRAP` | **`EventBus` MRO Dispatch & Handler Error Isolation** | `EventBus.publish` superclass MRO delivery (deduplicated) and per-handler exception isolation; `ToggleDebugModeRequestedEvent`, `QuitGameRequestedEvent.is_confirmed`, `DialogType.PAUSE`/`SETTINGS`. |
| 6 | `FW-ENGINE-BOOTSTRAP` | **`load_data_file` Binary Image Guard** | `BINARY_IMAGE_EXTENSIONS` guard in `pacframework.core.json.load_data_file` raising `InvalidAssetManifestError` on accidental binary image reads. |
| 7 | `FW-NARRATIVE-CUTSCENES` | **Interactive Ink Choice Selection** | `InkRunner.choose_choice(index=...)` (choice index validation, continuation draining, tag/inline event extraction). |
| 8 | `FW-NARRATIVE-CUTSCENES` & `FW-SCENE-RENDERING` | **Scene-Level Cutscene Declarations & Runner Controls** | `SceneModel.cutscenes`, `SceneModel.initial_cutscene` (auto-played on scene load via `SceneTransitionCoordinator`), `CutsceneRunner.skip_cutscene()`, `stop_cutscene()`, `CutsceneStartRequestedEvent`. |
| 9 | `FW-SCENE-RENDERING` | **Scene Transition Isolation & Camera Snap** | `SceneTransitionCoordinator` enforcement of `config.gameplay.allow_scene_transitions` / `scene_file_override` (preview isolation) and camera world-bounds binding on transition. |
| 10 | `FW-SCENE-RENDERING` | **Custom Animation Provider Extension Contract** | `SpriteSheetAnimationProvider` protocol and `AnimationAction` enum exported from `pacframework.rendering.animation`. |
| 11 | `FW-SCENE-RENDERING` & `FW-INTERACTION-INVENTORY` | **Condition Evaluation Semantics (`not` & `has_<item>`)** | `evaluate_condition` support for `not <flag>` (alongside `!<flag>`) and `GameContext.evaluate_condition_variable` `has_<item>` inventory fallback when Ink is unavailable. |
| 12 | `FW-INTERACTION-INVENTORY` | **Declarative Item Schema Fields** | `ItemModel.combinable_with: list[str]` (plus `icon`, `name_key`) in `F-FW-INTERACTION-INVENTORY-004`. |
| 13 | `FW-LPC-CLI` *(Spec Drift)* | **Obsolete Path & Command Name in `FW-LPC-CLI.md`** | `FW-LPC-CLI.md` still references `src/pacframework/cli/` (actual: `src/paccli/commands/`) and `pac editor sprite` / `pac lpc creator` (actual: `pac lpc-creator`); `F-FW-LPC-CLI-002-C-002` remains `DRAFT` despite implemented `resolved_assets.is_dir()` check. |

### 3.3 `INTERNAL_ONLY` Modules & Symbols (Excluded from User Documentation)

| Package / Module | Internal Symbols | Rationale |
| :--- | :--- | :--- |
| `core/audio/fade_controller.py`, `emitter.py`, `emitter_manager.py`, `models.py` | `FadeController`, `AudioEmitter`, `AudioEmitterManager`, `AudioChannelStateModel`, `ActiveTrackModel`, `AudioEmitterStateModel` | Internal audio state machines & runtime snapshots behind `AudioManager` / `AudioEmitterModel`. |
| `core/narrative/cutscene_runner.py` | `_CutsceneContextImpl` | Private implementation of `CutsceneContext` protocol. |
| `core/navigation/astar.py`, `visibility_graph.py`, `protocols.py`, `geometry.py` | Internal graph/A* helpers, `NavigableEntity`, `Drawable`, `Updatable` | Algorithmic decomposition and internal typing protocols backing `find_path()`. |
| `core/navigation/controllers/base.py` | `StaticMovementController`, `NavigableMovementController` | Internal fallback controller and typing protocol. |
| `core/registries/cutscene.py`, `key_mapping.py` | `CutsceneState`, `EntityResolver`, `CameraResolver`, `StepExecutionResultModel`, `MOD_*`, `_KEY_NAME_MAP` | Internal runner state, resolver protocols, and low-level pyglet key tables. |
| `core/scene/entities.py`, `entities_animator.py` | `Entity`, `StaticSceneryEntity`, `MovingEntity`, `SpriteSheetAnimator` | Internal runtime entity/animator seam; authors interact via declarative scene models and `GameContext.player`. |
| `presentation/context.py`, `preview_bootstrap.py`, `ui/scene_section.py` | `PresentationContext`, `create_preview_environment`, `_inject_preview_state`, `SceneSection` | Internal view-wiring dataclasses, preview bootstrap helpers, and Arcade section adapter. |
| `rendering/animation/models.py` | `FrameSizeModel`, `AnimationConfigModel` | Internal Pydantic sub-models of `SpriteManifestModel`. |
| `builder/context_builder.py` | `_init_localization`, `_init_player` | Private builder initialization helpers. |
| `testing/*.py`, `paccli/commands/*.py` | All `_`-prefixed helpers, regex/meta constants, `generate_lpc_manifest_dict`, `CONTEXT_SETTINGS` | Private validator/CLI implementation details. |

### 3.4 `COVERED` Packages (14 / 27)

`src/pacframework/__init__.py`, `src/pacframework/builder`, `src/pacframework/core/assets`, `src/pacframework/core/audio`, `src/pacframework/core/i18n`, `src/pacframework/core/navigation`, `src/pacframework/core/navigation/controllers`, `src/pacframework/core/savegame`, `src/pacframework/presentation`, `src/pacframework/presentation/commands`, `src/pacframework/presentation/views`, `src/pacframework/rendering`, `src/pacframework/rendering/drawables`, and `src/paccli` (root CLI).

---

## 4. Actionable Remediation Plan for `TASK-307` & `TASK-308`

### 4.1 New Spec to Create in `TASK-307`: `docs/product/specs/fw/FW-TESTING.md` (`SPEC-FW-TESTING`)

- `F-FW-TESTING-001`: Zero-Boilerplate Pytest Plugin Auto-Discovery, CLI Options (`--pac-game-root`, `--disable-pac-compliance`), & Fixtures (`pac_game_root`, `pac_game_config`).
- `F-FW-TESTING-002`: Hard Content Integrity Validators (Config/Assets, Scene Drawing IDs, Item-Narrative Duality, Ink Knots/Variables/Freshness).
- `F-FW-TESTING-003`: Extended i18n Hard Validators (Duplicate Keys, Non-Empty Values & `{placeholder}` Parity, Cross-Content Key Referential Integrity; cross-referencing `FW-I18N-004`).
- `F-FW-TESTING-004`: Non-Blocking Content Hygiene Advisories (`PACContentAdvisoryWarning` for file size, orphan i18n keys, key-to-file namespace alignment, identical-to-default translations, unreferenced Ink knots).

### 4.2 Existing `FW-*` Spec Additions & Drift Fixes in `TASK-307`

- **`FW-ENGINE-BOOTSTRAP.md`:** Add `InputActionRegistry` & `KeyBinding` defaults (Gap #1), `EngineError` base/config/asset exceptions (Gap #3), `PACGameConfig` discovery & sub-config fields (Gap #4), `EventBus` MRO/error isolation (Gap #5), `load_data_file` binary-image guard (Gap #6).
- **`FW-UI-HUD.md`:** Add `SceneDebugRenderer` feature (Gap #2), `WindowLifecycleCoordinator` default shortcut/modal lifecycle wiring (Gap #1), and `UIComponentNotFoundError` (Gap #3).
- **`FW-NARRATIVE-CUTSCENES.md`:** Add `InkRunner.choose_choice` (Gap #7) and `CutsceneRunner.skip_cutscene`/`stop_cutscene` + `CutsceneStartRequestedEvent` (Gap #8).
- **`FW-SCENE-RENDERING.md`:** Add `SceneModel.cutscenes`/`initial_cutscene` (Gap #8), `SceneTransitionCoordinator` isolation & camera snap (Gap #9), `SpriteSheetAnimationProvider`/`AnimationAction` (Gap #10), `evaluate_condition` `not` & `has_<item>` fallback (Gap #11), and `SceneNotFoundError`/`ActionNotAvailableError` (Gap #3).
- **`FW-INTERACTION-INVENTORY.md`:** Add `ItemModel.combinable_with`/`icon`/`name_key` (Gap #12) and `HotspotError`/`InventoryError` (Gap #3).
- **`FW-SAVEGAME.md`:** Document `SaveGameError`, `SaveGameCorruptedError`, `SaveSlotNotFoundError` (Gap #3).
- **`FW-I18N.md`:** Document `I18nConfig.fallback_language` (Gap #4) and cross-reference `FW-TESTING` for extended i18n validators.
- **`FW-LPC-CLI.md`:** Fix stale `src/pacframework/cli/` path and `pac lpc-creator` command name (Gap #13).

### 4.3 Proposed Initial Surface Ownership Map for `TASK-307` Anti-Drift Rule

Candidate SSOT file (e.g., `docs/product/specs/fw/surface_ownership.yaml`) verified by a new project compliance rule `P-DOC-SPC-001` (checking that every package under `src/pacframework/` and `src/paccli/` and every `[project.scripts]` CLI entrypoint is mapped to a valid `FW-*` spec ID or explicitly marked `internal`):

```yaml
packages:
  src/pacframework: [FW-ENGINE-BOOTSTRAP]
  src/pacframework/builder: [FW-ENGINE-BOOTSTRAP, FW-UI-HUD]
  src/pacframework/core: [FW-ENGINE-BOOTSTRAP, FW-SCENE-RENDERING]
  src/pacframework/core/assets: [FW-ENGINE-BOOTSTRAP]
  src/pacframework/core/audio: [FW-AUDIO]
  src/pacframework/core/engine: [FW-ENGINE-BOOTSTRAP, FW-I18N]
  src/pacframework/core/events: [FW-ENGINE-BOOTSTRAP]
  src/pacframework/core/i18n: [FW-I18N]
  src/pacframework/core/inventory: [FW-INTERACTION-INVENTORY]
  src/pacframework/core/json: [FW-ENGINE-BOOTSTRAP]
  src/pacframework/core/narrative: [FW-NARRATIVE-CUTSCENES]
  src/pacframework/core/navigation: [FW-NAVIGATION-MOVEMENT]
  src/pacframework/core/navigation/controllers: [FW-NAVIGATION-MOVEMENT]
  src/pacframework/core/registries: [FW-ENGINE-BOOTSTRAP, FW-INTERACTION-INVENTORY, FW-NARRATIVE-CUTSCENES]
  src/pacframework/core/savegame: [FW-SAVEGAME]
  src/pacframework/core/scene: [FW-SCENE-RENDERING, FW-AUDIO, FW-INTERACTION-INVENTORY]
  src/pacframework/presentation: [FW-VIEWPORT-CAMERA, FW-CLI]
  src/pacframework/presentation/commands: [FW-INTERACTION-INVENTORY]
  src/pacframework/presentation/coordinators: [FW-AUDIO, FW-INTERACTION-INVENTORY, FW-NARRATIVE-CUTSCENES, FW-SAVEGAME, FW-VIEWPORT-CAMERA, FW-SCENE-RENDERING, FW-UI-HUD]
  src/pacframework/presentation/ui: [FW-UI-HUD, FW-SAVEGAME]
  src/pacframework/presentation/views: [FW-ENGINE-BOOTSTRAP, FW-UI-HUD]
  src/pacframework/rendering: [FW-SCENE-RENDERING]
  src/pacframework/rendering/animation: [FW-SCENE-RENDERING]
  src/pacframework/rendering/drawables: [FW-SCENE-RENDERING]
  src/pacframework/testing: [FW-TESTING]
  src/paccli: [FW-CLI]
  src/paccli/commands: [FW-CLI, FW-LPC-CLI]
entrypoints:
  pac: [FW-CLI, FW-LPC-CLI]
```

### 4.4 Persona-Based User Documentation Mapping for `TASK-308`

| User Persona | Primary `FW-*` Specs (After `TASK-307`) | Key User-Facing Topics |
| :--- | :--- | :--- |
| **Content Author** | `FW-SCENE-RENDERING`, `FW-NAVIGATION-MOVEMENT`, `FW-INTERACTION-INVENTORY`, `FW-NARRATIVE-CUTSCENES`, `FW-AUDIO`, `FW-I18N`, `FW-CLI`, `FW-LPC-CLI` | `game_config.yaml`, `room_*.yaml`, walkboxes/hotspots, Ink scripts & `INCLUDE` modules, cutscenes, sprite manifests, positional audio, i18n catalogs, `pac preview` / `pac sprite build` / `pac lpc-creator`. |
| **Python Game Developer** | `FW-ENGINE-BOOTSTRAP`, `FW-VIEWPORT-CAMERA`, `FW-UI-HUD`, `FW-SAVEGAME`, `FW-SCENE-RENDERING`, `FW-NARRATIVE-CUTSCENES` | `GameEnvironmentBuilder`, `EventBus`, `ComponentRegistry`, `InputActionRegistry` & keybindings, custom UI (`ArcadeGUIElement`), custom drawables/animation providers, `EngineError` handling, save/load API. |
| **QA & Test Engineer** | `FW-TESTING`, `FW-I18N`, `FW-CLI` | Zero-boilerplate pytest plugin (`--pac-game-root`, `--disable-pac-compliance`), 11 hard content validators, 5 `PACContentAdvisoryWarning` hygiene checks (`-W error::...`), `pac schema export`. |
