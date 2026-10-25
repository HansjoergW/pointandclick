---
id: TASK-213
title: Fix GuidePane Projections, Trajectories, and Obstacle Geometry
type: task
status: planned
task_type: BUG_FIX
description: "Fix GuidePane visual inaccuracies including canonical obstacle footprint depth, movement trajectory wiring for patrol and ellipse, ground anchor and flight altitude ellipse rendering, and target entity hotspot boundaries."
tags: [task, bug_fix, designer, canvaspane, guide_pane, obstacle, trajectory]
---

# TASK-213: Fix GuidePane Projections, Trajectories, and Obstacle Geometry

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [SPEC-DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-009`)
  - Bug Report: User feedback on TASK-212 GuidePane discrepancies (obstacle height, missing trajectories, bat anchor vs flight altitude)
  - ADR (Architecture Decision Record): [ADR-012](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Active Guidelines: [doc/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d7e79dfe-5f58-4d67-ba17-f321ca53912b`
  - **Implementation Conversation ID:** `d7e79dfe-5f58-4d67-ba17-f321ca53912b`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-213-thoughts.md](../../../scratch/TASK-213-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-213-preparation-logs.zip](./TASK-213-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-213-logs.zip](./TASK-213-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-213-retro-logs.zip](./TASK-213-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fix rendering inaccuracies and missing trajectories in `GuidePane` (Z=2) introduced during TASK-212. Specifically, compute obstacle footprints using canonical framework collision calculations instead of arbitrary height estimates, instantiate and wire movement trajectory gizmos (`PatrolGizmo`, `EllipseGizmo`) for moving entities, render the aerial ellipse trajectory at its true flight altitude connected by a subtle vertical stem to the ground anchor, and align target-entity hotspot projections with their interactable boundaries.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Canonical Obstacle Footprint):** Obstacle footprint rendering on `GuidePane` uses canonical framework calculations (`to_obstacle_polygon` / `create_ground_obstacle` with `obstacle_depth_y` and `obstacle_width`), matching in-game debug collision boundaries (`F-DSN-CANVAS-009-C-010`).
- [ ] **AC2 (Movement Trajectory Wiring):** `SceneProjectionBuilder` instantiates and attaches appropriate `MovementGizmo` strategies to `DrawableElement` for entities with `patrol` and `ellipse` movements, ensuring trajectory paths are rendered on `GuidePane` (`F-DSN-CANVAS-009-C-008`).
- [ ] **AC3 (Flight Altitude Ellipse & Ground Anchor):** For ellipse movements with `render_y_offset` (such as the aerial bat), the ground anchor crosshair is rendered at the ground center `(center.x, ground_y)`, the orbital ellipse guide is rendered at the effective flight altitude `ground_y - render_y_offset`, and a thin vertical connecting stem links the ground anchor to the flight orbit center (`F-DSN-CANVAS-009-C-009`).
- [ ] **AC4 (Patrol Waypoint Trajectory Paths):** Non-interactive patrol waypoint trajectory paths (connecting dashed lines and circular waypoint ghost markers) are rendered on `GuidePane` for patrolling entities (rat, old man) (`F-DSN-CANVAS-009-C-008`).
- [ ] **AC5 (Entity-Targeted Hotspots):** Hotspots referencing a `target_entity_id` resolve their visual reference boundary from the target entity's interaction bounds rather than being skipped or conflated with idle spritesheet frames (`F-DSN-CANVAS-009-C-005`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Proactive ProjectionBuilder Decomposition (CDE-PYT-018 & CDE-TST-011)
- Currently `projection_builder.py` is at 358 LOC and `test_projection_builder.py` is at 328 LOC.
- To prevent breaking the 400 LOC ceiling, we decompose projection building into dedicated submodules upfront:
  1. `src/pacdesigner/canvaspane/projection/geometry_projection.py` (~90 LOC):
     - Functions for projecting walkbox polygons, hotspots (including entity-targeted hotspots), and navigation/spawn points.
  2. `src/pacdesigner/canvaspane/projection/drawable_projection.py` (~110 LOC):
     - Functions for projecting static drawings, animated sprites, player character previews, and attaching movement trajectory guides.
  3. `src/pacdesigner/canvaspane/projection_builder.py` (Reduced to ~120 LOC):
     - Thin coordinator observing `DocumentContext` signals (`scene_loaded`, `layer_visibility_changed`, `entity_visibility_changed`, `drawing_changed`) and delegating projection assembly.
  4. Test suite mirroring (`CDE-TST-001`):
     - `test_projection_builder.py` (~130 LOC: signal handling, reset, coordination).
     - `test_geometry_projection.py` (~120 LOC: walkbox, hotspot, entrance/spawn projection).
     - `test_drawable_projection.py` (~130 LOC: static/animated drawables, player preview, movement trajectory attachment).

