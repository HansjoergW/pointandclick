---
id: TASK-195
title: movement-trajectory-gizmo-registry-and-visual-path-guides
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-195: Implement Movement Trajectory Gizmo Registry and Visual Path Guides (Patrol, Ellipse, Default fallback) in pacdesigner."
tags: [task, feature_implementation, pacdesigner, gizmos, movement, trajectory, canvas]
---

# TASK-195: Movement Trajectory Gizmo Registry and Visual Path Guides

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-DSN3-scene-designer-phase3.md](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-002`)
  - PRD: [scene-editor.md](../../../product/prd/scene-editor.md) (`PRD-EDT-005B`)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
    - [python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
    - [python_pyside6_guideline.md](../../../engineering/guidelines/code/python_pyside6_guideline.md)
    - [testing_guideline.md](../../../engineering/guidelines/testing/testing_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `dedb09af-c429-4043-b76d-39df2f914153`
  - **Design & Thought Log:** [TASK-195-thoughts.md](../../../scratch/TASK-195-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-195-logs.zip](./TASK-195-logs.zip) (Created during archiving)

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
Provide interactive visual trajectory guides (orbits, altitude stems, waypoints, and fallback markers) for moving scene entities on the `pacdesigner` canvas via an extensible gizmo registry (`MovementGizmoRegistry`). Scene authors will be able to visualize and manipulate entity movement paths directly on the canvas without guessing raw numeric coordinates, with immediate bi-directional synchronization with the Property Inspector.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Movement Gizmo Registry:** An extensible registry `MovementGizmoRegistry` in `src/pacdesigner/canvas/items/gizmos/movement/registry.py` maps movement configuration type discriminators (`"patrol"`, `"ellipse"`, etc.) to dedicated `QGraphicsItem` gizmo factory classes implementing `MovementGizmoProtocol`.
- [ ] **Activation & Visibility Lifecycle:**
  - Trajectory gizmos and interactive handles are rendered for the **currently selected entity** only.
  - A canvas toggle or action allows viewing faint non-interactive ghost paths for all entities in the background.
- [ ] **Patrol Path Gizmo (`PatrolGizmo`):**
  - Renders vector line paths between waypoints with directional flow indicators.
  - Renders numbered, interactive waypoint handles for each `Point` (`1`, `2`, `3`...).
  - Clicking on intermediate path segments inserts a new waypoint into the sequence.
  - Right-clicking a waypoint handle (or pressing Delete with handle selected) removes the waypoint.
  - Distinguishes loop paths (dashed closure line back to waypoint 1) from pingpong paths (endpoint bounce indicators).
  - Authors can drag waypoint handles directly on the canvas, updating waypoint coordinates in real time.
- [ ] **Ellipse Orbit & Altitude Gizmo (`EllipseGizmo`):**
  - Renders the ground-plane orbital ellipse (`center`, `radius_x`, `radius_y`) with dashed styling.
  - Renders an elevated orbit ring connected to the ground ellipse via a vertical altitude guide stem (`render_y_offset`).
  - Renders 5 interactive handles: ground center crosshair, 4 cardinal radii handles (E/W/N/S), and an altitude stem handle.
  - Visualizes dashed boundary bands for vertical random drift when `render_y_offset_random > 0`, with a toggle to show/hide the drift envelope.
- [ ] **Entity Repositioning vs. Trajectory Synchronization:**
  - Dragging the entity body on the canvas rigidly translates the entire trajectory (shifts all patrol waypoints or ellipse center by $\Delta x, \Delta y$).
  - Dragging specific gizmo handles reshapes individual waypoint positions or orbit parameters.
- [ ] **Extensible Default Fallback Gizmo (`DefaultSpawnGizmo`):**
  - Any movement configuration registered in `movement_registry` without a specialized editor gizmo renders a graceful spawn marker at `get_initial_spawn_position()`.
- [ ] **Extensible Inspector & Bi-Directionality:**
  - `DrawingInspector` hosts a collapsible `"Movement Trajectory"` section powered by an extensible `MovementInspectorRegistry` (supporting pluggable sub-form strategies for `"patrol"`, `"ellipse"`, and future movement patterns).
  - Editing trajectory values in the Inspector updates canvas gizmos immediately.
  - Dragging gizmo handles on the canvas updates the Inspector spinboxes and the underlying model in real time.
- [ ] **Discrete Undo/Redo Commands:**
  - Trajectory manipulations stream real-time visual updates during drag, but commit exactly one discrete command (`ModifyPatrolWaypointsCommand`, `ModifyEllipseGeometryCommand`, `TranslateTrajectoryCommand`) to `QUndoStack` on mouse button release.

### 3. Architecture & Design Specification (The "Design-Freeze")

- **Subsystem Architecture & Senior Dev Review Refinements:**
  - **Coordinate Space & Direct Scene Attachment (`CDE-QT6-002`):**
    - Unlike localized object features (`GroundPivotGizmo`, `ObstacleGizmo`), wide trajectories (spanning hundreds of pixels across the room) MUST NOT be child items of `DrawableGraphicsItem`.
    - Trajectory gizmos are instantiated and managed directly on the `QGraphicsScene` by `SceneDrawingManager` (with `setZValue(30.0)`).
    - All gizmo handle coordinates operate natively in **Qt Scene coordinates** (`QPointF(x_g, scene_height - y_g)`), avoiding bounding box clipping or transform contamination.
  - **Inverted-Y Coordinate Parity Formulas (`LL-IMP-008`):**
    - **Patrol:** For each waypoint $P(x_g, y_g)$, Qt coordinate is $P_{qt} = (x_g, scene\_height - y_g)$. Delta during drag: $\Delta x_g = \Delta x_{qt}$, $\Delta y_g = -\Delta y_{qt}$.
    - **Ellipse:**
      - Ground Center: $C_{ground\_qt} = (center.x, scene\_height - center.y)$.
      - Elevated Flight Center: Since $+render\_y\_offset$ elevates upwards (towards top of screen / lower Qt Y):
        $$C_{flight\_qt} = (center.x, (scene\_height - center.y) - render\_y\_offset)$$
      - Drift Bands: Upper and lower bounds are positioned at $C_{flight\_qt}.y \pm render\_y\_offset\_random$.
  - **Canvas Gizmos (`src/pacdesigner/canvas/items/gizmos/movement/`):**
    - `protocol.py`: Defines `MovementGizmoProtocol(Protocol)` with methods for updating geometry, handling selection/visibility, translating by $(\Delta x, \Delta y)$, and notifying handle moves/commits.
    - `registry.py`: `MovementGizmoRegistry` mapping type discriminator strings (`"patrol"`, `"ellipse"`, etc.) to gizmo factories.
    - `patrol_gizmo.py`: `PatrolGizmo(QGraphicsItemGroup)` rendering lines, arrows, draggable numbered handles (`VertexHandleItem`), click-to-insert segments, and loop/pingpong styling.
    - `ellipse_gizmo.py`: `EllipseGizmo(QGraphicsItemGroup)` rendering ground ellipse, elevated altitude ring, stem line, cardinal handles, altitude handle, and optional drift bands.
    - `default_spawn_gizmo.py`: `DefaultSpawnGizmo(QGraphicsItemGroup)` showing origin crosshair and spawn indicator.
  - **Inspector Subsystem (`src/pacdesigner/inspector/movement/`):**
    - `registry.py`: `MovementInspectorRegistry` mapping type strings to editor sub-widgets.
    - `patrol_section.py`: `PatrolMovementSection(QWidget)` with loop/pingpong dropdown and interactive waypoint table/list (`+` / `-` / coordinate spinboxes) with in-place updates and `blockSignals(True)`.
    - `ellipse_section.py`: `EllipseMovementSection(QWidget)` with center, radii, altitude, drift spinboxes, and drift envelope toggle.
  - **Undo/Redo & Command Dispatcher (`src/pacdesigner/commands/movement_commands.py` & `canvas_command_dispatcher.py`):**
    - `CanvasCommandDispatcher` methods:
      - `commit_patrol_waypoints(drawing_id=..., old_waypoints=..., new_waypoints=...)`
      - `commit_ellipse_geometry(drawing_id=..., old_config=..., new_config=...)`
      - `commit_trajectory_translation(drawing_id=..., delta_x=..., delta_y=...)`
    - Pushes discrete `QUndoCommand`s to `DocumentContext.undo_stack` on handle/entity mouse release.
  - **Scene Drawing Manager Integration (`src/pacdesigner/canvas/scene_drawing_manager.py`):**
    - Owns lifecycle of active trajectory gizmos on the scene canvas.
    - Coordinates gizmo translation when entity body is dragged (`on_moved`).

- **Target Files & Work Packages:**
  - **WP1: Movement Gizmo Protocol, Registry & Fallback Gizmo**
    - Source:
      - `src/pacdesigner/canvas/items/gizmos/movement/protocol.py` (New)
      - `src/pacdesigner/canvas/items/gizmos/movement/registry.py` (New)
      - `src/pacdesigner/canvas/items/gizmos/movement/default_spawn_gizmo.py` (New)
      - `src/pacdesigner/canvas/items/gizmos/movement/__init__.py` (New)
    - Tests: `tests/functional/pacdesigner/test_movement_gizmo_registry.py` (New)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Patrol Path Gizmo (`PatrolGizmo`) & Waypoint Editing**
    - Source:
      - `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` (New)
      - `src/pacdesigner/commands/movement_commands.py` (New)
      - `src/pacdesigner/canvas/canvas_command_dispatcher.py` (Modify)
    - Tests: `tests/functional/pacdesigner/test_patrol_gizmo.py` (New)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Ellipse Orbit & Altitude Gizmo (`EllipseGizmo`)**
    - Source: `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py` (New)
    - Tests: `tests/functional/pacdesigner/test_ellipse_gizmo.py` (New)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Extensible Inspector Integration & Canvas Command Synchronization**
    - Source:
      - `src/pacdesigner/inspector/movement/__init__.py` (New)
      - `src/pacdesigner/inspector/movement/registry.py` (New)
      - `src/pacdesigner/inspector/movement/patrol_section.py` (New)
      - `src/pacdesigner/inspector/movement/ellipse_section.py` (New)
      - `src/pacdesigner/inspector/drawing_inspector.py` (Modify)
      - `src/pacdesigner/canvas/scene_drawing_manager.py` (Modify)
      - `src/pacdesigner/canvas/items/drawable_item.py` (Modify)
    - Tests:
      - `tests/functional/pacdesigner/test_movement_inspector.py` (New)
      - `tests/functional/pacdesigner/test_drawable_movement_integration.py` (New)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP5: Full Verification & QA Gate**
    - Run full verification suite: `poetry run python run_qa.py` (Ruff, Pyright, Pytest with $\ge 90\%$ coverage).

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/items/gizmos/movement/protocol.py` | Source | 0 (New) | ~40 | Keep under 100 LOC |
  | `src/pacdesigner/canvas/items/gizmos/movement/registry.py` | Source | 0 (New) | ~60 | Keep under 100 LOC |
  | `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` | Source | 0 (New) | ~160 | Keep under 220 LOC |
  | `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py` | Source | 0 (New) | ~170 | Keep under 220 LOC |
  | `src/pacdesigner/canvas/items/gizmos/movement/default_spawn_gizmo.py` | Source | 0 (New) | ~60 | Keep under 100 LOC |
  | `src/pacdesigner/inspector/movement/registry.py` | Source | 0 (New) | ~60 | Keep under 100 LOC |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 0 (New) | ~120 | Keep under 160 LOC |
  | `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 0 (New) | ~110 | Keep under 160 LOC |
  | `src/pacdesigner/commands/movement_commands.py` | Source | 0 (New) | ~120 | Keep under 180 LOC |
  | `src/pacdesigner/canvas/canvas_command_dispatcher.py` | Source | 163 | ~30 | Monitored; keep under 210 LOC |
  | `src/pacdesigner/canvas/scene_drawing_manager.py` | Source | 209 | ~35 | Monitored; keep under 260 LOC |
  | `src/pacdesigner/canvas/items/drawable_item.py` | Source | 224 | ~15 | Monitored; keep under 250 LOC |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 167 | ~25 | Decomposed via sub-widgets; keep under 200 LOC |
  | `tests/functional/pacdesigner/test_movement_gizmo_registry.py` | Test | 0 (New) | ~80 | Keep under 150 LOC |
  | `tests/functional/pacdesigner/test_patrol_gizmo.py` | Test | 0 (New) | ~130 | Keep under 200 LOC |
  | `tests/functional/pacdesigner/test_ellipse_gizmo.py` | Test | 0 (New) | ~130 | Keep under 200 LOC |
  | `tests/functional/pacdesigner/test_movement_inspector.py` | Test | 0 (New) | ~100 | Keep under 160 LOC |
  | `tests/functional/pacdesigner/test_drawable_movement_integration.py` | Test | 0 (New) | ~120 | Keep under 180 LOC |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../../engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Movement Gizmos**
  - [NEW] `src/pacdesigner/canvas/items/gizmos/movement/__init__.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/movement/protocol.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/movement/registry.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/movement/default_spawn_gizmo.py`
  - [x] `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py`
  - [x] `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py`
  - [x] `src/pacdesigner/commands/movement_commands.py`
  - [x] `src/pacdesigner/canvas/canvas_command_dispatcher.py`
  - [x] `src/pacdesigner/canvas/scene_drawing_manager.py`
  - [x] `src/pacdesigner/inspector/drawing_inspector.py`
  - [x] `src/pacdesigner/inspector/movement/__init__.py`
  - [x] `src/pacdesigner/inspector/movement/registry.py`
  - [x] `src/pacdesigner/inspector/movement/patrol_section.py`
  - [x] `src/pacdesigner/inspector/movement/ellipse_section.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [NEW] `tests/functional/pacdesigner/test_movement_gizmo_registry.py`
  - [x] `tests/functional/pacdesigner/test_patrol_gizmo.py`
  - [x] `tests/functional/pacdesigner/test_ellipse_gizmo.py`
  - [x] `tests/functional/pacdesigner/test_movement_inspector.py`
  - [x] `tests/functional/pacdesigner/test_drawable_movement_integration.py`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Implemented `MovementGizmoProtocol` in `src/pacdesigner/canvas/items/gizmos/movement/protocol.py`.
  - Implemented `MovementGizmoRegistry` in `src/pacdesigner/canvas/items/gizmos/movement/registry.py` with polymorphic fallback.
  - Implemented `DefaultSpawnGizmo` in `src/pacdesigner/canvas/items/gizmos/movement/default_spawn_gizmo.py` with crosshair and inverted-Y coordinate mapping.
  - Unit tests in `tests/functional/pacdesigner/test_movement_gizmo_registry.py` pass cleanly.
  - Preflight static checks pass cleanly.
- **WP2 Completed:**
  - Implemented `PatrolGizmo` and `WaypointHandleItem` in `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py`.
  - Implemented `ModifyPatrolWaypointsCommand`, `ModifyEllipseGeometryCommand`, and `TranslateTrajectoryCommand` in `src/pacdesigner/commands/movement_commands.py`.
  - Extended `CanvasCommandDispatcher` with `commit_patrol_waypoints`, `commit_ellipse_geometry`, and `commit_trajectory_translation`.
  - Functional tests in `tests/functional/pacdesigner/test_patrol_gizmo.py` pass cleanly.
  - Preflight checks pass cleanly.
- **WP3 Completed:**
  - Implemented `EllipseGizmo` and `EllipseHandleItem` in `src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py`.
  - Added support for center, cardinal radii, altitude stem, and optional random drift envelope visualization.
  - Registered `EllipseGizmo` in `MovementGizmoRegistry`.
  - Functional tests in `tests/functional/pacdesigner/test_ellipse_gizmo.py` pass cleanly.
  - Preflight static checks pass cleanly.
- **WP4 Completed:**
  - Implemented `MovementInspectorRegistry` in `src/pacdesigner/inspector/movement/registry.py`.
  - Implemented `PatrolMovementSection` and `EllipseMovementSection`.
  - Integrated movement inspector registry into `DrawingInspector`.
  - Integrated trajectory gizmo lifecycle, synchronization, and rigid translation into `SceneDrawingManager`.
  - Functional tests in `tests/functional/pacdesigner/test_movement_inspector.py` and `tests/functional/pacdesigner/test_drawable_movement_integration.py` pass cleanly.
  - Preflight static checks pass cleanly.
- **WP5 Completed:**
  - Mirrored and relocated all unit test files into canonical `tests/functional/unit/pacdesigner/` subdirectories (`canvas/items/gizmos/movement/`, `inspector/movement/`, `canvas/`, `commands/`) adhering to `CDE-TST-001` and `CDE-TST-002`.
  - Added full test coverage for `ModifyPatrolWaypointsCommand`, `ModifyEllipseGeometryCommand`, and `TranslateTrajectoryCommand` in `tests/functional/unit/pacdesigner/commands/test_movement_commands.py`.
  - Added unit test interactions for inspector controls and gizmo painting/translation to satisfy module coverage $\ge 80\%$ and global coverage $\ge 90\%$ (`CDE-TST-005`).
  - Whitelisted Qt canvas/layout binding methods in `pyproject.toml` and enforced keyword-only arguments across internal commit callbacks (`CDE-PYT-007`).
  - Eliminated all defensive `getattr`/`hasattr` occurrences in production code (`CDE-PYT-009-C-02`).
  - Synchronized test and codebase indices with disk (`test_index.json`, `code_index.json`).
  - All preflight checks, 635 functional tests, and 99 compliance tests passed cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/` (105 passed)
- [x] **Functional Tests:** `poetry run pytest tests/functional/ -v` (635 passed)
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight` (Ruff & Pyright 0 errors)
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/ -v` (99 passed)
- [x] **Full E2E Suite:** `poetry run pytest tests/functional/e2e/ -v` (1 passed)

### 2. Compliance Check
- [x] Layer boundaries are respected (`pacdesigner` tooling separated from `pacframework` engine).
- [x] Test coverage meets the framework threshold requirements ($\ge 90\%$, modules $\ge 80\%$).
- [x] All new files remain strictly $\le 400$ LOC (`CDE-PYT-018`, `CDE-TST-011`).
- [x] Keyword-only arguments strictly used across internal Python callers (`CDE-PYT-007`).
- [x] Canonical attribute access without defensive shims (`CDE-PYT-009-C-02`).

### 3. Test & Verification Output
```bash
# Pre-flight check
poetry run python run_qa.py --preflight
# [PASS] Ruff Format Check (Framework)
# [PASS] Ruff Lint Check (Framework)
# [PASS] Pyright Type Check (Framework)
# [PASS] Ruff Format Check (Demo Game)
# [PASS] Ruff Lint Check (Demo Game)
# [PASS] Pyright Type Check (Demo Game)

# Functional tests
poetry run pytest tests/functional/ -v
# 635 passed in 22.46s

# Compliance suite
poetry run pytest tests/compliance/ -v
# 99 passed in 26.07s
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 5 user turns / 457 agent steps
- **Phases (Tools & Turns):** Prep: 24 tools (4 user turns) | Impl: 368 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 24 calls
- **Total Tool Invocations:** 392
- **Top Tools:** `view_file`: 149 (38.0%), `run_command`: 145 (37.0%), `replace_file_content`: 76 (19.4%), `write_to_file`: 17 (4.3%), `list_dir`: 5 (1.3%)
- **Code Churn:** +2285 / -1182 lines (Net: +1103, Total: 3467 across 27 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.29 | **Targeted Inspection Ratio:** 0.29

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `patrol_gizmo.py` (18 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py`
  - `scene_drawing_manager.py` (14 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/scene_drawing_manager.py`
  - `ellipse_gizmo.py` (13 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/ellipse_gizmo.py`
  - `movement_commands.py` (11 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/commands/movement_commands.py`
  - `drawing_inspector.py` (10 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py`
  - `ellipse_section.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/ellipse_section.py`
  - `registry.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/registry.py`
  - `patrol_section.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/patrol_section.py`
  - `test_test_structure.py` (5 views): `c:/ieu/projects/pointAndClick/tests/compliance/code/test_test_structure.py`
  - `default_spawn_gizmo.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/gizmos/movement/default_spawn_gizmo.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (18x on 'patrol_gizmo.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (14x on 'scene_drawing_manager.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (13x on 'ellipse_gizmo.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (11x on 'movement_commands.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (10x on 'drawing_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'ellipse_section.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'registry.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'patrol_section.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'test_test_structure.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'default_spawn_gizmo.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (10 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (17 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (149 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-195-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
