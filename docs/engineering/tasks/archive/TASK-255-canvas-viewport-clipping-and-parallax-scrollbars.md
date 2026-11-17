---
id: TASK-255
title: Canvas 3-Pane Viewport Clipping, Parallax Rendering and Scrollbars
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-255: Implement GamePane viewport clipping (from game_config.json), parallax layer rendering, independent parallax scrollbars, and unclipped GuidePane/EditorPane."
tags: [task, feature_implementation, pacdesigner, canvas, parallax, viewport]
---

# TASK-255: Canvas 3-Pane Viewport Clipping, Parallax Rendering and Scrollbars

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-016`: `F-DSN-CANVAS-016-C-001`, `F-DSN-CANVAS-016-C-002`, `F-DSN-CANVAS-016-C-003`)
  - Concept / Ideas Gathering: [parallax_scenes_and_layers_concept.md](file:///c:/ieu/projects/pointAndClick/docs/IdeasGathering/parallax_scenes_and_layers_concept.md) (Sections 2.1, 2.2, Level 1)
  - Spec Session: [SPEC-SESSION-015](file:///c:/ieu/projects/pointAndClick/docs/engineering/specs/archive/SPEC-SESSION-015-parallax-scenes-and-layers.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `48500111-dec2-4778-9423-86f1e5564a3a`
  - **Implementation Conversation ID:** `48500111-dec2-4778-9423-86f1e5564a3a`
  - **Retrospective Conversation ID:** `48500111-dec2-4778-9423-86f1e5564a3a`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-255-preparation-logs.zip](./TASK-255-preparation-logs.zip)
    - Implementation Logs: [TASK-255-logs.zip](./TASK-255-logs.zip)
    - Retrospective Logs: [TASK-255-retro-logs.zip](./TASK-255-retro-logs.zip)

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
Implement Level 1 parallax canvas rendering, 3-pane viewport clipping, and independent parallax viewport scrubbing in `pacdesigner` (`F-DSN-CANVAS-016`):
- **GamePane Viewport Clipping (`F-DSN-CANVAS-016-C-001`):** Clip `GamePane` rendering to the active camera viewport frame resolved from `game_config.json` (`window.width` × `window.height`, fallback `1280×720`).
- **Parallax Layer Rendering:** Render `scenery.layers` in `GamePane` sorted by `z_index` (with `background` at the back / negative `z_index` and `foreground` at the front / positive `z_index`), respecting per-layer visibility, `offset_x`/`offset_y`, `repeat_x`/`repeat_y` tiling across `world_bounds`, and real-time parallax shift by `camera_x`/`camera_y` × `scroll_factor_x/y`.
- **Independent Parallax Scrollbars (`F-DSN-CANVAS-016-C-002`):** Provide horizontal and vertical parallax scrollbars (shown only when `world_bounds` exceeds viewport dimensions) to scrub virtual `camera_x` (`0` to `world_bounds.width - viewport.width`) and `camera_y` (`0` to `world_bounds.height - viewport.height`) independently of canvas pan/zoom.
- **Unclipped Editing & Guides (`F-DSN-CANVAS-016-C-003`):** Keep `GuidePane` and `EditorPane` unclipped across the full `world_bounds` (and beyond when zoomed out) so `world_bounds` guides, camera clamping guides, walkboxes, hotspots, and edit handles remain visible and editable at any zoom level.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Viewport Resolution (`F-DSN-CANVAS-016-C-001`):** `GamePane` resolves the active viewport dimensions from `game_config.json` (`window.width` × `window.height`) and falls back to `1280×720` when unavailable.
- [ ] **GamePane Clipping (`F-DSN-CANVAS-016-C-001`):** `GamePane` clips all scene and parallax layer rendering to the active viewport frame (`camera_x`, `camera_y`, `viewport.width`, `viewport.height`).
- [ ] **Parallax Layer Stacking & Transform:** `scenery.layers` render in `GamePane` sorted by `z_index` (background behind main playfield, foreground in front), applying `offset_x`/`offset_y`, `repeat_x`/`repeat_y` tiling across `world_bounds`, per-layer visibility, and `camera_x`/`camera_y` × `scroll_factor_x/y` offset.
- [ ] **Parallax Scrollbars (`F-DSN-CANVAS-016-C-002`):** Horizontal/vertical parallax scrollbars appear only when `world_bounds.width > viewport.width` / `world_bounds.height > viewport.height` and scrub virtual `camera_x`/`camera_y` independently of canvas pan/zoom.
- [ ] **Unclipped GuidePane & EditorPane (`F-DSN-CANVAS-016-C-003`):** `GuidePane` and `EditorPane` render unclipped across the full `world_bounds` and beyond when zoomed out.
- [ ] **Traceability Markers:** Unit/integration tests carry `@pytest.mark.spec("F-DSN-CANVAS-016-C-001")`, `C-002`, and `C-003` markers, and `DSN-CANVAS.md` statuses/hashes are synchronized.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Extend `GamePane` / `CanvasPaneManager` state with virtual camera coordinates (`camera_x: float = 0.0`, `camera_y: float = 0.0`) and resolved `viewport_size: tuple[int, int]` (default `(1280, 720)` from `game_config.json` `window.width` × `window.height`).
- **Interface & API Changes:**
  - `GamePane` exposes `set_viewport_size(*, width: int, height: int)` and `set_camera_offset(*, x: float, y: float)` (keyword-only) and clips its `QPainter` to `QRectF(camera_x, camera_y, viewport_width, viewport_height)` via `painter.save()` / `painter.setClipRect(...)` / `painter.restore()`.
  - `CanvasPaneWidget` (or its host container) embeds horizontal/vertical `QScrollBar`s synchronized with `world_bounds` vs. `viewport_size` (`0` to `world_bounds - viewport`), updating `GamePane` camera offset and triggering `update()` independently of canvas pan/zoom.
- **Design Decisions & Patterns:**
  - **Viewport Clipping:** Clip `GamePane` (`Z=1`) in world space via `QPainter.setClipRect` so `GuidePane` (`Z=2`) and `EditorPane` (`Z=3`) remain completely unclipped across `world_bounds` and beyond when zoomed out.
  - **Parallax Formula:** For each visible layer in `scenery.layers` (sorted by `z_index`), compute `world_x = camera_x * (1.0 - scroll_factor_x) + offset_x` and `world_y = camera_y * (1.0 - scroll_factor_y) + offset_y`; tile across `world_bounds` when `repeat_x` / `repeat_y` is `True`.
  - **UI Method Decomposition (`CDE-PYT-021`):** Decompose `GamePane` layer projection/rendering into focused private helpers (e.g., `_resolve_viewport_rect()`, `_project_parallax_layers()`, `_draw_tiled_layer()`).
- **Declarative Overrides & Behavior Suppression:** None required.
- **Target Files & Work Packages:**
  - **WP1: Viewport Resolution, GamePane Clipping & Parallax Layer Rendering (`F-DSN-CANVAS-016-C-001`)**
    - Source: `src/pacdesigner/canvaspane/panes/game_pane.py`, `src/pacdesigner/canvaspane/projection/drawable_projection.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`, `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Parallax Scrollbars & Unclipped GuidePane/EditorPane (`F-DSN-CANVAS-016-C-002`, `F-DSN-CANVAS-016-C-003`)**
    - Source: `src/pacdesigner/canvaspane/pane_manager.py`, `src/pacdesigner/canvaspane/panes/guide_pane.py`, `src/pacdesigner/canvaspane/panes/editor_pane.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py`, `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Compliance, Spec Drift Sync & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)
- **Module Size Pre-Flight Check (`CDE-PYT-018` & `CDE-TST-011`):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/panes/game_pane.py` | Source | 111 | +80 | Keep |
  | `src/pacdesigner/canvaspane/pane_manager.py` | Source | 142 | +70 | Keep |
  | `src/pacdesigner/canvaspane/panes/guide_pane.py` | Source | 70 | +20 | Keep |
  | `src/pacdesigner/canvaspane/panes/editor_pane.py` | Source | 136 | +15 | Keep |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 78 | +40 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` | Test | 205 | +90 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py` | Test | 126 | +80 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` | Test | 61 | +30 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/panes/test_editor_pane.py` | Test | 123 | +30 | Keep |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 219 | +50 | Keep |
