---
id: TASK-236
title: fix-drawing-perspective-inspector-hotspot-wireframes-zoom-invariant-handles-and-selection-undo-sync
status: UNDER_REVIEW
created_date: '2026-11-07'
owner: agent
type: bugfix
priority: high
description: "Fix drawing-level perspective scaling in DrawingInspector, render hotspot boundary wireframes in EditorPane, implement zoom-invariant vertex handles, retain tree selection on empty canvas clicks, restore bidirectional vertex selection sync, and enable immediate Ctrl+Z undo from active input fields/spinners."
dependencies:
  - TASK-235
  - TASK-233
spec_references:
  - docs/product/specs/dsn/DSN-CANVAS.md
  - docs/product/specs/dsn/DSN-INSPECTOR.md
  - docs/product/specs/dsn/DSN-COMMAND-UNDO.md
  - docs/product/specs/dsn/DSN-HIERARCHY.md
use_cases:
  - docs/product/usecases/UC-DSN-005-movement-trajectory-direct-manipulation-in-editorpane.md
  - docs/product/usecases/UC-DSN-003-walkbox-direct-manipulation-in-editorpane.md
guideline_references:
  - docs/engineering/guidelines/architecture_rules.md
  - docs/engineering/guidelines/coding_standard_python.md
  - docs/engineering/guidelines/testing_standards.md
archived_conversation_links: []
preparation_conversation_id: "72dcd1e9-3eee-4f36-9c05-caa23fa2c595"
preparation_archive_link: ""
retrospective_conversation_id: ""
retrospective_archive_link: ""
---

# TASK-236: Fix Drawing Perspective Inspector, Hotspot Wireframes, Zoom-Invariant Handles, Selection & Undo Sync

## SECTION I: WHAT (Goal, Acceptance Criteria, Architecture & Design Freeze)

### 1. Goal & Rationale
Address six usability, visual feedback, and synchronization defects identified in `pacdesigner`:
1. **Drawing Perspective Scaling in Inspector:** Individual drawing entities (e.g. `rat` in `room_street.yaml`) define `perspective_scaling:`, but `DrawingInspector` lacks perspective scaling controls to view or edit this property.
2. **Contextual Hotspot Polygon Outlines in EditorPane:** While walkboxes and movement gizmos render connecting outlines/loops, `HotspotElement.draw_edit_pane` only draws isolated vertex handles and the walk-to pin. Boundary edges must be rendered in `EditorPane` whenever a hotspot is selected.
3. **Screen-Constant (Zoom-Invariant) Vertex Handles:** Vertex handles currently scale directly with canvas zoom. Zooming into tiny elements (e.g. `gem_ring`) causes handle circles to expand and overlap. Handle visual size and hit-test tolerance must remain constant in screen pixels regardless of zoom level.
4. **Retain Hierarchy Selection on Empty Canvas Clicks:** Clicking into empty canvas areas currently deselects the active hierarchy tree node and blanks the `EditorPane`. Active hierarchy selection must be retained on empty canvas clicks.
5. **Bidirectional Vertex Selection Sync:** Selecting a vertex on the canvas must highlight and scroll to the corresponding row in `CoordinateListWidget` (e.g. walkbox, hotspot polygon vertices).
6. **Immediate Ctrl+Z Undo from Active Input Spinners/Fields:** Pressing `Ctrl+Z` while a `QSpinBox`, `QDoubleSpinBox`, or `QLineEdit` holds keyboard focus fails to trigger the application `Undo` action because the child editor consumes or blocks unhandled shortcuts. Application undo/redo must work reliably while focused inside coordinate and property editors.

---

### 2. Observable Acceptance Criteria
- [ ] **AC1 (Drawing Perspective Inspector):** When an animated or static drawing with `perspective_scaling` is selected, `DrawingPerspectiveSection` renders inside `DrawingInspector` with `y_near`, `scale_near`, `y_far`, and `scale_far` spinboxes. Enabling, modifying, or disabling perspective scaling pushes undoable commands and updates the model.
- [ ] **AC2 (Contextual Hotspot Polygon Outline):** When a scenery hotspot or drawable hotspot is selected in `EditorPane`, its polygon edges and translucent fill are drawn clearly on `EditorPane` (amber for interactables, magenta/purple for exits), independent of `GuidePane` visibility.
- [ ] **AC3 (Zoom-Invariant Vertex Handles):** Vertex handles, anchor markers, and walk-to pins maintain a constant screen-pixel size (approx. 8–10 screen pixels diameter) across zoom levels (0.25x to 8.0x). Clicking handles accurately detects hits at any zoom level.
- [ ] **AC4 (Hierarchy Selection Retention):** Left-clicking empty space on the canvas does not clear `DocumentContext.selected_item_id`.
- [ ] **AC5 (Bidirectional Vertex Selection):** Clicking a vertex handle on `EditorPane` highlights the corresponding row in `CoordinateListWidget` and scrolls it into view.
- [ ] **AC6 (Undo from Focused Input):** Pressing `Ctrl+Z` while a coordinate spinner or property input has focus executes undo immediately and rolls back the change.
- [ ] **AC7 (Specification Documentation Synchronization):** Specifications `DSN-CANVAS.md`, `DSN-INSPECTOR.md`, and `DSN-COMMAND-UNDO.md` are updated with the refined behavioral rules and verified checklist IDs.
- [ ] **AC8 (Targeted & E2E Tests):** Comprehensive unit, integration, and E2E tests verify all 6 fixes. `poetry run python run_qa.py` passes cleanly.

---

### 3. Architecture & Design Specification (Frozen Interfaces & Modules)

