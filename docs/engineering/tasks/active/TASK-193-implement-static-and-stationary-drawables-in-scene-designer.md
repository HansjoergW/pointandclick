---
id: TASK-193
title: implement-static-and-stationary-drawables-in-scene-designer
type: task
status: IN_PROGRESS
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-193: Implement static and stationary drawable rendering, ground pivot anchors, and blocking area gizmos in pacdesigner canvas, tree, and inspector (REQ-DSN3-001)."
tags: [task, feature_implementation, pacdesigner, drawables, scenery, gizmos, ground_pivot, blocks_movement]
---

# TASK-193: Implement Static & Stationary Drawables in Scene Designer

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-DSN3-scene-designer-phase3.md](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-001`)
  - PRD: [docs/product/prd/scene-editor.md](../../../product/prd/scene-editor.md) (`PRD-EDT-005A`)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [docs/engineering/guidelines/code/python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md), [docs/engineering/guidelines/code/test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `5c6b36dc-f19e-4838-88ba-8bd09112b686`
  - **Design & Thought Log:** [TASK-193-thoughts.md](../../../scratch/TASK-193-thoughts.md)
  - **Preparation Logs Archive:** [TASK-193-preparation-logs.zip](../archive/TASK-193-preparation-logs.zip)
  - **Execution Logs Archive:** [TASK-193-logs.zip](./TASK-193-logs.zip)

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
In `pacdesigner`, scene visual editing is currently limited to background/foreground images, walkbox polygons, and hotspots. Scene scenery elements (`scenery.drawings`), such as street lanterns (`static_img_object`) and stationary animated scenery (`animated_sprite`), are parsed in data models but cannot be viewed, selected, or inspected on the 2D canvas. Furthermore, game authors lack visual feedback for the logical **Ground Pivot ("Nullpunkt")** determining depth/Z-sorting and the **Blocking Area ("Blockierender Bereich")** for props that block character pathfinding (`blocks_movement: true`).

The goal of this task is to implement static and stationary drawable rendering on the `pacdesigner` canvas:
1. Introduce `DrawableGraphicsItem` (supporting static images and bounding drawboxes).
2. Render visual Gizmos for **Ground Pivot** (`ground_offset`) and **Blocking Area** (`blocks_movement: true`, `drawbox` / `obstacle_depth_y`).
3. Connect drawings to `DocumentContext`, `SceneTreeModel`, and `InspectorPanel` with a dedicated `DrawingInspector`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Canvas Rendering:** `SceneGraphicsScene` instantiates and renders all scenery drawings (`scenery.drawings`) using `DrawableGraphicsItem`, displaying textures resolved from project asset paths with correct scaling and inverted Y-coordinates.
- [ ] **Mandatory ID Auto-Assignment:** `DocumentContext` guarantees every drawing has a unique ID, cleanly synthesizing `<type>_<index>` for drawings in legacy scenes where `id` is null upon load.
- [ ] **Ground Pivot Gizmo:** Each drawable displays a distinct anchor crosshair/point gizmo at its simulation base coordinate $(x, y)$ calculated from `ground_offset`. A draggable handle allows adjusting `ground_offset` independently.
- [ ] **Blocking Area Gizmo:** If `blocks_movement: true`, an obstacle outline is rendered around the collision footprint (`drawbox.to_obstacle_polygon()`) on the canvas using semi-transparent hatching.
- [ ] **Structured Z-Bands:** Canvas items stack according to defined bands: Background $Z=0.0$, Walkbox $Z=5.0$, Static Drawables $Z=10.0$ (fine-tuned by ground-pivot Y), Hotspots $Z=20.0$, Foreground $Z=30.0$, and Gizmos/Handles $Z=50.0$.
- [ ] **Layer Visibility & Toggling:** A new `drawings` layer toggle in `DocumentContext` and `SceneLayerManager` allows authors to toggle visibility of drawings and their gizmos.
- [ ] **Hierarchy Tree Integration:** `SceneTreeModel` displays all drawings under `Scenery -> Drawings`, showing IDs/types and synchronizing bidirectional selection with the canvas.
- [ ] **Property Inspector:** Selecting a drawing displays its properties in a dedicated `DrawingInspector` form (ID, image asset, drawbox coordinates, `ground_offset`, `blocks_movement`, `obstacle_depth_y`, `obstacle_width`).
- [ ] **Interactive Manipulation:** Selecting and dragging a static drawable's drawbox moves the visual texture, ground pivot, and obstacle footprint synchronously across the canvas.
- [ ] **Inspector Spinbox Updates:** Modifying values in `DrawingInspector` immediately updates the item and gizmos on the canvas.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition & Modularity:**
  - `src/pacdesigner/canvas/items/drawable_item.py`: Dedicated `DrawableGraphicsItem` managing pixmap display, bounding drawbox, and child gizmos.
  - `src/pacdesigner/canvas/items/gizmos/ground_pivot_gizmo.py`: Dedicated visual crosshair/marker for base simulation coordinate $(x, y)$ and altitude stem.
  - `src/pacdesigner/canvas/items/gizmos/obstacle_gizmo.py`: Hatched/tinted rectangular obstacle overlay for `blocks_movement: true`.
  - `src/pacdesigner/inspector/drawing_inspector.py`: Property inspector for editing drawing attributes with numeric spinboxes.
  - `src/pacdesigner/canvas/scene_drawing_manager.py`: Decomposed coordinator managing lifecycle and updates of drawable items on `SceneGraphicsScene`, avoiding line count bloat in `scene_graphics_scene.py` (which is already at 227 LOC).
- **Target Files & Work Packages:**
  - **WP1: Visual Items & Gizmos (`DrawableGraphicsItem`, `GroundPivotGizmo`, `ObstacleGizmo`)**
    - Source: `src/pacdesigner/canvas/items/drawable_item.py`, `src/pacdesigner/canvas/items/gizmos/ground_pivot_gizmo.py`, `src/pacdesigner/canvas/items/gizmos/obstacle_gizmo.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/items/test_drawable_item.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Canvas Integration & Scene Drawing Coordinator**
    - Source: `src/pacdesigner/canvas/scene_drawing_manager.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`, `src/pacdesigner/state/document_context.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Hierarchy Tree & Property Inspector (`DrawingInspector`)**
    - Source: `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/inspector/drawing_inspector.py`, `src/pacdesigner/inspector/inspector_panel.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Full Quality Gate & Monolithic Verification**
    - Verification: `poetry run python run_qa.py` (Full QA suite) -> Final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/items/drawable_item.py` | Source | 0 (New) | ~140 | Keep within <= 250 LOC |
  | `src/pacdesigner/canvas/items/gizmos/ground_pivot_gizmo.py` | Source | 0 (New) | ~70 | Keep within <= 150 LOC |
  | `src/pacdesigner/canvas/items/gizmos/obstacle_gizmo.py` | Source | 0 (New) | ~60 | Keep within <= 150 LOC |
  | `src/pacdesigner/canvas/scene_drawing_manager.py` | Source | 0 (New) | ~120 | Keep within <= 200 LOC (Decomposes scene) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 227 | +20 | Delegate to `SceneDrawingManager` to stay <= 260 LOC |
  | `src/pacdesigner/state/document_context.py` | Source | 288 | +25 | Add drawing query/update helpers (stay <= 320 LOC) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 0 (New) | ~130 | Keep within <= 200 LOC |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 47 | +15 | Wire `DrawingInspector` (stay <= 80 LOC) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 212 | +20 | Update drawing node mapping (stay <= 240 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/items/test_drawable_item.py` | Test | 0 (New) | ~120 | Keep within <= 250 LOC |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py` | Test | 0 (New) | ~100 | Keep within <= 200 LOC |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 0 (New) | ~90 | Keep within <= 200 LOC |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Drawable Items & Gizmos**
  - [NEW] `src/pacdesigner/canvas/items/drawable_item.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/ground_pivot_gizmo.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/obstacle_gizmo.py`
#### Source Code Changes
- [x] **Component: Drawable Items & Gizmos**
  - [NEW] `src/pacdesigner/canvas/items/drawable_item.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/ground_pivot_gizmo.py`
  - [NEW] `src/pacdesigner/canvas/items/gizmos/obstacle_gizmo.py`
- [x] **Component: Canvas Coordinator**
  - [NEW] `src/pacdesigner/canvas/scene_drawing_manager.py`
  - [MODIFY] `src/pacdesigner/canvas/scene_graphics_scene.py`
  - [MODIFY] `src/pacdesigner/state/document_context.py`
  - [NEW] `src/pacdesigner/state/project_resolver.py`
  - [MODIFY] `src/pacdesigner/state/scene_io.py`
- [x] **Component: Hierarchy & Inspector**
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py`
  - [NEW] `src/pacdesigner/inspector/drawing_inspector.py`
  - [MODIFY] `src/pacdesigner/inspector/inspector_panel.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [x] `tests/functional/unit/pacdesigner/canvas/items/test_drawable_item.py`
  - [x] `tests/functional/unit/pacdesigner/canvas/test_scene_drawing_manager.py`
  - [x] `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`
  - [x] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `GroundPivotGizmo`, `ObstacleGizmo`, and `DrawableGraphicsItem` with full drag, selection, and geometry updates. Unit tests passed and `--preflight` verified cleanly (Ruff formatting/linting and Pyright type checking).
- **WP2 Completed:** Implemented `SceneDrawingManager` coordinating canvas items, inverted Y calculations, and obstacle polygons. Updated `SceneGraphicsScene` and `DocumentContext` with drawing signals and mutation methods. Proactively extracted `ProjectResolver` to keep `DocumentContext` under 400 LOC (372 LOC). Auto-assigned stable unique IDs to drawings in `SceneIO.load_scene`. Unit tests and `--preflight` pass cleanly.
- **WP3 Completed:** Implemented `DrawingInspector` form with granular spinboxes and in-place updates. Wired `DrawingInspector` into `InspectorPanel` dynamically on drawing selection. Updated `SceneTreeModel` to map drawings directly with bidirectional selection and fine-grained data updates. All targeted unit tests and `--preflight` pass cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (`pacdesigner` -> `pacframework.core.scene.models`, no reverse imports).
- [x] Zero positional arguments policy (`*` keyword-only arguments).
- [x] Module size limit $\le 400$ LOC verified for all touched source and test files.
- [x] Test coverage meets the framework threshold requirements ($\ge 90\%$).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (101.50s elapsed)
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
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-193-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive.