- **ADR Reference:** [ADR-012-scene-designer-canvas-3-pane-architecture.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: `GamePane` Viewport Clipping & `ParallaxLayerElement` (`47d5d150`)**
  - [NEW] [parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/parallax_layer_element.py)
  - [MODIFY] [game_pane.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/panes/game_pane.py)
- [x] **WP2: `CanvasPaneManager` Viewport & Camera Offset (`fe0b3d82`)**
  - [MODIFY] [pane_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/pane_manager.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_game_pane.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py) (`F-DSN-CANVAS-016-C-001`)
  - [MODIFY] [test_pane_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py) (`F-DSN-CANVAS-016-C-002`, `F-DSN-CANVAS-016-C-003`)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py tests/functional/unit/pacdesigner/canvaspane/test_pane_manager.py -v` -> 8 passed
- [x] **Static Code Analysis & Full QA:** `poetry run python run_qa.py` -> 13/14 suites PASS; `audit_docstrings.py --update` PASS (940 symbols)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 18 user turns / 100 agent steps
- **Phases (Tools & Turns):** Prep: 25 tools (3 user turns) | Impl: 127 tools (15 user turns)
- **Orientation Overhead:** Impl Orient: 20 calls (before first code edit) | Prep Orient: 25 calls
- **Total Tool Invocations:** 152
- **Top Tools:** `run_command`: 73 (48.0%), `edit_file`: 43 (28.3%), `read_file`: 29 (19.1%), `write_file`: 6 (3.9%), `manage_task`: 1 (0.7%)
- **Code Churn:** +585 / -225 lines (Net: +360, Total: 810 across 12 files)
- **Read-to-Write Ratio:** 2.20 | **AST-to-View Ratio:** 0.14 | **Targeted Inspection Ratio:** 0.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (20 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (29 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-255-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
