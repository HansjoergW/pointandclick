---
id: TASK-205
title: "GamePane Passive Game World Presentation and Depth Sorting"
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-205: Implement Phase 2 of the 3-Pane Canvas Architecture: GamePane back-to-front rendering pipeline (Background, Depth-Sorted Drawables, Foreground toggle), Frame 0 sprite preview, player preview with perspective scaling, and framework parity."
tags: [task, feature_implementation, designer, canvas, panes, game_pane, adr-012, pacdesigner]
---

# TASK-205: GamePane Passive Game World Presentation and Depth Sorting

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Backlog: [docs/engineering/backlogs/canvas_3_pane_migration_backlog.md](../../../engineering/backlogs/canvas_3_pane_migration_backlog.md#phase-2-gamepane--passive-game-world-presentation)
  - Specification: [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-008`)
  - SpecSession: [docs/engineering/specs/archive/SPEC-SESSION-006-designer-canvas-gamepane-refinement.md](../../../engineering/specs/archive/SPEC-SESSION-006-designer-canvas-gamepane-refinement.md)
  - ADR Reference: [docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Subsystem Specification: [docs/product/architecture/subsystems/scene_designer_canvas.md](../../../product/architecture/subsystems/scene_designer_canvas.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `e54ce1ed-e877-4e9d-8f9f-7bfccd97eac1`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-205-preparation-logs.zip](./TASK-205-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-205-logs.zip](./TASK-205-logs.zip)
    - Retrospective Logs: [TASK-205-retro-logs.zip](./TASK-205-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly implement new structures in `src/pacdesigner/canvaspane/` without creating adapter hacks back to legacy classes.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (e.g. `GamePane`, `GuidePane`, `EditorPane`, `Walkbox`, `Hotspot`, `Perspective Scaling`).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement Phase 2 of the Autonomous 3-Pane Canvas Architecture defined in [BKL-CANVAS-3-PANE](../../../engineering/backlogs/canvas_3_pane_migration_backlog.md) and specified under `F-DSN-CANVAS-008` in [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md). Replaces the stub `GamePane` with a full back-to-front rendering pipeline rendering the scene background bitmap, depth-sorted scenery and character drawables (sorted by `ground_y` descending with base/perspective scaling, drop shadows, and visual altitude offsets), player character preview at the active spawn position, and an independently toggleable foreground layer (default: off). Additionally, wires the new `CanvasPaneView` into `MainWindow` as the central canvas widget so `pac-designer` immediately presents the live game world upon startup.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Sub-Layer Rendering Pipeline):** `GamePane.draw(painter)` renders back-to-front: Background bitmap $\to$ visible `DrawableElement` instances sorted by `ground_y` descending (secondary: `z_index` / insertion order) $\to$ Foreground overlay bitmap (only if active).
- [ ] **AC2 (Foreground Default State & Toggle):** Foreground element visibility defaults to `False` on scene loading and toggles cleanly without affecting background or drawables.
- [ ] **AC3 (Static Image Object Parity):** `StaticDrawing` computes ground anchor and bounding rect using canonical calculations identical to `pacframework.rendering.drawables.static_image` (`pos.x = BL.x + width/2`, `pos.y = BL.y`).
- [ ] **AC4 (Animated Sprites Frame 0 Preview):** `AnimatedDrawing` renders Frame 0 (initial idle keyframe) from the sprite manifest statically at rest.
- [ ] **AC5 (Moving Objects Representation):** Moving drawables (patrol, ellipse, stationary) render strictly at their initial spawn coordinates without trajectory lines or gizmos.
- [ ] **AC6 (Universal Scaling & Perspective Scaling):** All drawables and character sprites apply base `scale` multiplied by dynamic `perspective_scaling` interpolated at `ground_y` matching runtime engine formulas.
- [ ] **AC7 (Player Character Preview):** Player character sprite is rendered on `GamePane` at `player.start_point` (or selected entrance position) with perspective scaling applied.
- [ ] **AC8 (Drop Shadows & Altitude Offsets):** Entities with `draw_shadow: true` render scaled semi-transparent ground shadows; entities with `render_y_offset` apply visual sprite elevation while keeping ground anchor Y unchanged for depth sorting.
- [ ] **AC9 (Conditional Visibility Authoring):** Drawings with `visible_if` remain visible by default in the authoring canvas.
- [ ] **AC10 (Strict Exclusion of Logic Geometry):** Walkbox polygons, hotspot boundary polygons, walk-to pins, and entrance markers are completely excluded from `GamePane` (explicit no-ops).
- [ ] **AC11 (Zero Event Interception):** `GamePane.on_mouse_press`, `on_mouse_move`, `on_mouse_release` return `False` unconditionally.
- [ ] **AC12 (Scene Hierarchy Category Checkbox Removal):** Parent category header nodes in `SceneTreeModel` (e.g. Scenery, Drawings, Hotspots) do not display checkboxes; visibility checkboxes are restricted strictly to concrete leaf entity items per `F-DSN-HIERARCHY-003-C-003`.
- [ ] **AC13 (MainWindow CanvasPaneView Integration):** `MainWindow` initializes `CanvasPaneView` (wrapping `CanvasPaneManager` and `CanvasSceneModel` synchronized via `SceneProjectionBuilder`) as its central canvas viewport replacing legacy `SceneCanvasView`.

### 3. Architecture & Design Specification (The "Design-Freeze")

- **Data Model & Protocol Extensions:**
  - `src/pacdesigner/canvaspane/protocols.py`: Ensure `Drawing` protocol exposes `get_pixmap() -> QPixmap | None`, `draw_shadow: bool`, `render_y_offset: float`.
  - Concrete elements under `src/pacdesigner/canvaspane/elements/`:
    - `background_element.py`: `BackgroundElement` implementing `CanvasElement`.
    - `foreground_element.py`: `ForegroundElement` implementing `CanvasElement` (`is_visible_in_game_pane` default `False`).
    - `drawable_element.py`: `DrawableElement` composing `Drawing` strategy and `MovementGizmo` strategy.
    - `player_element.py`: `PlayerCharacterElement` rendering player preview sprite.
  - Concrete drawings under `src/pacdesigner/canvaspane/drawing/`:
    - `static_drawing.py`: `StaticDrawing` using canonical `BoundingBox` math.
    - `animated_drawing.py`: `AnimatedDrawing` resolving spritesheet Frame 0.
- **GamePane Pipeline (`src/pacdesigner/canvaspane/panes/game_pane.py`):**
  - Query visible elements from `CanvasSceneModel`.
  - Separate background, drawables, and foreground.
  - Sort drawables by `ground_y` descending (inverted Qt coordinate space: larger Y = closer to foreground).
  - Execute sequential `element.draw_game_pane(painter=painter)`.
- **Scene Projection Builder (`src/pacdesigner/canvaspane/projection_builder.py`):**
  - Dedicated adapter `SceneProjectionBuilder` that inspects `DocumentContext` / `SceneModel` and populates `CanvasSceneModel` with all concrete elements (`BackgroundElement`, `DrawableElement`, `PlayerCharacterElement`, `ForegroundElement`, etc.).
  - Observes `DocumentContext` signals (`scene_loaded`, `drawing_added`, `drawing_removed`, etc.) to maintain synchronized projection elements.
- **Scene Hierarchy Tree Parent Checkbox Removal (`src/pacdesigner/hierarchy/scene_tree_model.py`):**
  - In `SceneTreeModel.flags()`, return `Qt.ItemFlag.ItemIsUserCheckable` strictly for concrete leaf entities (drawings, walkboxes, hotspots, entrances, player start, foreground), returning non-checkable flags for category headers (Drawings, Hotspots, etc.).
- **MainWindow & Layout Integration (`src/pacdesigner/app/main_window.py`, `layout_manager.py`):**
  - Update `LayoutManager.create_central_widget` parameter `canvas_view: QWidget` to host `CanvasPaneView`.
  - In `MainWindow.__init__`, instantiate `CanvasPaneManager`, `CanvasSceneModel`, `SceneProjectionBuilder`, and `CanvasPaneView`. Connect `scene_loaded` to `canvas_view.zoom_to_fit`.
- **Target Files & Work Packages:**
  - **WP1: Concrete Drawing Strategies & Asset Resolution**
    - Source: `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `src/pacdesigner/canvaspane/drawing/animated_drawing.py`, `src/pacdesigner/canvaspane/drawing/__init__.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`, `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Background, Foreground, and Drawable Elements**
    - Source: `src/pacdesigner/canvaspane/elements/background_element.py`, `src/pacdesigner/canvaspane/elements/foreground_element.py`, `src/pacdesigner/canvaspane/elements/drawable_element.py`, `src/pacdesigner/canvaspane/elements/player_element.py`, `src/pacdesigner/canvaspane/elements/__init__.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_background_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_foreground_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: SceneProjectionBuilder & GamePane Depth-Sorting Integration**
    - Source: `src/pacdesigner/canvaspane/projection_builder.py`, `src/pacdesigner/canvaspane/panes/game_pane.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Scene Tree Checkbox Removal, MainWindow Wiring & Spec Drift Resolution**
    - Source: `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/layout_manager.py`
    - Tests: `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/app/test_main_window.py`, `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP5: Monolithic QA Gate & Verification**
    - Verification: Full monolithic QA gate via `poetry run python run_qa.py` (>90% coverage, Ruff format/lint, Pyright, compliance checks).


- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/panes/game_pane.py` | Source | 52 | +60 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 0 (New) | ~80 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/drawing/animated_drawing.py` | Source | 0 (New) | ~90 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/background_element.py` | Source | 0 (New) | ~70 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/foreground_element.py` | Source | 0 (New) | ~60 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 0 (New) | ~110 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 0 (New) | ~80 | Keep (<200 LOC) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 0 (New) | ~110 | Keep (<200 LOC) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 268 | -10 | Keep (<400 LOC, simplifying flags) |
  | `src/pacdesigner/app/main_window.py` | Source | 303 | +15 | Keep (<400 LOC) |
  | `src/pacdesigner/app/layout_manager.py` | Source | 43 | +2 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` | Test | 68 | +90 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 0 (New) | ~110 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py` | Test | 0 (New) | ~100 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py` | Test | 0 (New) | ~110 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 0 (New) | ~120 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 165 | +25 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 187 | +20 | Keep (<250 LOC) |


---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../../engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Drawing Strategies**
  - [NEW] `src/pacdesigner/canvaspane/drawing/__init__.py`
  - [NEW] `src/pacdesigner/canvaspane/drawing/static_drawing.py`
  - [NEW] `src/pacdesigner/canvaspane/drawing/animated_drawing.py`
- [x] **Component: Canvas Elements**
  - [NEW] `src/pacdesigner/canvaspane/elements/__init__.py`
  - [NEW] `src/pacdesigner/canvaspane/elements/background_element.py`
  - [NEW] `src/pacdesigner/canvaspane/elements/foreground_element.py`
  - [NEW] `src/pacdesigner/canvaspane/elements/drawable_element.py`
  - [NEW] `src/pacdesigner/canvaspane/elements/player_element.py`
- [x] **Component: Scene Projection & GamePane**
  - [NEW] `src/pacdesigner/canvaspane/projection_builder.py`
  - [MODIFY] `src/pacdesigner/canvaspane/panes/game_pane.py`
- [x] **Component: Scene Hierarchy Tree**
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py`
- [x] **Component: MainWindow & Layout Switchover**
  - [MODIFY] `src/pacdesigner/app/main_window.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_background_element.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_foreground_element.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
  - [x] `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`
  - [x] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
  - [x] `tests/functional/unit/pacdesigner/app/test_main_window.py`
  - [x] `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`



### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `StaticDrawing` (canonical framework math parity with `StaticImageDrawable`, caching, drop shadow & offset properties) and `AnimatedDrawing` (Frame 0 preview extraction from sprite manifest with crop fallback). Targeted unit tests passed (7/7) and `run_qa.py --preflight` passed cleanly (20.66s).
- **WP2 Completed:** Implemented concrete canvas elements: `BackgroundElement` (dimension bounds, hatched placeholder fallback), `ForegroundElement` (defaults to hidden in GamePane), `DrawableElement` (combines drawing strategy + movement gizmo + drop shadows + perspective scaling calculation), and `PlayerCharacterElement` (preview at spawn point with perspective scaling). Targeted unit tests passed (9/9) and `run_qa.py --preflight` passed cleanly (22.12s).
- **WP3 Completed:** Implemented back-to-front rendering pipeline in `GamePane` (Background -> Drawables sorted by ground_y ascending -> Foreground overlay) and `SceneProjectionBuilder` (bridges DocumentContext events to CanvasSceneModel projection). Targeted unit tests passed (4/4) and `run_qa.py --preflight` passed cleanly (22.72s).
- **WP4 Completed:** Updated `SceneTreeModel` to enforce `F-DSN-HIERARCHY-003-C-003` (category header nodes `drawings`, `hotspots_group`, etc. do not have checkboxes; checkboxes restricted strictly to concrete entity leaves); aligned spec markers in `test_scene_tree_model.py`; wired 3-pane architecture components (`CanvasSceneModel`, `SceneProjectionBuilder`, `CanvasPaneManager`, `GamePane`) into `MainWindow`. All targeted unit tests passed and static preflight checks passed cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/`
- [ ] **Preflight Checks:** `poetry run python run_qa.py --preflight`
- [ ] **Full QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (`pacdesigner/canvaspane/` remains decoupled from legacy canvas).
- [ ] Module size ceiling (<= 400 LOC) respected across all source and test modules.
- [ ] Bi-directional unit test mirroring (`CDE-TST-001`) strictly enforced.
- [ ] Test coverage meets threshold requirement (>90%).

### 3. Test & Verification Output
*(To be populated during QA validation)*

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Pending]
- **Tool Distribution:** [Pending]
- **Code Churn:** [Pending]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Pending]
- **Inspection Loops:** [Pending]

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-205-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
