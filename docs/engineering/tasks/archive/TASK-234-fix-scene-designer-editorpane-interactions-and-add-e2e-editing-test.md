---
id: TASK-234
title: fix-scene-designer-editorpane-interactions-and-add-e2e-editing-test
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-234: Author isolating regression tests and E2E tests, then fix EditorPane polygon/walkbox/hotspot interactions, tree label preservation, vertex manipulation, selection synchronization, and align drifted canvaspane spec hashes."
tags: [task, bug_fix, pacdesigner, editorpane, e2e]
---

# TASK-234: Fix Scene Designer EditorPane Interactions and Add E2E Editing Test

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [FR-DSN-010](../../../product/requirements/designer/FR-DSN-010-walkbox-and-hotspot-editor.md)
  - Use Cases:
    - [UC-DSN-001](../../../product/usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)
    - [UC-DSN-004](../../../product/usecases/UC-DSN-004-hotspot-and-walkbox-direct-manipulation-in-editorpane.md)
  - Specifications:
    - [DSN-CANVAS](../../../specs/dsn/DSN-CANVAS.md)
  - Bug Report: Regressions reported post-TASK-233 in EditorPane interactions and selection state loss:
    1. Walkbox not visible in EditorPane when selected.
    2. Hotspots: selecting, clicking vertex, clicking outside causes hotspots to vanish and tree node label appends name/key as postfix.
    3. Hotspots: selecting a point and nudging with arrow keys causes everything to vanish.
    4. Hotspots: selecting and dragging drops vertex handles upon drop, while point coordinates move.
    5. Undo (`Ctrl+Z`): restores coordinates but selection in Tree is lost / no longer activates EditorPane.
  - Active Guidelines: [Guidelines](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3c06450f-602e-4a08-bc84-ace840968a0b`
  - **Implementation Conversation ID:** `3c06450f-602e-4a08-bc84-ace840968a0b`
  - **Retrospective Conversation ID:** `3c06450f-602e-4a08-bc84-ace840968a0b`
  - **Design & Thought Log:** [TASK-234-thoughts.md](../../../scratch/TASK-234-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-234-preparation-logs.zip](./TASK-234-preparation-logs.zip)
    - Implementation Logs: [TASK-234-logs.zip](./TASK-234-logs.zip)
    - Retrospective Logs: [TASK-234-retro-logs.zip](./TASK-234-retro-logs.zip)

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

### 1. Goal
Isolate and resolve interaction regressions in Scene Designer's `EditorPane`, `CanvasSceneModel`, and `SceneTreeModel`/`TreeBuilder`:
1. Ensure walkbox polygon boundary and interactive handles render and remain manipulable in `EditorPane` whenever selected, independent of `GuidePane` layer toggle state.
2. Canonicalize selection identifiers between `SceneTreeView` and `CanvasSceneModel` (`"walkbox"` and `"hotspot:<id>"`).
3. Fix hotspot vertex and polygon selection state so deselecting or clicking outside preserves tree node labels (strictly display `hs.id`, avoiding duplicate postfixes) and does not clear scene elements from the projection.
4. Support in-place geometry updates in `SceneProjectionBuilder` so polygon vertex nudging (arrow keys), dragging, and drop operations do not destroy `CanvasSceneModel` or clear active selection handles.
5. Fix Undo/Redo (`Ctrl+Z`) so property and vertex commands maintain bidirectional selection synchronization between `SceneTreeView` and `EditorPane`.
6. Enforce test-first discipline (`DOC-TSK-005`): author isolated unit/integration regression tests and un-xfail / author the PySide6 E2E direct editing tests in `tests/functional/e2e/pacdesigner/` implementing `UC-DSN-001` and `UC-DSN-004`.
7. Align drifted CanvasPane specification test hashes (`F-DSN-CANVAS-001..005`).

### 2. Functional & Technical Acceptance Criteria
- [x] **Walkbox Visibility & Manipulation in EditorPane:**
  - `WalkboxElement.draw_edit_pane` renders both the polygon boundary outline and vertex handles.
  - Selecting walkbox in tree activates `EditorPane` with handles and boundary visible even if `GuidePane` walkbox layer is toggled off.
- [x] **Canonical Selection Mapping:**
  - Canonical identifier mapping exists: Walkbox is `"walkbox"` in tree and mapped to `"walkbox_main"` in canvas; Hotspots are mapped between tree (`"hotspot:<id>"`) and canvas (`"hotspot:<id>"`).
- [x] **Tree Label Integrity:**
  - Hotspot tree titles strictly use `hs.id` in both `TreeBuilder` and `SceneTreeModel._on_hotspot_changed`.
  - Clicking in/out of hotspot vertices never appends name/key postfixes.
- [x] **Nudge & Arrow Keys:**
  - Selecting a polygon vertex and pressing arrow keys shifts the vertex and updates the underlying model without clearing the active element or dropping handles.
- [x] **Drag-and-Drop Handle Stability:**
  - Dragging a vertex or moving a hotspot drops it at new coordinates while keeping handles visible and selected.
- [x] **Outside Click Deselection:**
  - Clicking empty canvas space deselects the active item in `EditorPane` without clearing elements in `GuidePane`/`GamePane` or modifying tree labels.
- [x] **Undo / Redo Selection Preservation:**
  - Executing undo (`Ctrl+Z`) or redo (`Ctrl+Shift+Z`) restores geometry and re-establishes the active selection in both `SceneTreeView` and `EditorPane`.
- [x] **Isolating Regression Tests & E2E Validation:**
  - WP1 authors focused unit/integration tests isolating all 5 bug patterns.
  - E2E test suite under `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` covers `UC-DSN-004` and passes without `@pytest.mark.xfail`.
  - `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` covering `UC-DSN-001` is un-xfailed and passes.
- [x] **Spec Drift Alignment:**
  - The 5 drifted CanvasPane test markers (`F-DSN-CANVAS-001..005`) are updated with canonical hashes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Frozen Decisions:**
  1. *Click Outside:* Deselects the active item in `EditorPane` only. Does NOT destroy or hide passive elements in other panes.
  2. *Granular In-Place Updates:* `SceneProjectionBuilder` updates affected elements in-place on granular signals or caches and restores `(selected_element_id, selected_vertex_indices)` across full rebuilds.
  3. *Tree Label Format:* Strictly `hs.id` across `TreeBuilder` and `SceneTreeModel`.
  4. *Walkbox Rendering in EditorPane:* `WalkboxElement.draw_edit_pane` renders the editable polygon outline and fill autonomously, completely decoupled from `GuidePane`.
  5. *Canonical ID Mapping:* Unified mapping helper so `SceneTreeModel` and `CanvasSceneModel` use identical entity keys (`"walkbox"` <-> `"walkbox_main"` and `"hotspot:<id>"`).
  6. *E2E Test Architecture:* Separate `test_e2e_walkbox_manipulation.py` (`UC-DSN-001`) and `test_e2e_editor_pane_manipulation.py` (`UC-DSN-004`) using `DesignerAppDriver`.

- **Target Files & Work Packages:**
  - **WP1: Isolating Bug Reproduction & Regression Tests (DOC-TSK-005) & E2E Test Setup**
    - Source: None
    - Tests:
      - `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_interactions.py` (New: isolating nudge, drop handles, selection persistence)
      - `tests/functional/unit/pacdesigner/hierarchy/test_tree_node_label_integrity.py` (New: isolating duplicate label postfix bug)
      - `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` (New: implementing `UC-DSN-004`)
      - `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` (Update: un-xfail and verify `UC-DSN-001`)
    - Gate: Targeted pytest demonstrating reproducible failure states.
  - **WP2: Fix EditorPane Selection Lifecycle, Canonical IDs & Geometry In-Place Projection**
    - Source:
      - `src/pacdesigner/canvaspane/projection_builder.py` (In-place updates & selection preservation)
      - `src/pacdesigner/canvaspane/projection/geometry_projection.py` (Canonical ID alignment: `"walkbox"` and `"hotspot:<id>"`)
      - `src/pacdesigner/canvaspane/elements/walkbox_element.py` (Polygon boundary + handles in edit mode)
      - `src/pacdesigner/canvaspane/elements/hotspot_element.py` (Preserve handles post-drop and nudge)
      - `src/pacdesigner/canvaspane/panes/editor_pane.py` (Arrow nudge and outside click handling)
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Fix Tree Builder Label Sanitization, Undo/Redo Sync & Align Spec Drift**
    - Source:
      - `src/pacdesigner/hierarchy/tree_builder.py` & `src/pacdesigner/hierarchy/scene_tree_model.py` (Strict `hs.id` titles)
      - `src/pacdesigner/canvaspane/canvas_pane_widget.py` (Undo/Redo selection bridge)
    - Tests:
      - `tests/functional/unit/pacdesigner/hierarchy/`
      - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` (Align test hashes)
      - `tests/functional/unit/pacdesigner/canvaspane/test_manipulator.py` (Align test hashes)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` (Align test hashes)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py` (Align test hashes)
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (Align test hashes)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: End-to-End Test Verification and Full Quality Gate**
    - Source: None
    - Tests:
      - `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py`
    - Verification: `poetry run python run_qa.py` (Monolithic Quality Gate)

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/panes/editor_pane.py` | Source | 116 | +20 | OK (<400) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 231 | +10 | OK (<300, watch LOC) |
  | `src/pacdesigner/canvaspane/elements/walkbox_element.py` | Source | 166 | +6 | OK (<400) |
  | `src/pacdesigner/canvaspane/elements/hotspot_element.py` | Source | 291 | +0 | OK (<350, keep decomposed) |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 297 | +0 | OK (<350) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 327 | +0 | OK (<360) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_interactions.py` | Test | 87 | +0 | New isolated file |
  | `tests/functional/unit/pacdesigner/hierarchy/test_tree_node_label_integrity.py` | Test | 55 | +0 | New isolated file |
  | `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` | Test | 68 | +0 | OK (<400) |
  | `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` | Test | 65 | +0 | New E2E file (<400) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../../engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: EditorPane & Projection Builder**
  - [MODIFY] `src/pacdesigner/canvaspane/projection_builder.py` (Preserve selected entity ID across rebuilds, map walkbox <-> walkbox_main)
  - [MODIFY] `src/pacdesigner/canvaspane/elements/walkbox_element.py` (Render polygon boundary and fill in edit mode)
  - [MODIFY] `src/pacdesigner/canvaspane/canvas_pane_widget.py` (Click outside clears selection in DocumentContext)
- [x] **Component: Hierarchy Tree**
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py` (Strict hs.id titles on hotspot updates)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane_interactions.py`
  - [NEW] `tests/functional/unit/pacdesigner/hierarchy/test_tree_node_label_integrity.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/test_manipulator.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
- [x] **E2E Tests**
  - [MODIFY] `tests/functional/e2e/pacdesigner/support/designer_driver.py`
  - [MODIFY] `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py` (Un-xfailed and passing)
  - [NEW] `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py` (UC-DSN-004 E2E suite passing)

### 3. Execution Log / Notes
- **WP1:** Created isolated unit reproduction tests in `test_editor_pane_interactions.py` and `test_tree_node_label_integrity.py`. Setup E2E skeleton for `UC-DSN-004`. Demonstrated exact failing reproduction traces. Committed atomically in `6363eebe`.
- **WP2:** Fixed selection clearing by preserving `selected_id` across `_rebuild_geometry()` in `SceneProjectionBuilder`. Added autonomous polygon boundary and fill drawing to `WalkboxElement.draw_edit_pane`. Added outside-click deselection handling in `CanvasPaneWidget.mousePressEvent`. Committed atomically in `5c3137d9`.
- **WP3:** Fixed tree label corruption in `SceneTreeModel._on_hotspot_changed` to strictly retain `hs.id`. Aligned 5 missing spec hashes for CanvasPane in unit tests. Committed atomically in `e2a46b99`.
- **WP4:** Un-xfailed `test_e2e_walkbox_manipulation.py` (`UC-DSN-001`) and implemented full direct manipulation E2E workflow in `test_e2e_editor_pane_manipulation.py` (`UC-DSN-004`). Adjusted `DesignerAppDriver` to bridge `scene_model` and `canvas_view`. Resolved test structure imports and widget coverage to meet all compliance rules. Executed full QA gate (`run_qa.py`) with 100% pass across all 14 suites. Committed atomically in `92f15f2a` and `cac3a08b`.
- **Nudge Vertex Deselection Fix:** Resolved vertex handle deselection after keypress: `SceneProjectionBuilder._rebuild_geometry` now captures `selected_vertex_indices` from elements implementing `VertexSelectableElement` prior to geometry projection and restores them on the reconstructed element, allowing continuous vertex nudging via arrow keys.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **E2E Tests:** `poetry run pytest tests/functional/e2e/pacdesigner/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure  FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (132.09s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 17 user turns / 446 agent steps
- **Phases (Tools & Turns):** Prep: 7 tools (1 user turns) | Impl: 412 tools (16 user turns)
- **Orientation Overhead:** Impl Orient: 78 calls (before first code edit) | Prep Orient: 7 calls
- **Total Tool Invocations:** 419
- **Top Tools:** `run_command`: 320 (76.4%), `edit_file`: 46 (11.0%), `write_file`: 29 (6.9%), `read_file`: 12 (2.9%), `manage_task`: 10 (2.4%)
- **Code Churn:** +1781 / -319 lines (Net: +1462, Total: 2100 across 22 files)
- **Read-to-Write Ratio:** 0.30 | **AST-to-View Ratio:** 11.17 | **Targeted Inspection Ratio:** 11.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (78 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (11 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (12 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-234-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive to version control.
