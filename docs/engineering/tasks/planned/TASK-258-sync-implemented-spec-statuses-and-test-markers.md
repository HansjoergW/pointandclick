---
id: TASK-258
title: Sync Implemented Spec Statuses and Test Markers
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-258: Update spec features/constraints that are already implemented from DRAFT/DEFINED to IMPLEMENTED, ensure matching tests carry spec markers, and add missing tests where needed."
tags: [task, harness_optimization, specs, compliance, testing]
---

# TASK-258: Sync Implemented Spec Statuses and Test Markers

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs: `docs/product/specs/dsn/*.md`, `docs/product/specs/fw/FW-LPC-CLI.md`
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `882c51aa-1c96-42db-821b-6a55e8080eb7`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-258-thoughts.md](../../../scratch/TASK-258-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-258-preparation-logs.zip](./TASK-258-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-258-logs.zip](./TASK-258-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-258-retro-logs.zip](./TASK-258-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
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
Approximately 145 features/constraints across 9 specification documents (`DSN-CANVAS`, `DSN-HIERARCHY`, `DSN-INSPECTOR`, `DSN-LPC-SPRITE-CREATOR`, `DSN-COMMAND-UNDO`, `DSN-PREVIEW-RUNNER`, `DSN-PROJECT-IO`, `DSN-SHELL`, `FW-LPC-CLI`) are already implemented in the codebase, but their spec status is still `DRAFT` or `DEFINED` with `Tested: false`. This task updates those statuses to `IMPLEMENTED`, ensures all corresponding tests carry the required spec markers (`Tested: true` compliance), and adds missing unit tests for the few implemented constraints that currently lack dedicated test coverage.

### 2. Functional & Technical Acceptance Criteria
- [ ] All verified already-implemented spec constraints below are updated from `DRAFT`/`DEFINED` to `IMPLEMENTED` and `Tested: true` in their respective spec files.
- [ ] Every `IMPLEMENTED` constraint has a matching test with the corresponding `@pytest.mark.spec(...)` marker (verified by `tools/ase_compliance`).
- [ ] Missing unit tests for implemented constraints are added and marked:
  - [ ] `F-DSN-LPC-SPRITE-CREATOR-003-C-002` (species variants in `LpcAssetCatalog`)
  - [ ] `F-DSN-COMMAND-UNDO-004-C-001` & `002` (`Ctrl+Z` on non-empty stack / `Ctrl+Y` & `Ctrl+Shift+Z` redo in `test_undo_shortcut_filter.py`)
  - [ ] `F-DSN-PREVIEW-RUNNER-001-C-003` (`MainWindow.closeEvent` stopping preview)
  - [ ] `F-DSN-PROJECT-IO-001-C-001` (`--project` / CWD auto-detect in `test_pacdesigner_main_cli`)
  - [ ] `F-DSN-INSPECTOR-012-C-001` (`EnvironmentInspector` world bounds spinboxes)
- [ ] `poetry run python run_qa.py` passes (including spec test coverage compliance).

#### Checklist of Implemented Features / Constraints to Sync

**`DSN-CANVAS.md`:**
- [ ] `F-DSN-CANVAS-001-C-002` (3-pane separation: GamePane, GuidePane, EditorPane)
- [ ] `F-DSN-CANVAS-001-C-003` (`CanvasPaneManager` independent visibility toggles)
- [ ] `F-DSN-CANVAS-001-C-004` (Global master pane toggles override individual element visibility)
- [ ] `F-DSN-CANVAS-001-C-005` (Uniform polymorphic visibility setters on `CanvasElement`)
- [ ] `F-DSN-CANVAS-006-C-003` (Unrecognized movement fallback spawn point gizmo)
- [ ] `F-DSN-CANVAS-007-C-001` (Global guide lines toggle in toolbar and menu)
- [ ] `F-DSN-CANVAS-007-C-002` (GuidePane passive visualization, zero mouse hit-testing)
- [ ] `F-DSN-CANVAS-007-C-004` (Direct canvas selection disabled; tree-only selection)
- [ ] `F-DSN-CANVAS-007-C-005` (Guide toggle preserves EditPlane handles for selected entity)
- [ ] `F-DSN-CANVAS-008-C-001` (GamePane back-to-front depth-sorted rendering)
- [ ] `F-DSN-CANVAS-008-C-002` (Foreground layer independent toggle, disabled by default)
- [ ] `F-DSN-CANVAS-008-C-003` (Animated sprites render Frame 0 statically on GamePane)
- [ ] `F-DSN-CANVAS-008-C-004` (Moving objects render at initial spawn without gizmos)
- [ ] `F-DSN-CANVAS-008-C-005` (Player sprite rendered on GamePane with perspective scaling, base scale 1.5)
- [ ] `F-DSN-CANVAS-008-C-007` (Perspective scale calculation)
- [ ] `F-DSN-CANVAS-008-C-008` (Walkboxes, hotspots, nav points hidden on GamePane)
- [ ] `F-DSN-CANVAS-008-C-009` (GamePane passive mouse handling)
- [ ] `F-DSN-CANVAS-008-C-010` (Static drawing drawbox rect projection)
- [ ] `F-DSN-CANVAS-008-C-011` (No drop shadows on GamePane)
- [ ] `F-DSN-CANVAS-008-C-012` (`render_y_offset` applied without shifting `ground_y`)
- [ ] `F-DSN-CANVAS-008-C-013` (`visible_if` ignored on GamePane; drawings visible by default)
- [ ] `F-DSN-CANVAS-009-C-001` (GuidePane defaults active, toggles via toolbar/menu)
- [ ] `F-DSN-CANVAS-009-C-002` (GuidePane mouse handlers return `False`)
- [ ] `F-DSN-CANVAS-009-C-003` (No text drawing in GuidePane)
- [ ] `F-DSN-CANVAS-009-C-004` (Background/Foreground/Parallax hidden in GuidePane)
- [ ] `F-DSN-CANVAS-009-C-005` (Walkbox/Hotspot exit vs regular colors in GuidePane)
- [ ] `F-DSN-CANVAS-009-C-006` (Player/Drawable guide visualization)
- [ ] `F-DSN-CANVAS-009-C-007` (Animated drawable dashed rect + crosshair in GuidePane)
- [ ] `F-DSN-CANVAS-009-C-008` (`PatrolMovementGizmo.draw_guide`)
- [ ] `F-DSN-CANVAS-009-C-009` (`EllipseMovementGizmo.draw_guide`)
- [ ] `F-DSN-CANVAS-009-C-011` (`NavigationPointElement.draw_guide_pane`)
- [ ] `F-DSN-CANVAS-009-C-012` (`HotspotElement.draw_guide_pane`)
- [ ] `F-DSN-CANVAS-009-C-013` (`project_geometry_elements` -> `GuidePane.draw`)
- [ ] `F-DSN-CANVAS-009-C-014` (`EditorPane` independent of `GuidePane`)
- [ ] `F-DSN-CANVAS-010-C-001`..`013` (All 13 selection-exclusive geometry manipulation constraints)
- [ ] `F-DSN-CANVAS-011-C-001` (No scaling handles on `DrawableElement`)
- [ ] `F-DSN-CANVAS-011-C-002` (`DrawableElement.draw_edit_pane` anchor crosshair)
- [ ] `F-DSN-CANVAS-011-C-004` (`DrawableElement.nudge` pushes `MoveDrawingCommand`)
- [ ] `F-DSN-CANVAS-011-C-005` (`<id>:movement` maps to `edit_mode="movement"`)
- [ ] `F-DSN-CANVAS-011-C-006` (`PatrolMovementGizmo.on_mouse_press` single + Shift multi-select)
- [ ] `F-DSN-CANVAS-011-C-007` (`PatrolMovementGizmo` drag pushes `ModifyPatrolWaypointsCommand`)
- [ ] `F-DSN-CANVAS-011-C-008` (`PatrolMovementGizmo.nudge`)
- [ ] `F-DSN-CANVAS-011-C-009` (Patrol waypoint add/remove in Inspector)
- [ ] `F-DSN-CANVAS-011-C-010` (`_on_drawing_changed` rebuilds gizmo independent of `GuidePane`)
- [ ] `F-DSN-CANVAS-012-C-001` (`EllipseMovementGizmo.draw_edit_handles`)
- [ ] `F-DSN-CANVAS-012-C-004` (Vertical-only altitude drag constraint)
- [ ] `F-DSN-CANVAS-012-C-008` (Live sync via `SceneProjectionBuilder._on_drawing_changed`)
- [ ] `F-DSN-CANVAS-013-C-001`..`003`, `006`, `007` (Walk-to pin display, selection, Shift-toggle, nudging, rebuild)
- [ ] `F-DSN-CANVAS-014-C-003`..`005` (`EntranceDetailInspector`, `NavigationPointElement` pin & `SetEntranceCommand`)
- [ ] `F-DSN-CANVAS-015-C-002`, `003` (Contextual hotspot wireframe, selection retention)
- [ ] `F-DSN-CANVAS-016-C-002`..`005` (Parallax scrollbars, unclipped Guide/Edit panes, Pin GamePane, pan/zoom)

**`DSN-HIERARCHY.md`:**
- [ ] `F-DSN-HIERARCHY-001-C-001`, `003`..`005`, `008`..`012` (Tree pillars, single selection, bare IDs, Create Hotspot context menu)
- [ ] `F-DSN-HIERARCHY-002-C-002` (Model rebuild & undo/redo sync)
- [ ] `F-DSN-HIERARCHY-003-C-001`..`005`, `008`, `010` (Dual Game/Guide columns, checkability rules, column sizing)
- [ ] `F-DSN-HIERARCHY-005-C-002` (Delete drawing context menu)
- [ ] `F-DSN-HIERARCHY-006-C-002` (Add/delete parallax layers via context menu & Delete key)

**`DSN-INSPECTOR.md`:**
- [ ] `F-DSN-INSPECTOR-007-C-004`..`007` (`SpriteSheetPicker`, thumbnail, `AnimationPreviewWidget`, Create Sprite button)
- [ ] `F-DSN-INSPECTOR-011-C-001` (`DrawingPerspectiveSection`)
- [ ] `F-DSN-INSPECTOR-012-C-001`, `002` (World Bounds in `EnvironmentInspector`, `LayerInspector`)

**`DSN-LPC-SPRITE-CREATOR.md`:**
- [ ] `F-DSN-LPC-SPRITE-CREATOR-001-C-001`, `002` (Menu/inspector entry points, definition loading)
- [ ] `F-DSN-LPC-SPRITE-CREATOR-002-C-001`..`003` (4-column UI, Z-order layers, search & `<Not Selected>`)
- [ ] `F-DSN-LPC-SPRITE-CREATOR-003-C-001`, `002` (Body-type & species filtering)
- [ ] `F-DSN-LPC-SPRITE-CREATOR-004-C-001`, `002` (Live preview, `loop` default, zoom/bg/play controls)
- [ ] `F-DSN-LPC-SPRITE-CREATOR-005-C-001`..`003` (Export spritesheet + YAML manifest)

**`DSN-COMMAND-UNDO.md`:**
- [ ] `F-DSN-COMMAND-UNDO-001-C-002` (Clean undo stack sync with `DocumentContext` dirty flag)
- [ ] `F-DSN-COMMAND-UNDO-004-C-001`, `002` (Window-level `Ctrl+Z` / `Ctrl+Y` / `Ctrl+Shift+Z` forwarding)

**`DSN-PREVIEW-RUNNER.md`:**
- [ ] `F-DSN-PREVIEW-RUNNER-001-C-001`..`003` (Async QProcess, crash recovery, `closeEvent` stop)
- [ ] `F-DSN-PREVIEW-RUNNER-002-C-001` (Exit hotspot suppression in isolated mode)
- [ ] `F-DSN-PREVIEW-RUNNER-004-C-002` (Temp savegame state injection on launch)

**`DSN-PROJECT-IO.md`:**
- [ ] `F-DSN-PROJECT-IO-001-C-001` (CLI `--project` / CWD auto-detection)
- [ ] `F-DSN-PROJECT-IO-004-C-001`, `002`, `004` (`.pac/workspace.json`, recent scenes, auto-open last scene)
- [ ] `F-DSN-PROJECT-IO-005-C-001`, `002` (`.pac/scenes/<id>.json`, camera/guide restore)
- [ ] `F-DSN-PROJECT-IO-006-C-001`, `002`, `005`..`007` (In-memory edits, staging preview, disk watcher, dirty prompt, unsaved new scene)

**`DSN-SHELL.md`:**
- [ ] `F-DSN-SHELL-003-C-003`..`008` (Pane toggles, `Ctrl+1/2/3`, toolbar zones, vector icons, Undo/Redo sync)

**`FW-LPC-CLI.md`:**
- [ ] `F-FW-LPC-CLI-002-C-001` (`pac lpc-creator` with `--assets-dir`, `--definition`, `--output`)

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (placeholder — to be elaborated).
- **Interface & API Changes:** None (placeholder — to be elaborated).
- **Design Decisions & Patterns:** Placeholder — to be elaborated.
- **Declarative Overrides & Behavior Suppression:** None
- **Target Files & Work Packages:**
  - **WP1: Add Missing Unit Tests for Implemented Constraints**
    - `tests/functional/unit/pacdesigner/sprite_creator/test_asset_catalog.py`: Add species variant filtering test (`F-DSN-LPC-SPRITE-CREATOR-003-C-002`).
    - `tests/functional/unit/pacdesigner/app/test_undo_shortcut_filter.py`: Add non-empty stack `Ctrl+Z` undo & `Ctrl+Y`/`Ctrl+Shift+Z` redo tests (`F-DSN-COMMAND-UNDO-004-C-001`, `002`).
    - `tests/functional/unit/pacdesigner/app/test_main_window.py`: Add `MainWindow.closeEvent` preview stop test (`F-DSN-PREVIEW-RUNNER-001-C-003`).
    - `tests/functional/unit/pacdesigner/test_pacdesigner_main.py` (or `test_main.py`): Add `--project` / CWD auto-detection test (`F-DSN-PROJECT-IO-001-C-001`).
    - `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py`: Add world bounds spinbox test (`F-DSN-INSPECTOR-012-C-001`).
  - **WP2: Apply `@pytest.mark.spec(...)` Markers to Existing Tests**
    - **DSN-CANVAS:**
      - `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py` (`F-DSN-CANVAS-001-C-002`, `003`)
      - `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` (`F-DSN-CANVAS-001-C-002`, `008-C-001`, `009`)
      - `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` (`F-DSN-CANVAS-007-C-002`, `009-C-002`)
      - `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py` (`F-DSN-CANVAS-007-C-005`, `009-C-014`)
      - `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py` (`F-DSN-CANVAS-001-C-003`, `004`, `007-C-001`)
      - `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py` (`F-DSN-CANVAS-006-C-003`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_foreground_element.py` (`F-DSN-CANVAS-008-C-002`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_animated_drawing.py` (`F-DSN-CANVAS-008-C-003`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_static_drawing.py` (`F-DSN-CANVAS-008-C-010`)
      - `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` (`F-DSN-CANVAS-008-C-004`, `012`)
      - `tests/functional/unit/pacdesigner/canvaspane/test_drawable_projection.py` (`F-DSN-CANVAS-008-C-005`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (`F-DSN-CANVAS-009-C-007`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` & `test_hotspot_element.py` (`F-DSN-CANVAS-009-C-005`, `012`, `015-C-002`)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_navigation_element.py` (`F-DSN-CANVAS-009-C-011`, `014-C-004`, `005`)
      - `tests/functional/unit/pacdesigner/canvaspane/test_manipulator.py`, `test_e2e_walkbox_manipulation.py`, `test_e2e_editor_pane_manipulation.py` (`F-DSN-CANVAS-010-C-001..013`)
      - `tests/functional/unit/pacdesigner/canvaspane/test_editor_pane_movement.py`, `test_movement_gizmos.py`, `test_e2e_movement_editing.py` (`F-DSN-CANVAS-011-C-005..007`)
      - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` (`F-DSN-CANVAS-015-C-003`, `016-C-002`, `004`, `005`)
    - **DSN-HIERARCHY & DSN-INSPECTOR:**
      - `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` (`F-DSN-HIERARCHY-001-C-001`, `005`, `008`, `009`, `002-C-002`, `003-C-001..005`, `008`, `010`)
      - `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` (`F-DSN-HIERARCHY-001-C-004`, `010..012`, `005-C-002`)
      - `tests/functional/unit/pacdesigner/commands/test_layer_commands.py` (`F-DSN-HIERARCHY-006-C-002`)
      - `tests/functional/unit/pacdesigner/dialogs/test_spritesheet_picker.py`, `test_animation_preview_widget.py`, `test_spritesheet_manifest.py` (`F-DSN-INSPECTOR-007-C-004..006`)
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` (`F-DSN-INSPECTOR-007-C-007`)
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py` (`F-DSN-INSPECTOR-011-C-001`)
      - `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` (`F-DSN-INSPECTOR-012-C-002`)
    - **DSN-LPC-SPRITE-CREATOR & FW-LPC-CLI:**
      - `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` (`F-DSN-LPC-SPRITE-CREATOR-001-C-001`, `005-C-001`)
      - `tests/functional/unit/pacdesigner/sprite_creator/test_exporter.py` (`F-DSN-LPC-SPRITE-CREATOR-001-C-002`, `005-C-001`, `002`)
      - `tests/functional/unit/pacdesigner/sprite_creator/test_dialog.py` (`F-DSN-LPC-SPRITE-CREATOR-001-C-002`, `002-C-001`, `003`)
      - `tests/functional/unit/pacdesigner/sprite_creator/test_layer_model.py` (`F-DSN-LPC-SPRITE-CREATOR-002-C-001`)
      - `tests/functional/unit/pacdesigner/sprite_creator/test_asset_catalog.py` (`F-DSN-LPC-SPRITE-CREATOR-003-C-001`)
      - `tests/functional/unit/pacdesigner/sprite_creator/test_preview_widget.py` (`F-DSN-LPC-SPRITE-CREATOR-004-C-001`, `002`)
      - `tests/functional/unit/paccli/test_lpc_creator.py` (`F-FW-LPC-CLI-002-C-001`)
    - **DSN-COMMAND-UNDO, DSN-PREVIEW-RUNNER, DSN-PROJECT-IO, DSN-SHELL:**
      - `tests/functional/unit/pacdesigner/state/test_document_context.py` (`F-DSN-COMMAND-UNDO-001-C-002`, `F-DSN-PROJECT-IO-006-C-007`)
      - `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py` (`F-DSN-PREVIEW-RUNNER-001-C-001`, `002`)
      - `tests/functional/unit/pacframework/presentation/test_preview_bootstrap.py` (`F-DSN-PREVIEW-RUNNER-002-C-001`, `004-C-002`)
      - `tests/functional/unit/pacdesigner/state/test_workspace_manager.py`, `test_scene_settings_manager.py`, `test_disk_watcher.py` (`F-DSN-PROJECT-IO-004-C-001`, `002`, `005-C-001`, `006-C-005`)
      - `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` (`F-DSN-PROJECT-IO-004-C-004`, `005-C-002`, `006-C-005`, `006`)
      - `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` (`F-DSN-PROJECT-IO-004-C-001`, `005-C-001`, `006-C-002`)
      - `tests/functional/unit/pacdesigner/app/test_main_window.py`, `test_main_window_undo.py`, `test_icon_provider.py` (`F-DSN-SHELL-003-C-003..008`)
  - **WP3: Update Spec Statuses (`IMPLEMENTED`, `Tested: true`) & Run Full QA Gate**
    - Update `docs/product/specs/dsn/*.md` and `docs/product/specs/fw/FW-LPC-CLI.md`
    - Run `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/specs/...` | Spec | ... | ... | To be elaborated |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-258-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
