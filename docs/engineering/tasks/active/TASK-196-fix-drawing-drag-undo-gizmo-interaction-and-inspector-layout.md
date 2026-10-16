---
id: TASK-196
title: fix-drawing-drag-undo-gizmo-interaction-and-inspector-layout
type: task
status: IN_PROGRESS
task_type: BUG_FIX
description: "Task TASK-196: Fix drawing drag undo/redo support, trajectory handle interactions, ellipse altitude mapping, and inspector vertical layout."
tags: [task, bug_fix, designer, canvas, gizmo, undo, inspector]
---

# TASK-196: Fix Drawing Drag Undo, Trajectory Handle Interactions, and Inspector Layout

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [REQ-DSN3-SCENE-DESIGNER-PHASE3](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-001`, `REQ-DSN3-002`)
  - PRD: [PRD: Standalone Visual Scene Editor](../../../product/prd/scene-editor.md) (`PRD-EDT-005A`, `PRD-EDT-005B`, `PRD-EDT-008`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (Applies implicitly)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `dedb09af-c429-4043-b76d-39df2f914153`
  - **Implementation Conversation ID:** `f8acadd2-76cd-4bf5-9d00-e5f9724abf25`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** [TASK-196-thoughts.md](../../../scratch/TASK-196-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-196-logs.zip](./TASK-196-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Resolve critical canvas interaction defects and visual layout issues in `pacdesigner` following Phase 3.1 & 3.2 implementation:
1. Enable discrete Undo/Redo commands for direct mouse dragging of drawings (`MoveDrawingCommand`).
2. Fix event consumption and handle hit-testing so clicking and dragging ellipse and waypoint handles (`EllipseHandleItem`, `WaypointHandleItem`) reshapes trajectories instead of falling through to background items.
3. Fix ellipse altitude/height adjustments in `EllipseMovementSection` by mapping `render_y_offset` to `drawing.movement.render_y_offset` in `ModifyEllipseGeometryCommand`.
4. Fix property inspector stretching by aligning forms to the top and appending vertical spacers.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Drawing Drag Undo/Redo:** Dragging a `DrawableGraphicsItem` on the canvas commits a single `MoveDrawingCommand` onto the undo stack upon mouse button release. Executing Undo restores the original position; executing Redo reapplies the displacement.
- [ ] **Handle Picking & Mouse Event Isolation:** Clicking or dragging `WaypointHandleItem` in `PatrolGizmo` and `EllipseHandleItem` in `EllipseGizmo` consumes mouse events (`event.accept()`) without falling through or initiating a drag on underlying scenery items (`DrawableGraphicsItem`).
- [ ] **Interactive Waypoint Manipulation:** Clicking and dragging waypoint handles in `PatrolGizmo` updates waypoint coordinates and dispatches `ModifyPatrolWaypointsCommand` on release.
- [ ] **Ellipse Altitude Adjustment:** Changing the altitude / `render_y_offset` spinner or line edit in `EllipseMovementSection` updates `drawing.movement.render_y_offset` via `ModifyEllipseGeometryCommand` and synchronizes with the canvas gizmo.
- [ ] **Inspector Layout Compression:** In `DrawingInspector` and `PatrolMovementSection`, child controls and waypoint rows are packed toward the top using `addStretch()` or `Qt.AlignmentFlag.AlignTop`, preventing rows from stretching across the full panel height.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None. Reuses canonical `Point`, `BaseMovementConfig`, and `DrawingModel` types.
- **Interface & API Changes:**
  - Add `MoveDrawingCommand(QUndoCommand)` under `src/pacdesigner/commands/drawing_commands.py`.
  - Add `commit_drawing_move` method to `CanvasCommandDispatcher`.
  - Update `ModifyEllipseGeometryCommand` to update `drawing.movement.render_y_offset` when `drawing.movement` is present.
  - Set `setAcceptedMouseButtons(Qt.MouseButton.LeftButton)` and call `event.accept()` in `WaypointHandleItem` and `EllipseHandleItem` event handlers (`mousePressEvent`, `mouseMoveEvent`, `mouseReleaseEvent`).
  - Set `setFiltersChildEvents(False)` / `setHandlesChildEvents(False)` on gizmo parent items where appropriate so child handles receive direct mouse events.
- **Work Packages:**
  - **WP1: Drawing Drag Undo Support & Dispatcher Integration**
    - Source: `src/pacdesigner/commands/drawing_commands.py`, `src/pacdesigner/canvas/canvas_command_dispatcher.py`, `src/pacdesigner/canvas/items/drawable_item.py`
    - Tests: `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py`, `tests/functional/unit/pacdesigner/canvas/items/test_drawable_item.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Gizmo Handle Event Isolation & Ellipse Altitude Fix**
    - Source: `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py`, `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py`, `src/pacdesigner/commands/movement_commands.py`, `src/pacdesigner/inspector/movement/ellipse_section.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py`, `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_ellipse_gizmo.py`, `tests/functional/unit/pacdesigner/commands/test_movement_commands.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Inspector Layout Packing & Full Verification**
    - Source: `src/pacdesigner/inspector/drawing_inspector.py`, `src/pacdesigner/inspector/movement/patrol_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`, `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py` (Full quality gate)

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 0 (New) | +60 | Create new focused module |
  | `src/pacdesigner/canvas/canvas_command_dispatcher.py` | Source | 254 | +25 | Keep (under 300 LOC) |
  | `src/pacdesigner/canvas/items/drawable_item.py` | Source | 223 | +15 | Keep (delegate to dispatcher) |
  | `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py` | Source | 333 | +15 | Keep (under 360 LOC) |
  | `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` | Source | 256 | +15 | Keep (under 300 LOC) |
  | `src/pacdesigner/commands/movement_commands.py` | Source | 197 | +10 | Keep (under 220 LOC) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 204 | +10 | Keep (add stretch) |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 185 | +10 | Keep (add stretch) |
  | `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` | Test | 0 (New) | +80 | Create new test module |
  | `tests/functional/unit/pacdesigner/commands/test_movement_commands.py` | Test | 149 | +30 | Keep (under 200 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py` | Test | 90 | +30 | Keep (under 130 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_ellipse_gizmo.py` | Test | 93 | +30 | Keep (under 130 LOC) |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py` | Test | 125 | +25 | Keep (under 160 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Commands & Dispatcher**
  - [x] [src/pacdesigner/commands/drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
  - [x] [src/pacdesigner/canvas/canvas_command_dispatcher.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/canvas_command_dispatcher.py)
  - [x] [src/pacdesigner/canvas/scene_drawing_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_drawing_manager.py)
  - [x] [src/pacdesigner/commands/movement_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/movement_commands.py)
- [ ] **Component: Canvas Items & Gizmos**
  - [MODIFY] [src/pacdesigner/canvas/items/drawable_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/drawable_item.py)
  - [x] [src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py)
  - [x] [src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py)
- [x] **Component: Property Inspectors**
  - [x] [src/pacdesigner/inspector/drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)
  - [x] [src/pacdesigner/inspector/movement/patrol_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/patrol_section.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [tests/functional/unit/pacdesigner/commands/test_drawing_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_commands.py)
  - [x] [tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py)
  - [x] [tests/functional/unit/pacdesigner/commands/test_movement_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_movement_commands.py)
  - [x] [tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py)
  - [x] [tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_ellipse_gizmo.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_ellipse_gizmo.py)
  - [x] [tests/functional/unit/pacdesigner/inspector/movement/test_registry.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/movement/test_registry.py)

### 3. Execution Log / Notes
- **WP1 (Drawing Drag Undo Support & Dispatcher Integration):**
  - Created `MoveDrawingCommand` under `src/pacdesigner/commands/drawing_commands.py`.
  - Added `commit_drawing_move` helper to `CanvasCommandDispatcher`.
  - Integrated `MoveDrawingCommand` into `SceneDrawingManager._handle_drawing_committed` so drag-and-drop on canvas generates discrete, reversible actions on the `undo_stack`.
  - Added unit test suite in `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` and updated `tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py` with undo/redo coverage.
  - All targeted tests pass; `poetry run python run_qa.py --preflight` clean.
- **WP2 (Gizmo Handle Event Isolation & Ellipse Altitude Fix):**
  - Configured `setAcceptedMouseButtons(Qt.MouseButton.LeftButton)` on `WaypointHandleItem` and `EllipseHandleItem`.
  - Added `event.accept()` in `mousePressEvent` and `mouseReleaseEvent` to prevent event fall-through to background drawables.
  - Fixed `ModifyEllipseGeometryCommand._apply_geometry` to assign `drawing.movement.render_y_offset` instead of `drawing.render_y_offset`.
  - Updated tests in `test_movement_commands.py`, `test_patrol_gizmo.py`, and `test_ellipse_gizmo.py`.
  - All targeted tests pass; `poetry run python run_qa.py --preflight` clean.
- **WP3 (Inspector Layout Packing & Full Verification):**
  - Added `addStretch()` to `DrawingInspector` and `PatrolMovementSection` to compress forms and waypoint lists vertically toward the top.
  - Registered `addStretch` and `addLayout` in `pyproject.toml` keyword-only exemptions for `pyside6_qt`.
  - Updated `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py` to assert `drawing.movement.render_y_offset`.
  - All targeted tests pass; `poetry run python run_qa.py --preflight` clean.




---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight`
- [ ] **Full Project Quality Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (`pacdesigner` -> `pacframework`).
- [ ] Test coverage meets threshold requirements (90%+).
- [ ] All modified source files remain <= 400 LOC (`CDE-PYT-018`).
- [ ] All test files remain <= 400 LOC (`CDE-TST-011`).

### 3. Test & Verification Output
```bash
# Output from verification gate
```

---

## IV. Retrospective & Efficiency Analysis
*(Populated during task closing via finalize-task)*

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-196-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit and merge.
