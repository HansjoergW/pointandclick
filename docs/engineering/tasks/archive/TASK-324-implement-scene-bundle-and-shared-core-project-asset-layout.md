---
id: TASK-324
title: Implement Scene-Bundle and Shared-Core Project Asset Layout
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-324: Implement Scene-Bundle and Shared-Core Project Asset Layout."
tags: [task, feature_implementation]
---

# TASK-324: Implement Scene-Bundle and Shared-Core Project Asset Layout

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - SpecSession: [SPEC-SESSION-022](../../specs/archive/SPEC-SESSION-022-project-asset-layout.md)
  - Specifications: [FW-PROJECT-LAYOUT.md](../../../product/specs/fw/FW-PROJECT-LAYOUT.md), [FW-ENGINE-BOOTSTRAP.md](../../../product/specs/fw/FW-ENGINE-BOOTSTRAP.md), [FW-I18N.md](../../../product/specs/fw/FW-I18N.md), [FW-TESTING.md](../../../product/specs/fw/FW-TESTING.md), [DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md), [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
  - Domain Glossary: [glossary.md](../../../domain/glossary.md) (`Scene Bundle`, `Shared Core`, `Zone`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `P-CDE-QT6-001`..`016`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `29676cfd-c720-431b-a45a-1e53bd714e8d`
  - **Implementation Conversation ID:** `192de921-bfdb-4d24-ac6f-74de02a08676`
  - **Retrospective Conversation ID:** `192de921-bfdb-4d24-ac6f-74de02a08676`
  - **Design & Thought Log:** [TASK-324-thoughts.md](../../../scratch/TASK-324-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-324-preparation-logs.zip](./TASK-324-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-324-logs.zip](./TASK-324-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-324-retro-logs.zip](./TASK-324-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Replace the legacy flat `assets/data/scenes/` directory convention across `pacframework`, `pacdesigner`, `pacframework.testing`, and `demo_game/` with the canonical **Scene-Bundle + Shared-Core** project asset layout defined in [FW-PROJECT-LAYOUT.md](../../../product/specs/fw/FW-PROJECT-LAYOUT.md). Every Scene becomes a self-contained bundle (`assets/scenes/[<zone>/]<scene_id>/scene.yaml` + local `backgrounds/`, `objects/`, optional `sprites/`, `audio/`, `story.ink`, `i18n/`) with scene-local-first path resolution, while reusable game-wide resources live in `assets/shared/` and `pacdesigner` surfaces the active Scene Bundle's assets first.

### 2. Functional & Technical Acceptance Criteria
- [x] **Canonical Layout & `AssetConfig` Defaults (`F-FW-PROJECT-LAYOUT-001`, `002`):**
  - `AssetConfig` defaults `scenes_dir` to `<assets_dir>/scenes`, `shared_dir` to `<assets_dir>/shared`, `items_file` to `<assets_dir>/shared/inventory/items.{yaml,yml,json}`, `player_sprite` to `<assets_dir>/shared/sprites/player/player.yaml`, `ink_story_file` to `<assets_dir>/shared/story/main_story.json` (optional), and `i18n` manifest to `<assets_dir>/shared/i18n/i18n_manifest.{yaml,yml,json}` (optional).
  - Explicit path overrides in `game_config` take precedence without silently falling back on missing explicit paths.
- [x] **Scene-Bundle Discovery & Uniqueness (`F-FW-PROJECT-LAYOUT-003`):**
  - `SceneLoader` discovers `scene.{yaml,yml,json}` strictly at 0 or 1 `<zone>` level beneath `scenes_dir` (`^[A-Za-z0-9_-]+$`), ignoring deeper subfolders (`objects/`, `sprites/`, `i18n/`).
  - Mismatched `scene.id != bundle_dir.name`, duplicate `scene_id` across Zones, or multiple `scene.{yaml,yml,json}` files in one bundle raise deterministic validation errors.
  - Discovery exposes optional `zone: str | None` metadata while runtime scene lookup/transitions address scenes strictly by `scene_id`.
- [x] **Scene-Local-First Asset Path Resolution (`F-FW-PROJECT-LAYOUT-004`):**
  - Relative asset paths in `scene.yaml` resolve against `<scene_bundle_dir>/<path>` first, falling back to `<assets_dir>/<path>`; `shared/...` resolves directly against `<assets_dir>/shared/...`; companion manifests (`Object-Sheet Manifest`, `Sprite-Sheet Manifest`) resolve internal `image` paths relative to the manifest directory first, then `<assets_dir>`.
  - Relative paths escaping `assets_dir` via `..` raise a deterministic validation error.
  - Moving a Scene Bundle between Zones preserves all internal and `shared/` references without editing `scene.yaml`.
  - Staged `Scene Debug View` previews (`.pac/staging/staged_scene.yaml`) resolve scene-local paths against the real `<scene_bundle_dir>` rather than `.pac/staging/`.
- [x] **Distributed i18n, Ink Composition & Content Validation (`F-FW-PROJECT-LAYOUT-005`):**
  - `LocalizationManager` loads `assets/shared/i18n/<lang>/` and merges `assets/scenes/[<zone>/]<scene_id>/i18n/<lang>.{yaml,yml,json}`.
  - `pacframework.testing.pytest_plugin` validates Scene Bundles, `scene.id == bundle_dir.name`, global uniqueness, single-format integrity, scene-local/shared asset paths, and distributed i18n catalogs.
- [x] **Scene Designer Bundle Discovery, Grouped Switcher & Scaffolding (`F-FW-PROJECT-LAYOUT-006`):**
  - `DocumentContext` and toolbar scene switcher list all Scene Bundles sorted and labeled with optional Zone prefix (`town / saloon_int` or `saloon_int`).
  - `NewSceneDialog` exposes an optional `Zone` editable combobox (`^[A-Za-z0-9_-]+$` when non-empty) and validates global `Scene ID` uniqueness across all Zones.
  - First `Save Scene` / `Save Scene As...` pre-populates `<project_root>/assets/scenes/[<zone>/]<scene_id>/scene.yaml` and creates `backgrounds/` and `objects/` subdirectories on save.
- [x] **Scene Designer Picker Ergonomics (`F-FW-PROJECT-LAYOUT-007`):**
  - `ScopedAssetPicker` defaults to `<scene_bundle_dir>/backgrounds`, `objects`, or `sprites` (when present) for saved scenes, provides one-click Scene/Shared quick-switch, and serializes in-bundle selections as scene-local relative paths and external selections as `assets/`-relative paths (`shared/...`).
  - `AudioPreviewPicker` defaults to `<scene_bundle_dir>/audio` when non-empty (else `assets/shared/audio/<bus>`), provides Scene/Shared quick-switch, and uses the same serialization rule.
- [x] **`demo_game/assets/` Migration & Documentation Sync:**
  - `demo_game/assets/` is fully migrated to `config/`, `shared/`, and `scenes/<zone>/<scene_id>/` (with recompiled `shared/story/main_story.json`), `pyproject.toml` compliance paths updated (`P-DES-ARC-003`), all `demo_game/tests/` passing, and user docs updated.
- [x] **E2E Coverage & Full Quality Gate:**
  - All `FW-PROJECT-LAYOUT` features/constraints are covered by unit & E2E tests, registered in `docs/product/usecases/fw/e2e_coverage.yaml`, synced to `IMPLEMENTED` / `tested: true` in `FW-PROJECT-LAYOUT.md`, and `poetry run python run_qa.py` passes cleanly (>=90% coverage).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-PROJECT-LAYOUT-001` | Feature | Canonical Scene-Bundle + Shared-Core layout (`C-001..C-004`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-002` | Feature | `AssetConfig` Shared-Core & Scene-Bundle defaults (`C-001..C-003`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-003` | Feature | 0..1 Zone discovery, `id == dir`, uniqueness, single format (`C-001..C-004`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-004` | Feature | Scene-local-first path resolution, manifests, staged preview (`C-001..C-005`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-005` | Feature | Distributed scene i18n, Ink `story.ink`, pytest plugin (`C-001..C-003`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-006` | Feature | Designer bundle discovery, grouped switcher, `NewSceneDialog` (`C-001..C-004`) | [x] | [x] | [x] |
| `F-FW-PROJECT-LAYOUT-007` | Feature | Scene-scoped `ScopedAssetPicker` & `AudioPreviewPicker` (`C-001..C-004`) | [x] | [x] | [x] |
| `F-FW-ENGINE-BOOTSTRAP-002-C-001` | Constraint | Update superseded flat `data/scenes/` default to Scene-Bundle + Shared-Core | [x] | [x] | [x] |
| `F-DSN-PROJECT-IO-007-C-004` | Constraint | Update superseded Save-As default path to `assets/scenes/[<zone>/]<scene_id>/scene.yaml` | [x] | [x] | [x] |

- **Data Model Changes:**
  - `AssetConfig`: add `shared_dir: Path` (derived default `<assets_dir>/shared`), update default derivations (`scenes_dir = <assets_dir>/scenes`, `items_file = <assets_dir>/shared/inventory/items.{yaml,yml,json}`, `player_sprite = <assets_dir>/shared/sprites/player/player.yaml`, `ink_story_file = <assets_dir>/shared/story/main_story.json`, `i18n` manifest = `<assets_dir>/shared/i18n/i18n_manifest.{yaml,yml,json}`). Clean replacement (no legacy `data/scenes/` shims).
  - `GameplayConfig`: add optional `scene_bundle_dir: Path | None = None` so staged `Scene Debug View` runs (`scene_file_override` in `.pac/staging/`) preserve the real `<scene_bundle_dir>` for scene-local asset resolution.
  - `SceneBundleInfo` (frozen dataclass in `src/pacframework/core/json/loader.py`): `scene_id: str`, `scene_file: Path`, `bundle_dir: Path`, `zone: str | None = None`.
  - `SceneManager`: store `current_scene_bundle_dir: Path | None` upon scene load so runtime renderers/audio coordinators resolve scene-local paths seamlessly.
- **Interface & API Changes:**
  - `SceneLoader.discover_scene_bundles(*, scenes_path: Path | str) -> list[SceneBundleInfo]`
  - `SceneLoader.find_scene_bundle(*, scenes_path: Path | str, scene_id: str) -> SceneBundleInfo`
  - `PACGameConfig.resolve_scene_asset_path(*, asset_path: str | Path, scene_bundle_dir: Path | None = None) -> Path` (scene-local first unless `shared/` prefix, fallback `assets_dir`, reject `..` escaping `assets_dir`).
  - `ProjectResolver.discover_scene_bundles(*, project_root: Path) -> list[SceneBundleInfo]` & `ProjectResolver.list_zones(*, project_root: Path) -> list[str]` & `ProjectResolver.format_asset_path(*, target_path: Path, project_root: Path, scene_bundle_dir: Path | None = None) -> str`.
  - `NewSceneDialog`: add optional `Zone` editable `QComboBox` (returning `zone: str | None` alongside `scene_id` and `background_image`).
  - `ScopedAssetPicker` & `AudioPreviewPicker`: accept optional `scene_bundle_dir: Path | None = None` keyword-only argument; add Scene/Shared quick-switch buttons; serialize via `ProjectResolver.format_asset_path(...)`.
- **Design Decisions & Patterns:**
  - **No Legacy Shims:** Cleanly replace flat `assets/data/scenes/` conventions everywhere (`pacframework`, `pacdesigner`, `demo_game`, `pyproject.toml`) to prevent dual-path ambiguity.
  - **Keep `DocumentContext` Lean (`CDE-PYT-018`):** `src/pacdesigner/state/document_context.py` is currently 629 LOC (advisory zone). All new recursive bundle discovery, zone listing, and relative path formatting logic MUST live in `ProjectResolver` (101 LOC) rather than growing `DocumentContext`.
  - **Keep `ScopedAssetPicker` & `pytest_plugin` Below Hard Ceiling:** Extract helper methods cleanly (`_init_scope_shortcuts()`, `_resolve_initial_scope_dir()` in `ScopedAssetPicker` per `CDE-PYT-021`) so both remain well under 600 LOC.
  - **PySide6 C++ Binding Whitelist (`P-CDE-PYT-007`):** Check any new Qt widget methods (`QPushButton`, `QComboBox.setEditable`, etc.) against `[tool.compliance.keyword_only_calls]` in `pyproject.toml`; add missing C++ bindings upfront if needed.
- **Declarative Overrides & Behavior Suppression:**
  - Staged preview resolution uses declarative `GameplayConfig.scene_bundle_dir: Path | None = None` passed via CLI/config rather than runtime monkey-patching of `SceneLoader` or `PACGameConfig`.
- **Target Files & Work Packages:**
  - [x] **WP1: Framework Core — `AssetConfig`, Scene-Bundle Discovery & Scene-Local Path Resolution (`F-FW-PROJECT-LAYOUT-001..004`)**
    - Source: `src/pacframework/core/engine/asset_config.py`, `src/pacframework/core/engine/game_config.py`, `src/pacframework/core/json/loader.py`, `src/pacframework/core/scene/scene_manager.py`, `src/pacframework/rendering/object_sheet.py`, `src/pacframework/rendering/animation/manifest.py`, `src/pacframework/presentation/preview_bootstrap.py`, `docs/product/specs/fw/FW-ENGINE-BOOTSTRAP.md`
    - Tests: `tests/functional/unit/pacframework/core/engine/test_asset_config.py`, `tests/functional/unit/pacframework/core/engine/test_game_config.py`, `tests/functional/unit/pacframework/core/json/test_loader.py`, `tests/functional/unit/pacframework/core/scene/test_scene_manager.py`, `tests/functional/unit/pacframework/rendering/test_object_sheet.py`, `tests/functional/unit/pacframework/rendering/animation/test_manifest.py`, `tests/functional/unit/pacframework/presentation/test_preview_bootstrap.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Distributed Scene Localization & Pytest Content Validation Plugin (`F-FW-PROJECT-LAYOUT-005`)**
    - Source: `src/pacframework/core/i18n/localization_manager.py`, `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/core/i18n/test_localization_manager.py`, `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Scene Designer Bundle Discovery, Grouped Switcher & New Scene Scaffolding (`F-FW-PROJECT-LAYOUT-006`)**
    - Source: `src/pacdesigner/state/project_resolver.py`, `src/pacdesigner/state/document_context.py`, `src/pacdesigner/app/workspace_coordinator.py`, `src/pacdesigner/app/main_window_file_actions.py`, `src/pacdesigner/dialogs/new_scene_dialog.py`, `src/pacdesigner/preview/subprocess_runner.py`, `docs/product/specs/dsn/DSN-PROJECT-IO.md`
    - Tests: `tests/functional/unit/pacdesigner/state/test_project_resolver.py` (NEW), `tests/functional/unit/pacdesigner/state/test_document_context.py`, `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`, `tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py`, `tests/functional/unit/pacdesigner/dialogs/test_new_scene_dialog.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Scene Designer Scene-Scoped `ScopedAssetPicker` & `AudioPreviewPicker` (`F-FW-PROJECT-LAYOUT-007`)**
    - Source: `src/pacdesigner/dialogs/scoped_asset_picker.py`, `src/pacdesigner/dialogs/audio_preview_picker.py`, `src/pacdesigner/hierarchy/add_drawing_dialog.py`, `src/pacdesigner/inspector/drawing_visual_section.py`, `src/pacdesigner/inspector/environment/environment_inspector.py`, `src/pacdesigner/inspector/layer_inspector.py`, `src/pacdesigner/inspector/drawing_audio_section.py`, `src/pacdesigner/inspector/environment/audio_inspector.py`, `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/dialogs/test_scoped_asset_picker.py`, `tests/functional/unit/pacdesigner/dialogs/test_audio_preview_picker.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Migrate `demo_game/assets/`, Compliance Configs & User Documentation**
    - Source: `demo_game/assets/**` (restructured into `config/game_config.yaml`, `shared/{inventory,sprites,objects,audio,i18n,story}/`, `scenes/noir/{room_street,room_alley,room_inside,room_wide_street}/scene.yaml`, and `scenes/wild_west/room_wild_west/scene.yaml` with local `backgrounds/`, `objects/`, `story.ink`, `i18n/`, plus recompiled `shared/story/main_story.json` via `localtools/inklecate/`), `pyproject.toml` (`P-DES-ARC-003` `scenes_dir = "demo_game/assets/scenes"`, `DOC-AST-003` `yaml_globs` adding `"*assets/scenes/*"`), `docs/user/framework/quickstart.md`, `docs/user/framework/content-author/project-and-config.md`, `docs/user/designer/`
    - Tests: `demo_game/tests/test_main.py`, `demo_game/tests/compliance/test_game_compliance.py`, `demo_game/tests/compliance/test_world_showcase_specs.py`, `demo_game/tests/integration/views/test_gameplay_camera.py`, `demo_game/tests/integration/views/test_gameplay_loop.py` + `poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=demo_game`
    - Gate: Targeted pytest (`demo_game/tests/`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: E2E Tests, Use Cases & Spec Synchronization (`DOC-SPC-006`)**
    - Source: `docs/product/specs/fw/FW-PROJECT-LAYOUT.md` (`IMPLEMENTED` / `tested: true` + synced hashes), `docs/product/usecases/fw/UC-FW-*.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
    - Tests: `tests/functional/e2e/pacframework/test_project_layout_e2e.py` (NEW), `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP7: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/core/engine/asset_config.py` | Source | 111 | +40 | Keep (Green zone ~151 LOC) |
  | `src/pacframework/core/engine/game_config.py` | Source | 347 | +45 | Keep (Green zone ~392 LOC) |
  | `src/pacframework/core/json/loader.py` | Source | 124 | +95 | Keep (Green zone ~219 LOC) |
  | `src/pacframework/core/scene/scene_manager.py` | Source | 376 | +25 | Keep (Green zone ~401 LOC) |
  | `src/pacframework/core/i18n/localization_manager.py` | Source | 170 | +45 | Keep (Green zone ~215 LOC) |
  | `src/pacframework/rendering/object_sheet.py` | Source | 230 | +20 | Keep (Green zone ~250 LOC) |
  | `src/pacframework/rendering/animation/manifest.py` | Source | 186 | +15 | Keep (Green zone ~201 LOC) |
  | `src/pacframework/presentation/preview_bootstrap.py` | Source | 162 | +20 | Keep (Green zone ~182 LOC) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 473 | +60 | Monitor (~533 LOC advisory; extract bundle checks helper if >580 LOC) |
  | `src/pacdesigner/state/project_resolver.py` | Source | 101 | +95 | Keep (Green zone ~196 LOC; absorbs bundle discovery & path formatting) |
  | `src/pacdesigner/state/document_context.py` | Source | 629 | +15 | Keep minimal (~644 LOC advisory; delegate discovery/formatting to `ProjectResolver`) |
  | `src/pacdesigner/app/workspace_coordinator.py` | Source | 335 | +35 | Keep (Green zone ~370 LOC) |
  | `src/pacdesigner/app/main_window_file_actions.py` | Source | 218 | +35 | Keep (Green zone ~253 LOC) |
  | `src/pacdesigner/dialogs/new_scene_dialog.py` | Source | 142 | +50 | Keep (Green zone ~192 LOC) |
  | `src/pacdesigner/dialogs/scoped_asset_picker.py` | Source | 446 | +65 | Monitor (~511 LOC advisory; decompose `_init_scope_shortcuts` / `_resolve_initial_scope_dir`) |
  | `src/pacdesigner/dialogs/audio_preview_picker.py` | Source | 198 | +45 | Keep (Green zone ~243 LOC) |
  | `src/pacdesigner/hierarchy/add_drawing_dialog.py` | Source | 173 | +5 | Keep (Green zone ~178 LOC) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 434 | +5 | Keep (Green zone ~439 LOC) |
  | `src/pacdesigner/inspector/environment/environment_inspector.py` | Source | 106 | +5 | Keep (Green zone ~111 LOC) |
  | `src/pacdesigner/inspector/layer_inspector.py` | Source | 334 | +5 | Keep (Green zone ~339 LOC) |
  | `src/pacdesigner/inspector/drawing_audio_section.py` | Source | 302 | +5 | Keep (Green zone ~307 LOC) |
  | `src/pacdesigner/inspector/environment/audio_inspector.py` | Source | 252 | +5 | Keep (Green zone ~257 LOC) |
  | `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py` | Source | 377 | +5 | Keep (Green zone ~382 LOC) |
  | `src/pacdesigner/preview/subprocess_runner.py` | Source | 138 | +15 | Keep (Green zone ~153 LOC) |
  | `tests/functional/unit/pacframework/core/engine/test_asset_config.py` | Test | 56 | +60 | Keep (Green zone ~116 LOC) |
  | `tests/functional/unit/pacframework/core/engine/test_game_config.py` | Test | 304 | +65 | Keep (Green zone ~369 LOC) |
  | `tests/functional/unit/pacframework/core/json/test_loader.py` | Test | 106 | +120 | Keep (Green zone ~226 LOC) |
  | `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` | Test | 128 | +40 | Keep (Green zone ~168 LOC) |
  | `tests/functional/unit/pacframework/core/i18n/test_localization_manager.py` | Test | 189 | +60 | Keep (Green zone ~249 LOC) |
  | `tests/functional/unit/pacframework/rendering/test_object_sheet.py` | Test | 253 | +35 | Keep (Green zone ~288 LOC) |
  | `tests/functional/unit/pacframework/rendering/animation/test_manifest.py` | Test | 96 | +25 | Keep (Green zone ~121 LOC) |
  | `tests/functional/unit/pacframework/presentation/test_preview_bootstrap.py` | Test | 354 | +45 | Keep (Green zone ~399 LOC) |
  | `tests/functional/unit/pacframework/testing/test_pytest_plugin.py` | Test | 398 | +80 | Keep (Green zone ~478 LOC) |
  | `tests/functional/unit/pacdesigner/state/test_project_resolver.py` | Test (NEW) | 0 | +140 | New mirrored unit test (Green zone ~140 LOC) |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 353 | +40 | Keep (Green zone ~393 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 264 | +50 | Keep (Green zone ~314 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py` | Test | 92 | +45 | Keep (Green zone ~137 LOC) |
  | `tests/functional/unit/pacdesigner/dialogs/test_new_scene_dialog.py` | Test | 73 | +70 | Keep (Green zone ~143 LOC) |
  | `tests/functional/unit/pacdesigner/dialogs/test_scoped_asset_picker.py` | Test | 203 | +90 | Keep (Green zone ~293 LOC) |
  | `tests/functional/unit/pacdesigner/dialogs/test_audio_preview_picker.py` | Test | 60 | +60 | Keep (Green zone ~120 LOC) |
  | `tests/functional/e2e/pacframework/test_project_layout_e2e.py` | Test (NEW) | 0 | +180 | New E2E test suite (Green zone ~180 LOC) |
  | `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` | Test | 136 | +80 | Keep (Green zone ~216 LOC) |
  | `demo_game/tests/test_main.py` | Test | 93 | +10 | Keep (Green zone ~103 LOC) |
  | `demo_game/tests/compliance/test_game_compliance.py` | Test | 26 | +5 | Keep (Green zone ~31 LOC) |
  | `demo_game/tests/compliance/test_world_showcase_specs.py` | Test | 110 | +15 | Keep (Green zone ~125 LOC) |
  | `demo_game/tests/integration/views/test_gameplay_camera.py` | Test | 126 | +15 | Keep (Green zone ~141 LOC) |
  | `demo_game/tests/integration/views/test_gameplay_loop.py` | Test | 329 | +15 | Keep (Green zone ~344 LOC) |
- **ADR Reference:** None (architectural contract fully defined in `SPEC-FW-PROJECT-LAYOUT` / `SPEC-SESSION-022`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1 — Framework Core & Path Resolution:** `asset_config.py`, `game_config.py`, `loader.py`, `scene_manager.py`, `object_sheet.py`, `manifest.py`, `parallax_scenery_renderer.py`, `scene_section.py`, `static_image.py`, `moving_image.py`, `animated_sprite.py`, `scene_coordinator.py`, `audio_coordinator.py`, `preview_bootstrap.py`, `paccli/commands/preview.py`
- [x] **WP2 — Distributed i18n & Pytest Plugin:** `localization_manager.py`, `context_builder.py`, `pytest_plugin.py`, `validators_scenes.py`, `validators_i18n.py`, `validators_story.py`, `validators_advisories.py`
- [x] **WP3 — Scene Designer Discovery, Switcher & Scaffolding:** `project_resolver.py`, `document_context.py`, `main_window.py`, `main_window_file_actions.py`, `new_scene_dialog.py`, `preview/models.py`, `subprocess_runner.py`, `preview_actions_coordinator.py`, `drawable_projection.py`
- [x] **WP4 — Scene-Scoped Asset & Audio Pickers:** `scoped_asset_picker.py`, `audio_preview_picker.py`, `add_drawing_dialog.py`, `drawing_visual_section.py`, `environment_inspector.py`, `layer_inspector.py`, `drawing_audio_section.py`, `audio_inspector.py`, `static_audio_emitter_inspector.py`
- [x] **WP5 — `demo_game/assets/` Migration, Compliance Rules & User Docs:** `demo_game/assets/**`, `pyproject.toml`, `rules/compliance/game/asset_rules.py`, `docs/engineering/guidelines/game.md`, `docs/user/framework/quickstart.md`, `docs/user/framework/content-author/project-and-config.md`, `GAME-*-SHOWCASE.md`
- [x] **WP6 — Spec & Use Case Sync:** `FW-PROJECT-LAYOUT.md`, `FW-ENGINE-BOOTSTRAP.md`, `DSN-PROJECT-IO.md`, `UC-FW-013-scene-bundle-and-shared-core-project-layout.md`, `docs/product/usecases/fw/e2e_coverage.yaml`, `docs/product/usecases/dsn/e2e_coverage.yaml`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests:** `test_asset_config.py`, `test_game_config.py`, `test_loader.py`, `test_scene_manager.py`, `test_object_sheet.py`, `test_manifest.py`, `test_preview_bootstrap.py`, `test_localization_manager.py`, `test_pytest_plugin.py`, `test_project_resolver.py` (NEW), `test_document_context.py`, `test_main_window.py`, `test_main_window_file_actions.py`, `test_new_scene_dialog.py`, `test_scoped_asset_picker.py`, `test_audio_preview_picker.py`, plus aligned unit/validator test fixtures.
- [x] **Integration & E2E Tests:** `test_project_layout_e2e.py` (NEW), `test_workspace_lifecycle_e2e.py`, `demo_game/tests/**`, plus aligned framework & designer E2E sandboxes.

### 3. Execution Log / Notes
- **WP1 Completed:** Updated `AssetConfig`, `PACGameConfig`, `SceneLoader`, `SceneManager`, `object_sheet.py`, `manifest.py`, `parallax_scenery_renderer.py`, `scene_section.py`, drawables, `audio_coordinator.py`, `scene_coordinator.py`, `preview_bootstrap.py`, `paccli/commands/preview.py`, and `FW-ENGINE-BOOTSTRAP.md` (`F-FW-ENGINE-BOOTSTRAP-002-C-001` hash `7a350`). Targeted WP1 tests (52 passed) + preflight passed.
- **WP2 Completed:** Added distributed scene-local i18n loading to `LocalizationManager` and `GameContextBuilder`, updated `validators_i18n.py`, `validators_scenes.py` (`validate_scene_bundles`), `validators_story.py`, `validators_advisories.py`, and `pytest_plugin.py` (`test_scene_bundles`, `main.ink` root discovery). Targeted WP2 unit tests (18 passed) and static checks passed.
- **WP3 Completed:** Added `discover_scene_bundles`, `list_zones`, `format_bundle_label`, `format_asset_path`, and Scene-Local-First `resolve_asset_path` in `ProjectResolver`; added `scene_bundle_dir`/`pending_zone`/`discover_scene_bundles` to `DocumentContext`; updated `MainWindow` toolbar scene switcher to `zone / scene_id` labels; added optional `Zone` editable combobox & validation to `NewSceneDialog`; updated `MainWindowFileActions` Save-As bundle scaffolding (`backgrounds/` & `objects/`); wired `scene_bundle_dir` into `PreviewConfigModel`/`SubprocessPreviewRunner`/`PreviewActionsCoordinator`; synced `DSN-PROJECT-IO.md` (`F-DSN-PROJECT-IO-007-C-004` hash `69c55`). Targeted WP3 tests (34 passed) + static checks passed.
- **WP4 Completed:** Updated `ScopedAssetPicker` and `AudioPreviewPicker` with Scene-Bundle-first default scope, one-click Scene/Shared quick-switch shortcuts, and `ProjectResolver.format_asset_path` serialization (scene-local inside bundle, `shared/...` outside); wired `scene_bundle_dir` across all 7 inspector/dialog callers. Targeted WP4 tests (9 passed) + full preflight (8/8) passed.
- **WP5 Completed:** Migrated `demo_game/assets/` into `config/`, `shared/`, `scenes/noir/{room_street,room_alley,room_inside,room_wide_street}/`, and `scenes/wild_west/room_wild_west/` (with distributed `i18n/<lang>.yaml`, `story.ink`, and recompiled `shared/story/main_story.json` via `inklecate.exe`); moved `generate_sample_audio.py` to `demo_game/scripts/`; updated `pyproject.toml`, `rules/compliance/game/asset_rules.py`, `GAME-*-SHOWCASE.md`, `demo_game/tests/`, and framework user docs. All 22 `demo_game` compliance tests pass.
- **WP6 Completed:** Added `UC-FW-013-scene-bundle-and-shared-core-project-layout.md` and `tests/functional/e2e/pacframework/test_project_layout_e2e.py`, updated `sandbox_fixture.py`, `synthetic_game_fixture.py`, `conftest.py`, and `test_workspace_lifecycle_e2e.py`, registered all 27 `F-FW-PROJECT-LAYOUT-*` constraints in `docs/product/usecases/fw/e2e_coverage.yaml`, and synced `FW-PROJECT-LAYOUT.md` to `IMPLEMENTED` / `tested: true`.
- **Independent Read-Only Audit (`HRN-TSK-001`):** Subagent `52940a36-4663-40d5-99e5-197c0e9f77d5` verified all 7 features, 27 constraints, zero legacy `data/scenes/` shims, zero `hasattr`/`getattr` fallbacks, and keyword-only signatures. Reported 2 defects + 2 hardening items, all resolved prior to final QA gate: (1) added `inherit_context_bundle: bool = True` to `ScopedAssetPicker` and passed `inherit_context_bundle=False` in `NewSceneDialog` so brand-new unsaved scenes never leak the previously open scene's `scene_bundle_dir`; (2) updated `MainWindow._open_lpc_sprite_creator` default dir to `assets/shared/sprites`; (3) moved `self._pending_zone = None` after `SceneIO.save_scene(...)` in `DocumentContext.save`; (4) preserved existing `file_path` in `MainWindowFileActions.action_save_as_scene` when saving an already-saved scene.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted WP1-WP6 unit, integration, and E2E suites + `demo_game` compliance suite.
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (45.50s)
  [PASS]  ASE Static Compliance Check (47.59s)
  [PASS]  Pytest Functional (Framework) (61.19s)
  [PASS]  Pytest E2E (Scene Designer) (18.66s)
  [PASS]  Pytest E2E (Framework) (15.57s)
  [PASS]  Pytest Tools (51.11s)
  [PASS]  Pytest Repository Scripts (16.12s)
  [PASS]  Pytest Agent Skills (50.77s)
  [PASS]  Ruff Format Check (Demo Game) (0.25s)
  [PASS]  Ruff Lint Check (Demo Game) (0.25s)
  [PASS]  Pyright Type Check (Demo Game) (6.94s)
  [PASS]  Pytest Functional (Demo Game) (16.18s)
  [PASS]  Pytest Compliance (Demo Game) (13.12s)
  All checks passed! (98.31s elapsed)
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 146 agent steps
- **Phases (Tools & Turns):** Prep: 15 tools (2 user turns) | Impl: 414 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 42 calls (before first code edit) | Prep Orient: 15 calls
- **Total Tool Invocations:** 429
- **Top Tools:** `edit_file`: 156 (36.4%), `read_file`: 113 (26.3%), `call_mcp_tool`: 69 (16.1%), `run_command`: 60 (14.0%), `update_focus`: 14 (3.3%)
- **Code Churn:** +4894 / -2769 lines (Net: +2125, Total: 7663 across 111 files)
- **Read-to-Write Ratio:** 0.90 | **AST-to-View Ratio:** 0.61 | **Targeted Inspection Ratio:** 0.62

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (42 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (14 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (19 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- On Windows PowerShell 5.1, avoid `Get-Content -Raw` when merging UTF-8 localization files (such as `ja.yaml`) because PowerShell 5.1 defaults to Windows-1252 and corrupts multibyte characters; use Python `Path.read_text(encoding="utf-8")` / `write_text(..., encoding="utf-8", newline="\n")` instead.
- When adding `scene_bundle_dir` inheritance defaults to asset pickers (`ScopedAssetPicker`), explicitly provide an opt-out (`inherit_context_bundle=False`) for dialogs creating brand-new unsaved scenes (`NewSceneDialog`) so they do not inherit the previously open scene's bundle directory.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-324-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

