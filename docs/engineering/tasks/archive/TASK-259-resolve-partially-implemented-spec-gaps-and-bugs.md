---
id: TASK-259
title: Resolve Partially Implemented Spec Gaps and Bugs
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-259: Audit and resolve partially implemented spec features/constraints across DSN-* and FW-LPC-CLI specs, deciding per item whether to fix the code or update the specification."
tags: [task, bug_fix, specs, pacdesigner, polish]
---

# TASK-259: Resolve Partially Implemented Spec Gaps and Bugs

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs: `docs/product/specs/dsn/*.md`, `docs/product/specs/fw/FW-LPC-CLI.md`
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `882c51aa-1c96-42db-821b-6a55e8080eb7`
  - **Implementation Conversation ID:** `347a676d-3ffc-4b28-914d-4d23daebc2e0`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-259-thoughts.md](../../../scratch/TASK-259-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-259-preparation-logs.zip](./TASK-259-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-259-logs.zip](./TASK-259-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-259-retro-logs.zip](./TASK-259-retro-logs.zip) (Optional)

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
Resolve the ~43 partially implemented features/constraints identified in the spec audit (e.g., `entrance_<id>` vs `entrance:<id>` tree-to-inspector routing, `DrawableElement` `QPolygonF` obstacle mismatch, `PlayerCharacterElement.is_editable = False`, `DrawableElement.on_edit_mouse_release` missing `MoveDrawingCommand`, `DeleteVertexCommand` `< 3` vertices guard, `DrawingVisualSection` hardcoded LPC assets path, etc.). For each item, determine during elaboration whether the code should be fixed or the specification adjusted.

### 2. Functional & Technical Acceptance Criteria
- [ ] Each partially implemented constraint below is triaged (code fix vs. specification update).
- [ ] Reproduction/regression tests (WP1) are written for all confirmed code bugs before fixing.
- [ ] Code fixes and spec updates are completed and `poetry run python run_qa.py` passes.

#### Checklist of Partially Implemented Features / Constraints to Triage & Resolve

**`DSN-CANVAS.md`:**
- [x] `F-DSN-CANVAS-001-C-006`: `SceneProjectionBuilder` and `GamePane._draw_elements` still use `isinstance` checks instead of pure registries/protocols.
- [x] `F-DSN-CANVAS-005-C-002` & `F-DSN-CANVAS-009-C-010`: `drawing_strategies._calculate_obstacle_polygon` returns `list[tuple[float, float]]`, but `DrawableElement.draw_guide_pane` checks `isinstance(..., QPolygonF)` and silently falls back to 10%-height bounding rect.
- [x] `F-DSN-CANVAS-007-C-003`, `F-DSN-CANVAS-014-C-001`, `F-DSN-CANVAS-014-C-002`: `PlayerCharacterElement.is_editable` returns `False` (`player_element.py:87-89`), blocking `EditorPane` rendering/dragging of player spawn.
- [x] `F-DSN-CANVAS-008-C-006`: Player renders at `start_point`, but does not reposition to a selected entrance.
- [x] `F-DSN-CANVAS-011-C-003`: `DrawableElement.on_edit_mouse_release` does not push `MoveDrawingCommand` (only `nudge()` does).
- [x] `F-DSN-CANVAS-012-C-002`, `005`, `006`, `007`, `009`: `EllipseMovementGizmo.nudge()` only nudges `center` (ignores `rx`/`ry` handles).
- [x] `F-DSN-CANVAS-013-C-004`, `005`: Walk-to pin cannot be dragged standalone (only moves when dragged alongside selected vertices).
- [x] `F-DSN-CANVAS-015-C-001`: Zoom-invariant handles work for `PolygonManipulator`, but not for walk-to pin, drawable anchor, navigation pin, player crosshair, or movement gizmos.
- [x] `F-DSN-CANVAS-016-C-001`: `MainWindow` / `ProjectResolver` never passes `window.width` x `window.height` from `game_config.json` to `pane_manager.set_viewport_size(...)`.

**`DSN-HIERARCHY.md`:**
- [x] `F-DSN-HIERARCHY-001-C-002`: `TreeBuilder` emits `entrance_<id>` (underscore) while `InspectorPanel` expects `entrance:<id>` (colon), breaking tree-to-inspector routing for entrances.
- [x] `F-DSN-HIERARCHY-001-C-006`: Optional `Audio` child node is never populated under drawings.
- [x] `F-DSN-HIERARCHY-001-C-007`: No separate child node under `Player` for initial placement.
- [x] `F-DSN-HIERARCHY-003-C-006`: Auto-enable on selection doesn't handle `background`/`foreground` or pane-specific `_hidden_*_items`.
- [x] `F-DSN-HIERARCHY-003-C-007`: Label dimming checks `get_entity_visible` instead of `get_item_visible`.
- [x] `F-DSN-HIERARCHY-003-C-009`: Drawing sub-nodes (`<drawing>:movement`) don't toggle GuidePane visibility.
- [x] `F-DSN-HIERARCHY-005-C-001`: Add Drawing exists in context menu, but not in `MainWindow` toolbar.
- [x] `F-DSN-HIERARCHY-006-C-001`: `Layers` tree nodes only have `COL_GAME` toggle, not `COL_GUIDE`.