#### 3.1 Architecture Overview & Module Separation
To prevent monolithic file bloat and adhere strictly to `CDE-PYT-018` ($\le 400$ LOC ceiling) and `CDE-PYT-021` (UI decomposition):
- **Perspective Scaling Section Decomposition:** Do not inflate `drawing_inspector.py` (already 295 LOC). Create `src/pacdesigner/inspector/drawing_perspective_section.py` (~110 LOC) following the modular section pattern of `drawing_visual_section.py`.
- **Zoom Invariance in Canvas Rendering:**
  - `VertexManipulator` receives the active viewport zoom factor from `EditorPane` / `CanvasPaneManager`.
  - Handle radius in scene space is computed as `r_scene = SCREEN_HANDLE_RADIUS / zoom`.
  - Hit testing tolerance scales inversely: `tolerance_scene = SCREEN_HIT_TOLERANCE / zoom`.
- **Canvas Selection Decoupling:**
  - In `CanvasPaneWidget.mousePressEvent`, remove the forced deselection on background click. Deselection is only performed when clicking outside or pressing `Escape`.
- **Bidirectional Vertex Synchronization:**
  - Introduce `vertex_selected = Signal(int)` on `DocumentContext` (or `CanvasSceneModel` / `VertexManipulator` callback). When `VertexManipulator.on_mouse_press` selects a vertex index, it emits or notifies the context, which `CoordinateListWidget` consumes to call `set_selected_vertex(index=idx)`.
- **Global Shortcut Context for Undo/Redo:**
  - In `src/pacdesigner/app/main_window.py`, configure `undo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)` and `redo_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)` (or an application-level key event filter for `Key_Z` + `ControlModifier` over `QAbstractSpinBox`) to ensure `Ctrl+Z` is routed directly to `QUndoStack` even when child line editors are active.

#### 3.2 Target Files & Module Size Pre-Flight Check
| Target File | Current LOC | Est. $\Delta$ LOC | Est. Final LOC | Status / Proactive Decomposition Plan |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/inspector/drawing_perspective_section.py` (New) | 0 | +120 | ~120 | PASS (Decomposed out of `drawing_inspector.py`) |
| `src/pacdesigner/inspector/drawing_inspector.py` | 295 | +25 | ~320 | PASS ($\le 400$ LOC ceiling respected) |
| `src/pacdesigner/canvaspane/elements/hotspot_element.py` | 259 | +25 | ~284 | PASS ($\le 400$ LOC ceiling respected) |
| `src/pacdesigner/canvaspane/manipulator.py` | 162 | +35 | ~197 | PASS ($\le 400$ LOC ceiling respected) |
| `src/pacdesigner/canvaspane/canvas_pane_widget.py` | 211 | -5 | ~206 | PASS ($\le 400$ LOC ceiling respected) |
| `src/pacdesigner/app/main_window.py` | 323 | +15 | ~338 | PASS ($\le 400$ LOC ceiling respected) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py` (New) | 0 | +110 | ~110 | PASS (Dedicated unit test, mirrors source path) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_wireframe.py` (New) | 0 | +90 | ~90 | PASS (Dedicated unit test, avoids bloating `test_hotspot_element.py`) |
| `tests/functional/unit/pacdesigner/canvaspane/test_manipulator_zoom_invariance.py` (New) | 0 | +95 | ~95 | PASS (Dedicated unit test, avoids bloating `test_manipulator.py`) |
| `tests/functional/unit/pacdesigner/inspector/test_vertex_selection_sync.py` (New) | 0 | +100 | ~100 | PASS (Dedicated unit test) |
| `tests/functional/e2e/pacdesigner/test_canvas_editing_ux_e2e.py` (New) | 0 | +140 | ~140 | PASS (Dedicated E2E test verifying workflow) |

---

### 4. Work Packages

#### WP1: Specification Updates (`DSN-CANVAS.md`, `DSN-INSPECTOR.md`, `DSN-COMMAND-UNDO.md`)
- Document zoom-invariant handle sizing and hit-test tolerance in `DSN-CANVAS.md`.
- Document contextual hotspot polygon boundary rendering on `EditorPane` in `DSN-CANVAS.md`.
- Document drawing perspective scaling inspector controls and bidirectional vertex sync in `DSN-INSPECTOR.md`.
- Document input editor window-level undo routing in `DSN-COMMAND-UNDO.md`.

#### WP2: Drawing Perspective Inspector Section
- Implement `DrawingPerspectiveSection` in `src/pacdesigner/inspector/drawing_perspective_section.py`.
- Mount it in `DrawingInspector`, binding to `DrawingModel.perspective_scaling`.
- Create unit test `test_drawing_perspective_section.py`.

#### WP3: Hotspot Wireframe & Zoom-Invariant Handles
- Update `HotspotElement.draw_edit_pane` to render polygon boundary edges and subtle fill.
- Add zoom factor propagation to `VertexManipulator.draw_handles` and `hit_test`.
- Create unit tests `test_hotspot_wireframe.py` and `test_manipulator_zoom_invariance.py`.

#### WP4: Selection Retention & Bidirectional Vertex Sync
- Remove forced background deselection in `CanvasPaneWidget.mousePressEvent`.
- Wire `VertexManipulator` selection to `DocumentContext` / `CoordinateListWidget`.
- Create unit test `test_vertex_selection_sync.py`.

#### WP5: Window-Wide Ctrl+Z Undo in Focused Inputs & E2E Suite
- Set `WindowShortcut` / event filter on undo/redo actions in `MainWindow`.
- Implement `tests/functional/e2e/pacdesigner/test_canvas_editing_ux_e2e.py`.
- Run full verification suite `run_qa.py`.

---

## SECTION II: HOW (Execution Log)
*(To be populated during task execution)*

---

## SECTION III: QA (Verification & Quality Gate)
*(To be populated during task verification)*