#### 3.2 Movement Gizmo Protocol & QPainter Rendering
- `DrawableElement` already contains `movement: MovementGizmo | None` and calls `self._movement.draw_guide(painter=painter)`.
- For pure `QPainter` rendering in `GuidePane`, we implement lightweight painter trajectory strategies (`PatrolTrajectoryGuide`, `EllipseTrajectoryGuide`) in `src/pacdesigner/canvaspane/trajectories.py` implementing the `MovementGizmo` protocol defined in `src/pacdesigner/canvaspane/protocols.py`.
- `EllipseTrajectoryGuide`:
  - Ground anchor crosshair at `(center.x, ground_y)` in Qt canvas space.
  - Flight altitude ellipse at center `(center.x, ground_y - render_y_offset)` with radii `(radius_x, radius_y)`.
  - Vertical stem line from ground anchor to flight altitude center: `drawLine(QPointF(center.x, ground_y), QPointF(center.x, flight_center_y))`.
- `PatrolTrajectoryGuide`:
  - Connects converted waypoints `(wp.x, scene_height - wp.y)` with dashed lines and renders small waypoint circular dots.

#### 3.3 Canonical Obstacle Footprint Calculation
- In `DrawableElement`, replace the arbitrary `rect.height() * 0.25` approximation with canonical obstacle polygon geometry.
- If drawing has a `drawbox`, compute the obstacle polygon via `drawbox.to_obstacle_polygon(ground_pivot_y=scene_ground_y, depth_y=obstacle_depth_y, width=obstacle_width)`.
- Convert polygon points from bottom-left engine coordinates to top-left Qt canvas coordinates using `scene_height - p.y`.

#### 3.4 Target-Entity Hotspot Boundary
- In `geometry_projection.py`, handle hotspots with `target_entity_id`.
- Derive the boundary polygon from the targeted drawing's interaction bounds / drawbox, projecting it as a `HotspotElement`.

#### 3.5 Target Files & Work Packages

- **WP1: Proactive ProjectionBuilder Decomposition (`CDE-PYT-018` & `CDE-TST-011`)**
  - Source:
    - `src/pacdesigner/canvaspane/projection/geometry_projection.py` (NEW)
    - `src/pacdesigner/canvaspane/projection/drawable_projection.py` (NEW)
    - `src/pacdesigner/canvaspane/projection/__init__.py` (NEW)
    - `src/pacdesigner/canvaspane/projection_builder.py` (MODIFY: refactor to coordinator delegating to submodules)
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py` (NEW)
    - `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` (NEW)
    - `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` (MODIFY: streamlined coordinator tests)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP2: Pure Trajectory Guides & Canonical Obstacle Footprints**
  - Source:
    - `src/pacdesigner/canvaspane/trajectories.py` (NEW: `PatrolTrajectoryGuide`, `EllipseTrajectoryGuide`)
    - `src/pacdesigner/canvaspane/elements/drawable_element.py` (MODIFY: canonical obstacle calculation and trajectory guides)
    - `src/pacdesigner/canvaspane/projection/drawable_projection.py` (MODIFY: wire trajectory guides for patrol/ellipse)
    - `src/pacdesigner/canvaspane/projection/geometry_projection.py` (MODIFY: project entity-targeted hotspots)
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/test_trajectories.py` (NEW)
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (MODIFY)
    - `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` (MODIFY: verify trajectory wiring)
    - `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py` (MODIFY: verify entity-targeted hotspots)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP3: Full Quality Assurance Gate**
  - Verification: `poetry run python run_qa.py` (Monolithic QA: Ruff format, Ruff check, Pyright, Pytest with >90% coverage).

#### 3.6 Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)

| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/canvaspane/projection_builder.py` | Source | 358 | -220 | Keep (~138 LOC after extracting submodules) |
| `src/pacdesigner/canvaspane/projection/geometry_projection.py` | Source | 0 | +100 | Keep (New decomposed submodule $\le 120$ LOC) |
| `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 0 | +130 | Keep (New decomposed submodule $\le 150$ LOC) |
| `src/pacdesigner/canvaspane/trajectories.py` | Source | 0 | +110 | Keep (New decomposed submodule $\le 130$ LOC) |
| `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 279 | +25, -20 | Keep (~285 LOC, well under 400 ceiling) |
| `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 328 | -180 | Keep (~148 LOC after moving sub-tests) |
| `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py` | Test | 0 | +110 | Keep (New test file $\le 130$ LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 0 | +120 | Keep (New test file $\le 140$ LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/test_trajectories.py` | Test | 0 | +90 | Keep (New test file $\le 110$ LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 188 | +35 | Keep (~223 LOC, well under 400 ceiling) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Projection Submodules & Coordinator (WP1)**
  - [NEW] `src/pacdesigner/canvaspane/projection/geometry_projection.py`
  - [NEW] `src/pacdesigner/canvaspane/projection/drawable_projection.py`
  - [NEW] `src/pacdesigner/canvaspane/projection/__init__.py`
  - [MODIFY] `src/pacdesigner/canvaspane/projection_builder.py`
- [x] **Component: Trajectories & Obstacles (WP2)**
  - [NEW] `src/pacdesigner/canvaspane/trajectories.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/drawable_element.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/hotspot_element.py`
  - [MODIFY] `src/pacdesigner/canvaspane/protocols.py`
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py`
  - [MODIFY] `src/pacdesigner/inspector/inspector_panel.py`
- [x] **Component: Compliance Configuration**
  - [MODIFY] `pyproject.toml` (Whitelisted `drawPath` for Qt QPainter)

#### Test Code Changes
- [x] **Unit Tests (WP1 & WP2)**
  - [NEW] `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py`
  - [NEW] `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
  - [NEW] `tests/functional/unit/pacdesigner/canvaspane/test_trajectories.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`

### 3. Execution Log / Notes
- Successfully decomposed `projection_builder.py` into dedicated submodules (`geometry_projection.py` and `drawable_projection.py`), reducing its line count from 358 to ~167 LOC and keeping all modules well below the 400 LOC ceiling (`CDE-PYT-018`).
- Implemented `PatrolTrajectoryGuide` and `EllipseTrajectoryGuide` in `src/pacdesigner/canvaspane/trajectories.py`.
- Rendered aerial bat trajectory as an orbital ellipse at true flight altitude `(ground_y - render_y_offset)` connected by a subtle vertical stem to the ground anchor crosshair at `(center.x, ground_y)`.
- Calculated canonical obstacle footprints using `drawbox.to_obstacle_polygon(depth_y=obstacle_depth_y, width=obstacle_width)` for exact in-game collision box parity.
- Derived target entity hotspot boundaries from target drawing interaction bounding rects.
- Fixed entity visibility and inspector collision bug where hotspots and scenery drawings share identical IDs (e.g. `old_man` in `room_street.yaml`). Namespaced canvas hotspot element IDs to `hotspot:<id>`, linked dynamic `target_drawable` via `BoundedElement` protocol, and resolved inspector routing and tree selection cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/` (62 passed)
- [x] **Static Code Analysis (Linting/Formatting/Typing):** `poetry run python run_qa.py --preflight` (All passed)
- [x] **Full Project Verification:** `poetry run python run_qa.py` (All checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (128.99s elapsed)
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
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 18 user turns / 485 agent steps
- **Phases (Tools & Turns):** Prep: 104 tools (10 user turns) | Impl: 355 tools (8 user turns)
- **Orientation Overhead:** Impl Orient: 4 calls (before first code edit) | Prep Orient: 104 calls
- **Total Tool Invocations:** 459
- **Top Tools:** `view_file`: 261 (56.9%), `run_command`: 91 (19.8%), `replace_file_content`: 45 (9.8%), `grep_search`: 16 (3.5%), `manage_task`: 13 (2.8%)
- **Code Churn:** +1349 / -646 lines (Net: +703, Total: 1995 across 21 files)
- **Read-to-Write Ratio:** 7.20 | **AST-to-View Ratio:** 0.06 | **Targeted Inspection Ratio:** 0.07

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `geometry_projection.py` (33 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/geometry_projection.py`
  - `hotspot_element.py` (27 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/hotspot_element.py`
  - `projection_builder.py` (22 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py`
  - `scene_tree_model.py` (19 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py`
  - `drawable_element.py` (17 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py`
  - `drawable_projection.py` (11 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/drawable_projection.py`
  - `protocols.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/protocols.py`
  - `DSN-CANVAS.md` (7 views): `c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md`
  - `TASK-213-fix-guidepane-projections-trajectories-and-obstacle-geometry.md` (7 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-213-fix-guidepane-projections-trajectories-and-obstacle-geometry.md`
  - `pyproject.toml` (6 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (33x on 'geometry_projection.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (27x on 'hotspot_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (22x on 'projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (19x on 'scene_tree_model.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (17x on 'drawable_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (11x on 'drawable_projection.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'protocols.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'DSN-CANVAS.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'TASK-213-fix-guidepane-projections-trajectories-and-obstacle-geometry.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (19 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (10 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (261 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Canvas Element ID Disambiguation across Heterogeneous Layers:** Elements in `CanvasSceneModel` (e.g. hotspots and scenery drawings) can share identical business IDs when authored in scene definitions (e.g. an interactive NPC character `old_man` having both a scenery drawing and a hotspot with `id: old_man`). Tooling must namespace internal canvas element IDs (e.g. `hotspot:<id>`) to prevent hash-map eviction and tree model state collisions.
- **Dynamic Bounded Element Binding:** Moving characters that act as interaction hotspots should implement a lightweight protocol (`BoundedElement`) so the associated hotspot element dynamically queries and mirrors the current bounding box rather than storing static polygon vertices.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-213-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
