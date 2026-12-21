---
id: TASK-311
title: Fix ParallaxLayerElement Y-Axis Coordinate Projection Parity
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-311: Fix ParallaxLayerElement Y-Axis Coordinate Projection Parity."
tags: [task, bug_fix]
---

# TASK-311: Fix ParallaxLayerElement Y-Axis Coordinate Projection Parity

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Specifications: [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-002`, `F-DSN-CANVAS-002-C-001`), [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-002-C-002`, `F-FW-SCENE-RENDERING-006-C-003`)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md) (`DES-ARC-004`), [code.md](../../guidelines/code.md) (`CDE-QT6-009`), [tests.md](../../guidelines/tests.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `b7362031-927c-44d5-8a3e-2b31f2ddab10`
  - **Implementation Conversation ID:** `b7362031-927c-44d5-8a3e-2b31f2ddab10`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-311-thoughts.md](../../../scratch/TASK-311-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-311-preparation-logs.zip](./TASK-311-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-311-logs.zip](./TASK-311-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-311-retro-logs.zip](./TASK-311-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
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
Fix the Y-axis coordinate inversion defect in `pacdesigner`'s `ParallaxLayerElement.draw_game_pane()` so parallax scenery layers project from canonical bottom-left game coordinates (`+Y` up) into top-left Qt `QPainter` canvas coordinates (`+Y` down) via `pacframework.rendering.layout.project_bottom_left_to_top_left`. This restores exact 1:1 vertical orientation parity between the Scene Designer `GamePane` and the Arcade runtime `ParallaxSceneryRenderer` (`F-DSN-CANVAS-002-C-001`, `DES-ARC-004`).

### 2. Functional & Technical Acceptance Criteria
- [x] In `pacdesigner` `GamePane`, a positive `SceneryLayerModel.offset_y` shifts the parallax layer **upward** (smaller Qt `canvas_y`), and a negative `offset_y` shifts the layer **downward** (larger Qt `canvas_y`), matching `ParallaxSceneryRenderer` in Preview/runtime 1:1.
- [x] Vertical parallax shifts from `set_camera_offset(offset=Point(x=..., y=...))` project identically from bottom-left game space into top-left Qt canvas space.
- [x] `repeat_y=True` tiling generates tile origins in bottom-left game space and projects each tile rect via `project_bottom_left_to_top_left(..., scene_height=self._world_height)` without gaps or inverted placement.
- [x] `ParallaxLayerElement.compute_world_origin()` continues to return canonical bottom-left game-space `(world_x, world_y)` coordinates unchanged.
- [x] Unit tests in `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py` reproduce the bug before the fix and pass after the fix with `F-DSN-CANVAS-002-C-001` parity verified for positive/negative `offset_y`, non-zero `camera_y`, and `repeat_y=True`.
- [x] `demo_game/assets/data/scenes/room_wild_west.yaml` updates its parallax layer `offset_y` values to canonical Y-up coordinates (`layer_1: 50`, `layer_2: -8`, `layer_3: -30`) so both `pacdesigner` and Preview render the intended layout identically.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Bug Reproduction & Root Cause
- **Observed Behavior:** Authoring a wide scene with multi-layer parallax (`world_bounds: 1920x360`, `layer_1: offset_y=-50`, `layer_2: offset_y=8`, `layer_3: offset_y=30`) displays layers vertically shifted in opposite directions between `pacdesigner` (`GamePane`) and Arcade Preview (`ParallaxSceneryRenderer`):
  - In `pacdesigner`, `offset_y=-50` shifts up and `offset_y=+30` shifts down.
  - In Preview, `offset_y=-50` shifts down (leaving a 50 px black bar at the top) and `offset_y=+30` shifts up (raising foreground buildings by 60 px relative to the editor view).
- **Expected Behavior:** Both `pacdesigner` (`GamePane`) and `pacframework` (`ParallaxSceneryRenderer`) interpret `offset_y` and vertical parallax in canonical bottom-left Y-up game space (`+Y` = up, `-Y` = down), rendering identical layer positions (`F-DSN-CANVAS-002-C-001`).
- **Root Cause Hypothesis:** `ParallaxLayerElement.draw_game_pane()` (`src/pacdesigner/canvaspane/elements/parallax_layer_element.py`) passes game-space `y_pos` directly to `QPainter.drawPixmap(QRectF(x_pos, y_pos, scaled_w, scaled_h), ...)` without converting from bottom-left game coordinates to top-left Qt coordinates via `project_bottom_left_to_top_left()`. Because `QPainter` has a top-left Y-down origin, every vertical offset and vertical camera parallax shift is rendered inverted relative to Arcade's `arcade.rect.LBWH(offset_x, offset_y, draw_w, draw_h)`.

- **Data Model Changes:** None.
- **Interface & API Changes:** None. `ParallaxLayerElement` public methods and `compute_world_origin()` return signature/semantics remain unchanged.
- **Design Decisions & Patterns:**
  - **Canonical Layout Projection (`DES-ARC-004` / `CDE-QT6-009`):** Import and call `project_bottom_left_to_top_left(x=x_pos, y=y_pos, width=scaled_w, height=scaled_h, scene_height=self._world_height)` inside `ParallaxLayerElement.draw_game_pane()` for each tiled `(x_pos, y_pos)` rect before constructing `QRectF(canvas_x, canvas_y, canvas_w, canvas_h)`.
  - **Game-Space Tiling Preservation:** Keep `compute_world_origin()` and `_tile_positions()` operating in bottom-left game space `[0, world_height)` so tiling math stays coordinate-system-agnostic, then project each resulting tile rectangle to top-left Qt coordinates at draw time.
  - **Scope Boundary:** Runtime `repeat_y` tiling in `ParallaxSceneryRenderer` is explicitly out of scope for this bugfix task (tracked separately if needed).
  - **PySide6 Whitelist Check (`P-CDE-PYT-007`):** Reuses existing `QRectF(...)` and `painter.drawPixmap(...)` calls; no new C++ Qt whitelist entries in `pyproject.toml` are needed.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Unit Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py`
    - Details: Add focused unit tests asserting `project_bottom_left_to_top_left` Y-inversion parity for positive `offset_y` (`+30` -> Qt `y = -30`), negative `offset_y` (`-50` -> Qt `y = +50`), non-zero `camera_y` with `scroll_factor_y < 1.0`, and `repeat_y=True` tiling. Confirm the new tests fail against the unfixed implementation.
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py -v` (expected RED on new cases) -> `git commit`
  - [x] **WP2: Fix Y-Axis Projection in `ParallaxLayerElement` & Align `room_wild_west.yaml`**
    - Source: `src/pacdesigner/canvaspane/elements/parallax_layer_element.py`
    - Assets: `demo_game/assets/data/scenes/room_wild_west.yaml`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py`
    - Details: Import `project_bottom_left_to_top_left` from `pacframework.rendering.layout` and project each tile `(x_pos, y_pos, scaled_w, scaled_h)` against `scene_height=self._world_height` inside `draw_game_pane()`. Update `demo_game/assets/data/scenes/room_wild_west.yaml` layer `offset_y` values (`layer_1: -50 -> 50`, `layer_2: 8 -> -8`, `layer_3: 30 -> -30`).
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py -v` (all GREEN) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only subagent audit against `TASK-311` ACs, `F-DSN-CANVAS-002-C-001`, and `DES-ARC-004` + `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/elements/parallax_layer_element.py` | Source | 163 | ~+10 | Keep (green zone <= 500 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py` | Test | 101 | ~+65 | Keep (green zone <= 500 LOC) |
- **ADR Reference:** None required (enforces existing `DES-ARC-004` and `F-DSN-CANVAS-002-C-001`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: `pacdesigner.canvaspane.elements`**
  - [MODIFY] [parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/parallax_layer_element.py) — Projected tiled parallax rectangles through `pacframework.rendering.layout.project_bottom_left_to_top_left` inside `draw_game_pane()`.
- [x] **Component: `demo_game` Scene Assets**
  - [MODIFY] [room_wild_west.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_wild_west.yaml) — Aligned layer `offset_y` values to canonical Y-up coordinates (`layer_1: 50`, `layer_2: -8`, `layer_3: -30`).

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py) — Added 4 reproduction/regression cases covering positive/negative `offset_y`, vertical camera parallax shift, and `repeat_y=True` tiling projection.

### 3. Execution Log / Notes
- **WP1 Completed:** Added 4 failing reproduction tests in `test_parallax_layer_element.py`; verified exact Y-axis inversion failure (`4 failed, 3 passed`: `30.0 != -30.0`, `-50.0 != 50.0`, `70.0 != -70.0`, `[-330.0, 30.0] != [330.0, -30.0]`).
- **WP2 Completed:** Applied `project_bottom_left_to_top_left` projection in `ParallaxLayerElement.draw_game_pane()` and updated `room_wild_west.yaml` `offset_y` values (`50`, `-8`, `-30`). Verified targeted unit tests (`7 passed` in `0.93s`) and `run_qa.py --preflight` (`8/8 PASS`).
- **WP3 Independent Audit:** Read-only `research` subagent (`Compliance Audit Reviewer`, `0dc08922-707e-42fc-9e88-275121e58e1b`) returned **PASS (Zero Defects)** across all 6 ACs, `project_bottom_left_to_top_left` contract parity (`F-DSN-CANVAS-002-C-001`, `DES-ARC-004`), `repeat_y=True` tiling continuity, `room_wild_west.yaml` Y-up alignment, and unit test strictness.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `ParallaxLayerElement` suite -> `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py -v` (`7 passed`)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (`15/15 PASS`)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (86.83s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.33s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (42.50s)
  [PASS]  ASE Static Compliance Check (41.08s)
  [PASS]  Pytest Functional (Framework) (55.38s)
  [PASS]  Pytest E2E (Scene Designer) (16.16s)
  [PASS]  Pytest E2E (Framework) (12.24s)
  [PASS]  Pytest Tools (45.74s)
  [PASS]  Pytest Repository Scripts (16.28s)
  [PASS]  Pytest Agent Skills (48.76s)
  [PASS]  Ruff Format Check (Demo Game) (0.27s)
  [PASS]  Ruff Lint Check (Demo Game) (0.29s)
  [PASS]  Pyright Type Check (Demo Game) (6.89s)
  [PASS]  Pytest Functional (Demo Game) (17.38s)
  [PASS]  Pytest Compliance (Demo Game) (13.17s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 9 user turns / 59 agent steps
- **Phases (Tools & Turns):** Prep: 66 tools (7 user turns) | Impl: 36 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 7 calls (before first code edit) | Prep Orient: 66 calls
- **Total Tool Invocations:** 102
- **Top Tools:** `read_file`: 27 (26.5%), `call_mcp_tool`: 26 (25.5%), `run_command`: 19 (18.6%), `edit_file`: 13 (12.7%), `update_focus`: 11 (10.8%)
- **Code Churn:** +77 / -42 lines (Net: +35, Total: 119 across 5 files)
- **Read-to-Write Ratio:** 14.00 | **AST-to-View Ratio:** 0.96 | **Targeted Inspection Ratio:** 1.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-311-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

