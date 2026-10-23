---
id: TASK-204
title: "Canvas 3-Pane Architecture: Core Protocols, Pane Manager, and Base Panes"
type: task
status: in_progress
task_type: REFACTORING
description: "Task TASK-204: Establish the new pacdesigner canvaspane package with core protocols (CanvasPane, CanvasElement, MovementGizmo), CanvasSceneModel, CanvasPaneManager pipeline, and base pane implementations."
tags: [task, refactoring, designer, canvas, panes, adr-012, pacdesigner]
---

# TASK-204: Canvas 3-Pane Architecture: Core Protocols, Pane Manager, and Base Panes

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:**
  - Backlog: [docs/engineering/backlogs/canvas_3_pane_migration_backlog.md](../../../engineering/backlogs/canvas_3_pane_migration_backlog.md)
  - Specification: [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - ADR Reference: [docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Subsystem Specification: [docs/product/architecture/subsystems/scene_designer_canvas.md](../../../product/architecture/subsystems/scene_designer_canvas.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `b40996ec-603e-4546-9886-0722cbaf3bb5`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-204-preparation-logs.zip](../archive/TASK-204-preparation-logs.zip)
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly implement new structures in `src/pacdesigner/canvaspane/` without creating adapter hacks back to legacy classes.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish the foundational contracts, state model, rendering pipeline, and base pane implementations for the Scene Designer's new autonomous 3-pane canvas architecture under `src/pacdesigner/canvaspane/`. This creates the non-interfering parallel package where Phase 1 of [BKL-CANVAS-3-PANE](../../../engineering/backlogs/canvas_3_pane_migration_backlog.md) is built without destabilizing existing canvas tooling.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Core Protocols Defined:**
  - `CanvasPane`: Protocol defining `name`, `z_index`, `is_active`, `set_active(*, active: bool)`, `render(*, painter: QPainterProtocol, model: CanvasSceneModelProtocol)`, and mouse event routing (`handle_mouse_press`, `handle_mouse_move`, `handle_mouse_release`).
  - `CanvasElement`: Protocol defining item drawing in each pane (`draw_game_pane`, `draw_guide_pane`, `draw_edit_pane`) and item-level mouse manipulation.
  - `MovementGizmo`: Strategy protocol defining trajectory guide rendering and interactive handle hit-testing.
- [ ] **CanvasSceneModel Container:**
  - Manages registered `CanvasElement` instances, layer ordering, and the active `selected_entity_id`.
  - Emits notification signals / callbacks when elements are added, removed, updated, or when the active selection changes.
- [ ] **CanvasPaneManager Dispatch Pipeline:**
  - Maintains the sequential back-to-front rendering pipeline: `GamePane` (Z=1) $\to$ `GuidePane` (Z=2) $\to$ `EditorPane` (Z=3).
  - Routes mouse input events top-down (`EditorPane` $\to$ `GuidePane` $\to$ `GamePane`), halting traversal immediately when a pane consumes the event (returns `True`).
- [ ] **Base Pane Behaviors:**
  - `GamePane`: Passive game-world rendering; mouse handlers unconditionally return `False`.
  - `GuidePane`: Neutral reference line rendering; toggled via `set_active()`; mouse handlers unconditionally return `False`.
  - `EditorPane`: Interactive manipulation pane; renders gizmos strictly when `selected_entity_id` is set; consumes valid editing events and returns `False` for unhandled clicks.
- [ ] **Unit Test Coverage & Bi-Directional Mirroring (CDE-TST-001):**
  - Every new module in `src/pacdesigner/canvaspane/` has a strictly mirrored unit test under `tests/functional/unit/pacdesigner/canvaspane/`.
  - Headless test suites verify pane ordering, event absorption short-circuiting, and selection-exclusive rendering.
- [ ] **Legacy Canvas Test Isolation & Spec-Drift Tolerance:**
  - Legacy canvas tests under `tests/functional/unit/pacdesigner/canvas/` do not fail or block new development; if necessary, legacy tests are explicitly skipped (`@pytest.mark.skip`) during the multi-phase migration.
  - Spec-drift audit warnings on legacy canvas test markers are tolerated until Phase 5 switchover.

### 3. Architecture & Design Specification (The "Design-Freeze")

- **Target Package:** `src/pacdesigner/canvaspane/`
- **Data Model & Interfaces:**
  - `src/pacdesigner/canvaspane/events.py`: Lightweight `CanvasMouseEvent` value object (`scene_pos: Point`, `button: Qt.MouseButton`, `modifiers`) decoupled from QGraphicsScene context for headless testing.
  - `src/pacdesigner/canvaspane/protocols.py`: Protocols for `CanvasPane`, `CanvasElement`, `MovementGizmo`, and `PainterLike` (with QPainter / QImage headless testing parity).
  - `src/pacdesigner/canvaspane/scene_model.py`: `CanvasSceneModel` holding entities, entities by ID, active selection ID, and scene dimensions, observing `DocumentContext` via standard Qt signals / callbacks.
  - `src/pacdesigner/canvaspane/pane_manager.py`: `CanvasPaneManager` managing pane collection, render sequencing, and event routing.
  - `src/pacdesigner/canvaspane/panes/game_pane.py`: `GamePane` implementing `CanvasPane` (Z=1, 0% interactive).
  - `src/pacdesigner/canvaspane/panes/guide_pane.py`: `GuidePane` implementing `CanvasPane` (Z=2, toggleable, 0% interactive).
  - `src/pacdesigner/canvaspane/panes/editor_pane.py`: `EditorPane` implementing `CanvasPane` (Z=3, 100% interactive for selected element).
- **Target Files & Work Packages:**
  - **WP1: Protocols, Events & Scene Model Foundation**
    - Source: `src/pacdesigner/canvaspane/events.py`, `src/pacdesigner/canvaspane/protocols.py`, `src/pacdesigner/canvaspane/scene_model.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_events.py`, `tests/functional/unit/pacdesigner/canvaspane/test_protocols.py`, `tests/functional/unit/pacdesigner/canvaspane/test_scene_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: CanvasPaneManager Pipeline**
    - Source: `src/pacdesigner/canvaspane/pane_manager.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Base Panes Implementations (GamePane, GuidePane, EditorPane)**
    - Source: `src/pacdesigner/canvaspane/panes/game_pane.py`, `src/pacdesigner/canvaspane/panes/guide_pane.py`, `src/pacdesigner/canvaspane/panes/editor_pane.py`, `src/pacdesigner/canvaspane/panes/__init__.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Spec Marker Alignment, Legacy Isolation & Monolithic Quality Gate**
    - Align test markers in `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` with `DSN-CANVAS.md` hashes (or apply `@pytest.mark.skip(reason="Legacy canvas subsystem under replacement by BKL-CANVAS-3-PANE")` to avoid test collisions).
    - Establish spec-drift tolerance for legacy canvas tests during the 3-pane migration.
    - Verification: `poetry run python run_qa.py` (Full QA Gate).

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/events.py` | Source | 0 (New) | ~60 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/protocols.py` | Source | 0 (New) | ~110 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/scene_model.py` | Source | 0 (New) | ~130 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/pane_manager.py` | Source | 0 (New) | ~150 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/panes/game_pane.py` | Source | 0 (New) | ~90 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/panes/guide_pane.py` | Source | 0 (New) | ~90 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/panes/editor_pane.py` | Source | 0 (New) | ~120 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_events.py` | Test | 0 (New) | ~60 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_protocols.py` | Test | 0 (New) | ~80 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_scene_model.py` | Test | 0 (New) | ~110 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py` | Test | 0 (New) | ~130 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` | Test | 0 (New) | ~80 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` | Test | 0 (New) | ~80 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py` | Test | 0 (New) | ~110 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 195 | 0 (Marker update) | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Protocols & Scene Model**
  - [NEW] `src/pacdesigner/canvaspane/__init__.py`
  - [NEW] `src/pacdesigner/canvaspane/events.py`
  - [NEW] `src/pacdesigner/canvaspane/protocols.py`
  - [NEW] `src/pacdesigner/canvaspane/scene_model.py`
- [x] **Component: Pane Manager Pipeline**
  - [NEW] `src/pacdesigner/canvaspane/pane_manager.py`
- [x] **Component: Base Panes**
  - [NEW] `src/pacdesigner/canvaspane/panes/__init__.py`
  - [NEW] `src/pacdesigner/canvaspane/panes/game_pane.py`
  - [NEW] `src/pacdesigner/canvaspane/panes/guide_pane.py`
  - [NEW] `src/pacdesigner/canvaspane/panes/editor_pane.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/test_events.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/test_protocols.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/test_scene_model.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py`
  - [x] [NEW] `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py`
  - [x] [MODIFY] `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `CanvasMouseEvent`, `protocols.py` (`CanvasPane`, `CanvasElement`, `MovementGizmo`, `PainterLike`), and `CanvasSceneModel`. Created mirrored unit tests under `tests/functional/unit/pacdesigner/canvaspane/`. All targeted tests pass (3 passed) and static pre-flight check passed cleanly.
- **WP2 Completed:** Implemented `CanvasPaneManager` with deterministic Z-order sorting, bottom-up rendering, and top-down mouse event dispatch short-circuiting. Created mirrored unit tests in `test_pane_manager.py`. All tests pass (3 passed) and static pre-flight check passed cleanly.
- **WP3 Completed:** Implemented base panes (`GamePane`, `GuidePane`, `EditorPane`) under `src/pacdesigner/canvaspane/panes/`. Created mirrored unit tests under `tests/functional/unit/pacdesigner/canvaspane/panes/`. All targeted tests pass (9 passed total) and pre-flight static check passed cleanly.
- **WP4 Completed:** Updated specification marker hash for `F-DSN-CANVAS-001` in `test_scene_canvas_view.py` to match `DSN-CANVAS.md`. Targeted tests pass (7 passed).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/`
- [ ] **Static Code Analysis (Pre-flight):** `poetry run python run_qa.py --preflight`
- [ ] **Full Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (`pacdesigner` does not import engine internals inappropriately).
- [ ] Test coverage meets threshold requirements (90%+).
- [ ] Bi-directional unit test mirroring (`CDE-TST-001`) strictly enforced.
- [ ] Module size limits (`CDE-PYT-018` $\le 400$, `CDE-TST-011` $\le 400$) respected.

### 3. Test & Verification Output
```bash
# To be populated after QA execution
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** None
- **Tool Distribution:** None
- **Code Churn:** None

### 2. File Inspection Hotspots & Friction Loops
- None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-204-logs.zip` and place it in the same directory.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive.