**`DSN-INSPECTOR.md`:**
- [x] `F-DSN-INSPECTOR-009-C-003`: `EntranceDetailInspector` renders entrance ID as read-only `QLabel` (cannot edit ID), and `entrance_<id>` tree routing is broken.
- [x] `F-DSN-INSPECTOR-011-C-002`: `CoordinateListWidget.set_selected_vertex` highlights the row but does not scroll it into view (`ensureWidgetVisible`).

**`DSN-LPC-SPRITE-CREATOR.md`:**
- [x] `F-DSN-LPC-SPRITE-CREATOR-001-C-003`: `DrawingVisualSection._on_create_sprite` hardcodes `localtools/lpc-spritesheets/` instead of reading `WorkspaceCoordinator.get_lpc_spritesheets_dir()`.
- [x] `F-DSN-LPC-SPRITE-CREATOR-003-C-003`: Extended mode switches preview/export rows, but `LpcAssetCatalog` does not filter out assets lacking extended rows.

**`DSN-COMMAND-UNDO.md`:**
- [x] `F-DSN-COMMAND-UNDO-003-C-002`: UI blocks `< 3` vertices, but `DeleteVertexCommand.redo()` does not reject `< 3` vertices.

**`DSN-PROJECT-IO.md`:**
- [x] `F-DSN-PROJECT-IO-003-C-002`: `DeleteVertexCommand` allows `< 3` vertices.
- [x] `F-DSN-PROJECT-IO-004-C-003`: `splitter_sizes` and `hierarchy_visible`/`inspector_visible` are hardcoded on save and never restored.
- [x] `F-DSN-PROJECT-IO-005-C-003`, `005`: `grid_visible`/`grid_spacing`/`snap_to_grid` are in the model but unused in `WorkspaceCoordinator` and `CanvasPaneWidget`.
- [x] `F-DSN-PROJECT-IO-006-C-003`: `save()` calls `setClean()` instead of `clear()`.
- [x] `F-DSN-PROJECT-IO-006-C-004`: `stage_asset_copy` is unused and staging isn't cleaned on scene switch.
- [x] `F-DSN-PROJECT-IO-006-C-008`: Scene switch doesn't stop an active preview subprocess.

