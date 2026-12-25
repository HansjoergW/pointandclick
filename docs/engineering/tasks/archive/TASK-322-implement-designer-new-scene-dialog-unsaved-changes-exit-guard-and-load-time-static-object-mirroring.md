---
id: TASK-322
title: Implement Designer New Scene Dialog, Unsaved-Changes Exit Guard, and Load-Time Static Object Mirroring
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-322: Implement Designer New Scene Dialog, Unsaved-Changes Exit Guard, and Load-Time Static Object Mirroring."
tags: [task, feature_implementation]
---

# TASK-322: Implement Designer New Scene Dialog, Unsaved-Changes Exit Guard, and Load-Time Static Object Mirroring

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - SpecSession: [SPEC-SESSION-021](../../specs/archive/SPEC-SESSION-021-designer-new-scene-and-exit-guard.md)
  - Specifications: [DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md), [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md), [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - Domain Rules: [domain_rules.md](../../../domain/domain_rules.md) (`DR-001`, `DR-007`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `P-CDE-QT6-001`..`014`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `892ee6bc-313c-4785-9b64-79560e19922a`
  - **Implementation Conversation ID:** `892ee6bc-313c-4785-9b64-79560e19922a`
  - **Retrospective Conversation ID:** `892ee6bc-313c-4785-9b64-79560e19922a`
  - **Design & Thought Log:** [TASK-322-thoughts.md](../../../scratch/TASK-322-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-322-preparation-logs.zip](./TASK-322-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-322-logs.zip](./TASK-322-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-322-retro-logs.zip](./TASK-322-retro-logs.zip) (Optional)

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
Implement all three `SPEC-SESSION-021` features end-to-end across `pacframework` and `pacdesigner`:
1. **New Scene Initialization (`F-DSN-PROJECT-IO-007`, `F-DSN-SHELL-005`):** Expose `File -> New Scene...` (`Ctrl+N`) and a Toolbar Zone 1 button opening a lightweight `NewSceneDialog` (validated project-unique `Scene ID` + optional background via `ScopedAssetPicker`) that initializes a schema-valid in-memory `SceneModel` (`file_path=None`, `is_dirty=True`) and pre-populates `<project_root>/assets/data/scenes/<scene_id>.yaml` on first save.
2. **Unsaved-Changes Exit & Destructive Transition Guard (`F-DSN-PROJECT-IO-008`):** Intercept `MainWindow.closeEvent` (`File -> Exit`, `Ctrl+Q`, window close button) and unify the `Save` / `Discard` / `Cancel` guard across Exit, `New Scene...`, `Open Scene...`, toolbar scene combobox switches, and `Open Project...`, aborting transitions when Save/Save-As is cancelled or fails.
3. **Load-Time Horizontal/Vertical Mirroring (`F-FW-SCENE-RENDERING-004-C-005`, `F-DSN-INSPECTOR-004-C-010`, `F-DSN-CANVAS-005-C-003`):** Add `flip_x: bool = False` and `flip_y: bool = False` to `StaticImageDrawingModel` and `MovingImageDrawingModel`, applying mirroring strictly at texture/pixmap load time (both standalone PNGs and `Object-Sheet Manifest` regions) with `DrawingInspector` checkboxes and 1:1 `GamePane` parity.

### 2. Functional & Technical Acceptance Criteria
- [x] **New Scene Dialog & Entry Points (`F-DSN-PROJECT-IO-007`, `F-DSN-SHELL-005`):**
  - `File -> New Scene...` (`Ctrl+N`, directly above `Open Scene...`) and Toolbar Zone 1 `New Scene` (`file-plus.svg` / `SP_FileIcon`) are enabled whenever a project root is loaded.
  - `NewSceneDialog` validates trimmed non-empty `Scene ID` matching `^[A-Za-z0-9_-]+$` unique across project scene IDs and scene filenames, and provides an optional `background_image` picker via `ScopedAssetPicker`; cancelling leaves the active scene unchanged.
  - Confirming initializes a schema-valid `SceneModel` in memory with default 4-vertex `walkbox_1` (`PixelPolygon` per `DR-007`, sized to selected background or virtual resolution fallback `1920x1080`), centered `player.start_point` (`PixelPoint` inside `walkbox_1` per `DR-001`), empty `hotspots`, and optional `background_image`.
  - Newly initialized scene starts dirty (`file_path=None`, `is_dirty=True`), clears the undo stack, stops any active preview subprocess, and displays `<scene_id>*` in window title and status bar.
  - First `Save Scene` (`Ctrl+S`) opens `Save Scene As...` pre-populated with `<project_root>/assets/data/scenes/<scene_id>.yaml` (creating `assets/data/scenes/` if absent), updates `file_path`, clears dirty state, refreshes the toolbar scene list, and selects the saved scene.
- [x] **Unsaved-Changes Exit & Transition Guard (`F-DSN-PROJECT-IO-008`):**
  - Closing the window (`closeEvent`, `File -> Exit`, `Ctrl+Q`, close button) when `is_dirty=True` prompts `Save` / `Discard` / `Cancel`.
  - The same guard runs before `New Scene...`, `Open Scene...`, toolbar scene combobox selection (reverting combobox selection on cancel/abort), and `Open Project...`.
  - Choosing `Save` triggers Save / Save As and aborts the transition (`event.ignore()` on exit) if the user cancels the save dialog or saving fails.
  - Choosing `Discard` stops any preview subprocess, persists workspace/scene UI settings, cleans `.pac/staging/`, and completes exit/transition; choosing `Cancel` aborts with the dirty scene intact.
  - When no scene is loaded or `is_dirty=False`, exit and transitions proceed immediately without prompting.
- [x] **Load-Time Mirroring for Static & Moving Drawables (`F-FW-SCENE-RENDERING-004-C-005`, `F-DSN-INSPECTOR-004-C-010`, `F-DSN-CANVAS-005-C-003`):**
  - `StaticImageDrawingModel` and `MovingImageDrawingModel` declare `flip_x: bool = False` and `flip_y: bool = False`, defaulting to `False` when omitted in YAML.
  - `load_static_image_texture(*, image, object_id=None, assets_path=None, flip_x=False, flip_y=False)` applies horizontal/vertical mirroring strictly at texture load time for both standalone images and `Object-Sheet Manifest` regions, caching by `(resolved_path, object_id, flip_x, flip_y)` (cleared by `clear_object_sheet_texture_cache`), without changing `drawbox`, `ground_offset`, obstacle geometry, or per-frame renderer math.
  - `DrawingVisualSection` / `DrawingInspector` exposes `Flip Horizontal` (`flip_x`) and `Flip Vertical` (`flip_y`) checkboxes for `static_img_object` and `moving_image` drawings (hidden for `animated_sprite`), dispatching atomic `QUndoCommand`s and immediately refreshing the canvas.
  - `StaticDrawing` applies `flip_x` and `flip_y` strictly during `QPixmap` loading for both standalone images and cropped `Object-Sheet Manifest` regions, rendering mirrored objects on `GamePane` in 1:1 parity with `pacframework`.
- [x] **E2E Coverage & Quality Gate:**
  - All new spec constraints are covered by unit tests (mirrored 1:1 under `tests/functional/unit/`), E2E tests, Use Case docs, and hash-verified `e2e_coverage.yaml` entries; target specs updated to `IMPLEMENTED` / `tested: true`.
  - Full `poetry run python run_qa.py` passes with >90% coverage and zero compliance violations.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-PROJECT-IO-007` | Feature | New Scene Initialization and First-Save Persistence (`C-001`..`C-004`) | [x] | [x] | [x] |
| `F-DSN-PROJECT-IO-008` | Feature | Unsaved Changes Guard on Application Exit and Destructive Transitions (`C-001`..`C-005`) | [x] | [x] | [x] |
| `F-DSN-SHELL-005` | Feature | New Scene Shell Entry Points and Dirty-State Exit Wiring (`C-001`..`C-003`) | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-004-C-005` | Constraint | `flip_x`/`flip_y` on `StaticImageDrawingModel` & `MovingImageDrawingModel` + load-time cached `load_static_image_texture` | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-010` | Constraint | `Flip Horizontal` / `Flip Vertical` checkboxes in `DrawingVisualSection` via atomic `QUndoCommand` | [x] | [x] | [x] |
| `F-DSN-CANVAS-005-C-003` | Constraint | Load-time pixmap mirroring in `StaticDrawing` for 1:1 `GamePane` parity | [x] | [x] | [x] |

- **Data Model Changes:**
  - `StaticImageDrawingModel` (`src/pacframework/rendering/drawables/static_image.py`) and `MovingImageDrawingModel` (`src/pacframework/rendering/drawables/moving_image.py`): add `flip_x: bool = Field(default=False, ...)` and `flip_y: bool = Field(default=False, ...)`.
  - Exported JSON schemas (`pac schema export`) automatically reflect the optional boolean fields.
- **Interface & API Changes:**
  - `load_static_image_texture(*, image: str, object_id: str | None = None, assets_path: Path | None = None, flip_x: bool = False, flip_y: bool = False) -> arcade.Texture` in `src/pacframework/rendering/object_sheet.py`.
    - Cache key in `_OBJECT_SHEET_TEXTURE_CACHE` becomes `(resolved_path, object_id, flip_x, flip_y)` covering both standalone images (`object_id=None`) and manifest-cropped regions.
    - Apply `texture.flip_left_right()` when `flip_x=True` and `texture.flip_top_bottom()` when `flip_y=True` strictly at load time.
  - `NewSceneDialog(QDialog)` in `src/pacdesigner/dialogs/new_scene_dialog.py`: keyword-only constructor accepting `*, existing_scene_ids: set[str], existing_file_stems: set[str], project_root: Path, parent: QWidget | None = None`, exposing `scene_id` and `background_image` (`str | None`) properties.
  - `DocumentContext.create_new_scene(*, scene: SceneModel) -> None` in `src/pacdesigner/state/document_context.py`: replaces active scene in memory with `file_path=None`, clears undo stack, marks document dirty (`is_dirty=True`), and emits scene-loaded & dirty signals.
  - `MainWindowFileActions.action_save_scene(*, window: MainWindow) -> bool` and `action_save_as_scene(*, window: MainWindow) -> bool`: return `True` only when the scene was actually saved to disk, `False` if the user cancelled the Save-As dialog or saving failed. Add `action_new_scene(*, window: MainWindow) -> None`.
  - `WorkspaceCoordinator.prepare_scene_switch() -> bool` (or unified `confirm_unsaved_changes(*, persist_settings: bool = True) -> bool`): checks `self._context.scene is None or not self._context.is_dirty`; when `Save` is chosen, calls `window.action_save_scene()` and returns `False` if saving was cancelled/failed.
- **Design Decisions & Patterns:**
  - **Minimal Additions to Advisory-Zone Modules:** `main_window.py` (627 LOC) and `document_context.py` (615 LOC) are in the 500–800 LOC advisory zone. Keep `main_window.py` changes strictly to menu/toolbar action wiring (~20 LOC) and `closeEvent` guard delegation (~5 LOC); place all New Scene creation, template construction, and Save-As default-path logic in `MainWindowFileActions` (77 LOC) + new `NewSceneDialog` (~140 LOC).
  - **Toolbar Combobox Revert on Cancelled Switch:** When the user selects another scene in the toolbar combobox and cancels the unsaved-changes prompt (or cancels Save-As), block combobox signals (`QSignalBlocker`) and restore the previous selection so UI state remains synchronized (`P-CDE-QT6-001`).
  - **Zero Per-Frame Transform Overhead & UI Helper Decomposition (`CDE-PYT-021`):** Both `pacframework` (`arcade.Texture.flip_left_right`/`flip_top_bottom` in `load_static_image_texture`) and `pacdesigner` (`_apply_pixmap_flip(*, pixmap: QPixmap, flip_x: bool, flip_y: bool) -> QPixmap` helper in `StaticDrawing`) transform pixels strictly at load time.
  - **PySide6 Signal Hygiene (`P-CDE-QT6-001`) & C++ Whitelist (`P-CDE-PYT-007`):** `DrawingVisualSection` decomposes flip UI into `_build_flip_controls()`, `_sync_flip_controls()`, and `_on_flip_toggled(...)`, blocking signals when syncing from model state and dispatching atomic `QUndoCommand`s on user toggle. If `QPixmap.transformed(...)` or `QImage.flipped(...)` is called positionally, add `"transformed"` / `"flipped"` to `[tool.compliance.keyword_only_calls]` `pyside6_qt` in `pyproject.toml` upfront in WP2.
- **Declarative Overrides & Behavior Suppression:** None required (no runtime engine behavior suppression or monkey-patching).
- **Target Files & Work Packages:**
  - [x] **WP1: Framework Load-Time Static & Moving Object Mirroring (`FW-SCENE-RENDERING`)**
    - Source: `src/pacframework/rendering/object_sheet.py`, `src/pacframework/rendering/drawables/static_image.py`, `src/pacframework/rendering/drawables/moving_image.py`
    - Tests: `tests/functional/unit/pacframework/rendering/test_object_sheet.py`, `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`, `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Designer Load-Time Mirroring in Canvas & Inspector (`DSN-CANVAS`, `DSN-INSPECTOR`)**
    - Source: `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `src/pacdesigner/inspector/drawing_visual_section.py`, `pyproject.toml` (whitelist `"transformed"` / `"flipped"` under `pyside6_qt` if needed)
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`, `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` (NEW), `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Designer New Scene Dialog, Shell Entry Points & Unified Unsaved-Changes Guard (`DSN-PROJECT-IO`, `DSN-SHELL`)**
    - Source: `src/pacdesigner/dialogs/new_scene_dialog.py` (NEW), `src/pacdesigner/dialogs/__init__.py`, `src/pacdesigner/state/document_context.py`, `src/pacdesigner/app/workspace_coordinator.py`, `src/pacdesigner/app/main_window_file_actions.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/dialogs/test_new_scene_dialog.py` (NEW), `tests/functional/unit/pacdesigner/state/test_document_context.py`, `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`, `tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py`, `tests/functional/unit/pacdesigner/app/test_main_window.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: E2E Tests, Use Cases, `e2e_coverage.yaml`, Spec Status Sync & User Docs (`DOC-SPC-006`)**
    - E2E Tests: `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` (extend for `F-DSN-PROJECT-IO-007`, `F-DSN-PROJECT-IO-008`, `F-DSN-SHELL-005`), `tests/functional/e2e/pacdesigner/test_e2e_static_object_flip.py` (NEW for `F-DSN-INSPECTOR-004-C-010`, `F-DSN-CANVAS-005-C-003`), `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` (extend for `F-FW-SCENE-RENDERING-004-C-005`).
    - Docs & Traceability: update `docs/product/usecases/dsn/UC-DSN-006-workspace-lifecycle-and-preview-staging.md`, `UC-DSN-008-shell-menus-toolbar-and-dock-layout.md`, `UC-DSN-003-property-inspector-editing-and-component-lifecycle.md`, `docs/product/usecases/fw/UC-FW-004-scene-rendering-parallax-and-sprites.md`, register hash-verified entries in `docs/product/usecases/dsn/e2e_coverage.yaml` & `docs/product/usecases/fw/e2e_coverage.yaml`, promote implemented spec items from `DEFINED`/`false` to `IMPLEMENTED`/`true`, and update `docs/user/designer/` & `docs/user/framework/`.
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context dsn --only-uncovered` + `poetry run python -m tools.ase_compliance e2e-coverage --context fw --only-uncovered` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (full monolithic QA gate) + independent read-only subagent audit against target specs, invariants, and guidelines -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/rendering/object_sheet.py` | Source | 209 | +25 | Keep (green zone) |
  | `src/pacframework/rendering/drawables/static_image.py` | Source | 132 | +10 | Keep (green zone) |
  | `src/pacframework/rendering/drawables/moving_image.py` | Source | 219 | +10 | Keep (green zone) |
  | `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 135 | +20 | Keep (green zone) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 374 | +45 | Keep (green zone) |
  | `src/pacdesigner/dialogs/new_scene_dialog.py` | Source | 0 (NEW) | +140 | New cohesive dialog module |
  | `src/pacdesigner/app/main_window_file_actions.py` | Source | 77 | +90 | Keep (green zone; absorbs dialog/template/save-as logic) |
  | `src/pacdesigner/app/workspace_coordinator.py` | Source | 325 | +25 | Keep (green zone) |
  | `src/pacdesigner/app/main_window.py` | Source | 627 | +25 | Advisory zone: keep additions strictly to menu/toolbar wiring & `closeEvent` guard (~652 LOC) |
  | `src/pacdesigner/state/document_context.py` | Source | 615 | +20 | Advisory zone: keep additions strictly to `create_new_scene` (~635 LOC) |
  | `tests/functional/unit/pacframework/rendering/test_object_sheet.py` | Test | 202 | +60 | Keep (green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py` | Test | 67 | +35 | Keep (green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py` | Test | 142 | +35 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py` | Test | 113 | +45 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 0 (NEW) | +90 | New mirrored unit test |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 213 | +30 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/dialogs/test_new_scene_dialog.py` | Test | 0 (NEW) | +120 | New mirrored unit test |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 313 | +45 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 229 | +70 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py` | Test | 31 | +90 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 431 | +60 | Keep (green zone, ~491 LOC; split if >500) |
  | `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` | Test | 57 | +140 | Keep (green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_static_object_flip.py` | Test | 0 (NEW) | +90 | New focused E2E test |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | Test | 281 | +35 | Keep (green zone) |
- **ADR Reference:** [ADR-009: Standalone PySide6 Scene Editor Architecture](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Framework Load-Time Mirroring (`pacframework.rendering`)**
  - [MODIFY] `src/pacframework/rendering/object_sheet.py` (`_apply_texture_flip`, `load_static_image_texture` with `flip_x`/`flip_y` and `(resolved_path, object_id, flip_x, flip_y)` cache key for both standalone and Object-Sheet textures)
  - [MODIFY] `src/pacframework/rendering/drawables/static_image.py` (`is_flipped_x` alias `flip_x`, `is_flipped_y` alias `flip_y`, passed to `load_static_image_texture`)
  - [MODIFY] `src/pacframework/rendering/drawables/moving_image.py` (`is_flipped_x` alias `flip_x`, `is_flipped_y` alias `flip_y`, passed to `load_static_image_texture`)

- [x] **WP2: Designer Canvas & Inspector Load-Time Mirroring (`pacdesigner`)**
  - [MODIFY] `src/pacdesigner/canvaspane/drawing/static_drawing.py` (`flip_x`/`flip_y`, `is_flipped_x`/`is_flipped_y`, `_apply_pixmap_flip` in `get_pixmap`)
  - [MODIFY] `src/pacdesigner/canvaspane/registries/drawing_strategies.py` (pass `config.is_flipped_x`/`config.is_flipped_y` into `StaticDrawing`)
  - [MODIFY] `src/pacdesigner/commands/drawing_commands.py` & `src/pacdesigner/commands/__init__.py` (`UpdateDrawingFlipCommand`)
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py` & `src/pacdesigner/inspector/drawing_inspector.py` (`_build_flip_controls`, `_sync_flip_controls`, `_on_flip_toggled`)
  - [MODIFY] `pyproject.toml` (whitelisted `"transformed"` under `pyside6_qt`)

- [x] **WP3: Designer New Scene Dialog, Shell Entry Points & Unsaved-Changes Exit Guard (`pacdesigner`)**
  - [NEW] `src/pacdesigner/dialogs/new_scene_dialog.py` & [MODIFY] `src/pacdesigner/dialogs/__init__.py` (`NewSceneDialog`)
  - [MODIFY] `src/pacdesigner/state/document_context.py` (`create_new_scene`)
  - [MODIFY] `src/pacdesigner/app/workspace_coordinator.py` (`prepare_scene_switch` with `persist_settings` and save-cancel abort)
  - [MODIFY] `src/pacdesigner/app/main_window_file_actions.py` (`action_new_scene`, `_build_new_scene_model`, `_resolve_initial_scene_dimensions`, pre-filled `action_save_as_scene`, boolean return values, guarded `action_open_project`)
  - [MODIFY] `src/pacdesigner/app/main_window.py` (`New Scene...` menu/toolbar action, `closeEvent` guard, `_connect_context_signals`, unsaved combobox/title/status feedback)
  - [MODIFY] `pyproject.toml` (whitelisted `"button"` under `pyside6_qt`)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/rendering/test_object_sheet.py`
  - [MODIFY] `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`
  - [MODIFY] `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`

- [x] **WP2 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`
  - [NEW] `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`

- [x] **WP3 Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/dialogs/test_new_scene_dialog.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/state/test_document_context.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/app/test_main_window_file_actions.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/app/test_main_window.py`
  - [MODIFY] `tests/functional/e2e/pacdesigner/conftest.py` (clean Discard teardown patch)

- [x] **WP4 E2E Tests, Coverage & Documentation**
  - [MODIFY] `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`
  - [NEW] `tests/functional/e2e/pacdesigner/test_e2e_static_object_flip.py`
  - [MODIFY] `tests/functional/e2e/pacframework/support/gameplay_driver.py` & `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`
  - [MODIFY] `docs/product/usecases/dsn/e2e_coverage.yaml` & `docs/product/usecases/fw/e2e_coverage.yaml`
  - [MODIFY] `docs/product/specs/dsn/DSN-PROJECT-IO.md`, `DSN-SHELL.md`, `DSN-INSPECTOR.md`, `DSN-CANVAS.md`, `docs/product/specs/fw/FW-SCENE-RENDERING.md` (promoted to `IMPLEMENTED` / `tested: true`)
  - [MODIFY] `docs/user/designer/workspace-and-shell.md`, `docs/user/designer/property-inspectors.md`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `is_flipped_x` (`alias="flip_x"`) and `is_flipped_y` (`alias="flip_y"`) on `StaticImageDrawingModel` and `MovingImageDrawingModel` (satisfying `CDE-PYT-016` while preserving `flip_x`/`flip_y` YAML serialization via `populate_by_name=True` and `by_alias=True`) and load-time Arcade 3.3.3 UV-order flipping (`flip_left_right()` / `flip_top_bottom()`) in `load_static_image_texture` with unified cache keys. 13/13 targeted unit tests and `run_qa.py --preflight` passed.
- **WP2 Completed:** Implemented load-time `QPixmap` mirroring in `StaticDrawing` (`_apply_pixmap_flip`), `UpdateDrawingFlipCommand`, and `Flip Horizontal`/`Flip Vertical` checkboxes in `DrawingVisualSection` / `DrawingInspector` (visible for static/moving, hidden for animated). 18/18 targeted unit tests and `run_qa.py --preflight` passed.
- **WP3 Completed:** Implemented `NewSceneDialog`, `DocumentContext.create_new_scene`, `MainWindowFileActions.action_new_scene`, pre-filled `Save Scene As...` path, boolean save return values, `WorkspaceCoordinator.prepare_scene_switch` save-cancel abort, and `MainWindow` menu/toolbar/`closeEvent` guard wiring. 50/50 targeted unit tests and `run_qa.py --preflight` passed.
- **WP4 Completed:** Added Designer & Framework E2E tests (`test_workspace_lifecycle_e2e.py`, `test_e2e_static_object_flip.py`, `test_e2e_fw_scene_rendering.py`), hash-verified `e2e_coverage.yaml` entries (0 uncovered `TASK-322` items across `dsn` & `fw`), promoted all 6 spec items to `IMPLEMENTED`/`true`, and updated Designer user guides (`workspace-and-shell.md`, `property-inspectors.md`). 6/6 targeted E2E tests and `run_qa.py --preflight` passed.
- **Independent Read-Only Subagent Audit (`2f4648ad-1c80-4f47-909a-bf1c87a49955`):** Reported 2 concrete defects: (1) `DrawingVisualSection._on_browse_asset` omitted `is_flippable`/`is_flipped_x`/`is_flipped_y` when calling `self.refresh(...)`, which would hide flip checkboxes after browsing for a new asset; (2) `MainWindowFileActions.action_open_project` did not stop running preview or clean old project `.pac/staging/` before switching project root. Both defects fixed and verified via targeted unit tests prior to running the final monolithic QA gate.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** All Framework, Designer, Tools, Scripts, Skills & Demo Game suites -> `poetry run python run_qa.py` (15/15 PASS)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format, Ruff Lint, Pyright, ASE Static Compliance — 100% PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (95.07s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.42s)
  [PASS]  Ruff Lint Check (Framework) (0.41s)
  [PASS]  Pyright Type Check (Framework) (45.64s)
  [PASS]  ASE Static Compliance Check (48.00s)
  [PASS]  Pytest Functional (Framework) (59.92s)
  [PASS]  Pytest E2E (Scene Designer) (18.02s)
  [PASS]  Pytest E2E (Framework) (14.20s)
  [PASS]  Pytest Tools (49.46s)
  [PASS]  Pytest Repository Scripts (12.71s)
  [PASS]  Pytest Agent Skills (50.10s)
  [PASS]  Ruff Format Check (Demo Game) (0.30s)
  [PASS]  Ruff Lint Check (Demo Game) (0.28s)
  [PASS]  Pyright Type Check (Demo Game) (6.96s)
  [PASS]  Pytest Functional (Demo Game) (15.94s)
  [PASS]  Pytest Compliance (Demo Game) (12.31s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 11 user turns / 188 agent steps
- **Phases (Tools & Turns):** Prep: 112 tools (8 user turns) | Impl: 270 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 17 calls (before first code edit) | Prep Orient: 112 calls
- **Total Tool Invocations:** 382
- **Top Tools:** `edit_file`: 90 (23.6%), `read_file`: 72 (18.8%), `call_mcp_tool`: 69 (18.1%), `run_command`: 66 (17.3%), `update_focus`: 48 (12.6%)
- **Code Churn:** +2805 / -1019 lines (Net: +1786, Total: 3824 across 46 files)
- **Read-to-Write Ratio:** 0.90 | **AST-to-View Ratio:** 0.96 | **Targeted Inspection Ratio:** 0.97

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (17 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (13 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (19 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Headless Qt `closeEvent` Modal Dialog Guard:** When adding a modal `QMessageBox` confirmation to `MainWindow.closeEvent`, audit all existing tests that call `window.close()` or `qtbot.addWidget(window)` on a dirty `DocumentContext` (e.g., `test_undo_shortcut_filter.py`, `test_e2e_project_io_persistence.py`, `conftest.py`) and ensure teardown clears dirty state or mocks `QMessageBox.question` to prevent silent headless hangs.
- **Arcade 3.3.3 `Texture.flip_left_right()` / `flip_top_bottom()`:** These methods apply a zero-copy GPU-side UV `_vertex_order` transform rather than mutating the underlying `texture.image` PIL buffer; unit/E2E assertions should inspect `_vertex_order`.
- **Pydantic YAML Aliases vs `CDE-PYT-016`:** Use predicate-prefixed Python attributes (`is_flipped_x`, `is_flipped_y`) with `alias="flip_x"` / `alias="flip_y"` on `populate_by_name=True` models to preserve clean YAML keys while satisfying `CDE-PYT-016`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-322-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