**`DSN-SHELL.md`:**
- [x] `F-DSN-SHELL-002-C-001`, `002`, `003`: Missing `Delete (Del)`, `Zoom In (Ctrl++)`, `Zoom Out (Ctrl+-)`, `Reset Zoom (100%)`, and `Reset Window Layout`; several actions stay enabled when no project/scene is loaded.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (placeholder — to be elaborated).
- **Interface & API Changes:** None (placeholder — to be elaborated).
- **Design Decisions & Patterns:** Placeholder — to be elaborated.
- **Declarative Overrides & Behavior Suppression:** None
- **Target Files & Work Packages:**
  - **WP1: `DSN-CANVAS.md` Triage & Fixes**
    - *Confirmed Code Fixes (with reproduction/regression tests first):*
      1. `F-DSN-CANVAS-005-C-002` & `F-DSN-CANVAS-009-C-010`: Fix `drawing_strategies._calculate_obstacle_polygon` / `DrawableElement.draw_guide_pane` `QPolygonF` type mismatch (avoid 10%-height fallback).
      2. `F-DSN-CANVAS-007-C-003`, `F-DSN-CANVAS-014-C-001`, `F-DSN-CANVAS-014-C-002`: Enable `PlayerCharacterElement.is_editable` (`True`) for `EditorPane` rendering/dragging.
      3. `F-DSN-CANVAS-011-C-003`: Push `MoveDrawingCommand` in `DrawableElement.on_edit_mouse_release` when position changed.
      4. `F-DSN-CANVAS-012-C-002`, `005`, `006`, `007`, `009`: Support nudging active `rx`/`ry` handles in `EllipseMovementGizmo.nudge()`.
      5. `F-DSN-CANVAS-013-C-004`, `005`: Enable standalone hit-testing and dragging for the walk-to pin.
      6. `F-DSN-CANVAS-015-C-001`: Apply zoom-invariant handle scaling to walk-to pin, drawable anchor, navigation pin, player crosshair, and movement gizmos.
      7. `F-DSN-CANVAS-016-C-001`: Pass `window.width` × `window.height` from `game_config.json` to `pane_manager.set_viewport_size(...)` in `MainWindow` / `ProjectResolver`.
    - *Design / Spec Alignment (Decide: Code Fix vs. Spec Update):*
      8. `F-DSN-CANVAS-001-C-006`: `SceneProjectionBuilder` & `GamePane._draw_elements` `isinstance` checks vs. pure registries/protocols.
      9. `F-DSN-CANVAS-008-C-006`: Player preview repositioning to selected entrance vs. `start_point` only.
  - **WP2: `DSN-HIERARCHY.md` & `DSN-INSPECTOR.md` Triage & Fixes**
    - *Confirmed Code Fixes (with reproduction/regression tests + `@pytest.mark.spec(...)` markers):*
      1. `F-DSN-HIERARCHY-001-C-002` & `F-DSN-INSPECTOR-009-C-003`: Standardize `TreeBuilder` to emit `entrance:<id>` (colon) so tree-to-inspector routing works.
      2. `F-DSN-HIERARCHY-001-C-006`: Populate optional `Audio` child node under drawings when audio is defined.
      3. `F-DSN-HIERARCHY-003-C-006`: Update auto-enable on selection to handle `background`/`foreground` and pane-specific `_hidden_*_items`.
      4. `F-DSN-HIERARCHY-003-C-007`: Switch label dimming visibility check from `get_entity_visible` to `get_item_visible`.
      5. `F-DSN-HIERARCHY-003-C-009`: Wire `<drawing>:movement` sub-node visibility toggle to GuidePane visibility.
      6. `F-DSN-INSPECTOR-011-C-002`: Call `ensureWidgetVisible` in `CoordinateListWidget.set_selected_vertex` to scroll selected row into view.
    - *Spec Updates (`DSN-HIERARCHY.md` & `DSN-INSPECTOR.md`):*
      7. `F-DSN-HIERARCHY-001-C-007`: Remove separate `Player` initial placement child node from spec (already part of `Player` in inspector).
      8. `F-DSN-HIERARCHY-005-C-001`: Update spec to context-menu only for Add Drawing (no toolbar button).
      9. `F-DSN-HIERARCHY-006-C-001`: Update spec so `Layers` tree nodes only have `COL_GAME` toggle (no `COL_GUIDE`).
      10. `F-DSN-INSPECTOR-009-C-003`: Update spec so `EntranceDetailInspector` entrance ID is read-only (`QLabel`).
    - *Completion:* Set `@pytest.mark.spec(...)` markers, add missing tests, update `DSN-HIERARCHY.md` & `DSN-INSPECTOR.md` statuses to `IMPLEMENTED` / `true`, and check off WP2 items in the checklist.
  - **WP3: Remaining Specs (`DSN-LPC-SPRITE-CREATOR.md`, `DSN-COMMAND-UNDO.md`, `DSN-PROJECT-IO.md`, `DSN-SHELL.md`, `FW-LPC-CLI.md`)**
    - *Confirmed Code Fixes (with tests + `@pytest.mark.spec(...)` markers):*
      1. `F-DSN-LPC-SPRITE-CREATOR-001-C-003`: Read `WorkspaceCoordinator.get_lpc_spritesheets_dir()` in `DrawingVisualSection._on_create_sprite`.
      2. `F-DSN-LPC-SPRITE-CREATOR-003-C-003`: Filter out assets lacking extended rows in `LpcAssetCatalog` when extended mode is active.
      3. `F-DSN-COMMAND-UNDO-003-C-002` & `F-DSN-PROJECT-IO-003-C-002`: Reject `< 3` vertices in `DeleteVertexCommand.redo()`.
      4. `F-DSN-PROJECT-IO-004-C-003`: Implement save/restore of `splitter_sizes` and `hierarchy_visible`/`inspector_visible`.
      5. `F-DSN-PROJECT-IO-006-C-003`: Call `clear()` on undo stack in `save()` instead of `setClean()`.
      6. `F-DSN-PROJECT-IO-006-C-004`: Clean staging on scene switch.
      7. `F-DSN-PROJECT-IO-006-C-008`: Stop active preview subprocess on scene switch.
      8. `F-FW-LPC-CLI-002-C-002`: Reference setup command (`F-FW-LPC-CLI-001`) in missing-spritesheets error message.
    - *Spec Updates:*
      9. `F-DSN-PROJECT-IO-005-C-003`, `005`: Set grid/snap entries to `DRAFT` in `DSN-PROJECT-IO.md`.
      10. `F-DSN-SHELL-002-C-001`, `002`, `003`: Leave as `DRAFT`/`DEFINED` in `DSN-SHELL.md`.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/...` | Source | ... | ... | To be elaborated |
  | `tests/functional/...` | Test | ... | ... | To be elaborated |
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
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 27 user turns / 197 agent steps
- **Phases (Tools & Turns):** Prep: 20 tools (5 user turns) | Impl: 302 tools (22 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 20 calls
- **Total Tool Invocations:** 322
- **Top Tools:** `run_command`: 141 (43.8%), `edit_file`: 141 (43.8%), `read_file`: 40 (12.4%)
- **Code Churn:** +808 / -506 lines (Net: +302, Total: 1314 across 38 files)
- **Read-to-Write Ratio:** 1.10 | **AST-to-View Ratio:** 0.80 | **Targeted Inspection Ratio:** 0.82

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `workspace_coordinator.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'workspace_coordinator.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (18 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (20 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (40 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-259-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
