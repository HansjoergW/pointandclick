---
id: TASK-206
title: "GamePane Presentation and Entity Projection Bugfix"
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-206: Fix visual defects on GamePane (Z=1): scale static images inside drawbox bounds, invert Y coordinates against scene height for stationary and moving entities, support LPC spritesheets in AnimatedDrawing, resolve player preview sprite, and ensure depth-sorting back-to-front rendering."
tags: [task, bug_fix, designer, canvas, game_pane, projection, lpc, pacdesigner]
---

# TASK-206: GamePane Presentation and Entity Projection Bugfix

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Bug Report: User visual audit following TASK-205 with reference screenshot:
    ![GamePane Visual Defects](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/assets/task-206-gamepane-bugs.png)
  - Specification: [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-008`, `F-DSN-CANVAS-001-C-002`)
  - Subsystem Specification: [docs/product/architecture/subsystems/scene_designer_canvas.md](../../../product/architecture/subsystems/scene_designer_canvas.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `4cd82709-c1d0-4ed8-b867-8f11d62b1677`
  - **Implementation Conversation ID:** `4cd82709-c1d0-4ed8-b867-8f11d62b1677`
  - **Retrospective Conversation ID:** `4cd82709-c1d0-4ed8-b867-8f11d62b1677`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-206-logs.zip](./TASK-206-logs.zip)
    - Retrospective Logs: [TASK-206-retro-logs.zip](./TASK-206-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (e.g. `GamePane`, `SceneModel`, `Walkbox`, `Hotspot`, `Perspective Scaling`).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Correct multiple visual presentation defects identified on `GamePane` following the Phase 2 canvas implementation in TASK-205:
1. Static image scenery objects with explicit `drawbox` bounds (such as street lanterns) currently draw at raw unscaled pixmap dimensions centered around the drawbox bottom, instead of fitting into the defined `drawbox` bounding rectangle (`top_right.x - bottom_left.x`, `top_right.y - bottom_left.y`).
2. Stationary animated sprites (e.g. `gem_ring`, `chimney_smoke_1`, `chimney_smoke_2`) and moving animated entities (`old_man`, `rat`, `bat`) omit inverted-Y coordinate translation ($y_{\text{qt}} = H_{\text{scene}} - y_{\text{game}}$) or fail to extract the initial spawn point from movement configurations (`stationary`, `patrol`, `ellipse`), defaulting to $(0, 0)$ or clipping outside the viewport.
3. Animated sprites referencing LPC spritesheet PNGs (such as `old_man/old_man_sheet.png`) fail to load because `AnimatedDrawing` only parses YAML/JSON manifests rather than LPC sheets.
4. Player character preview sprite is missing because `SceneProjectionBuilder._create_player_element` assigns an empty `StaticDrawing()` rather than resolving the game config / player spritesheet.
5. Verify depth-sorting back-to-front rendering order on `GamePane` in inverted Qt canvas space.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Static Image Drawbox Scaling):** If a `StaticImageDrawingModel` specifies a `drawbox`, `StaticDrawing` scales and positions the pixmap to strictly fill the `drawbox` bounding rectangle (`width = top_right.x - bottom_left.x`, `height = top_right.y - bottom_left.y`) in scene coordinates, matching framework `StaticImageRenderer` behavior.
- [ ] **AC2 (Stationary Entity Anchor & Inverted-Y Parity):** Drawings without a `drawbox` (e.g. stationary animated sprites with `movement.position`) compute their initial pivot and ground anchor using the movement configuration position inverted against `scene_height` ($y_{\text{qt}} = H_{\text{scene}} - y_{\text{game}}$).
- [ ] **AC3 (Moving Entity Initial Spawn Extraction):** Moving entities (`patrol`, `ellipse`, etc.) resolve their initial spawn coordinates polymorphically from `movement.get_initial_spawn_position()` and apply inverted-Y coordinate mapping ($y_{\text{qt}} = H_{\text{scene}} - y_{\text{game}}$) for the initial frame preview at rest.
- [ ] **AC4 (LPC Spritesheet Support in AnimatedDrawing):** `AnimatedDrawing` detects whether an image path is a YAML/JSON manifest or an LPC spritesheet PNG. For LPC sheets, it crops Frame 0 of the South/Idle animation (`WALK` row 2 / South, col 0) at standard LPC frame dimensions (64x64) using `QPixmap.copy()`.
- [ ] **AC5 (Player Character Preview Sprite Resolution):** `SceneProjectionBuilder._create_player_element` locates and loads the player character sprite (resolving the LPC spritesheet `assets/sprites/player/player_sheet.png` or config) and projects the player preview at the scene start point converted to inverted Qt coordinates.
- [ ] **AC6 (Depth Sorting Verification):** `GamePane.draw` correctly sorts passive drawables back-to-front according to depth rules: in inverted Qt canvas space, entities with smaller $y_{\text{qt}}$ (higher on canvas, further in the background) render first, and entities with larger $y_{\text{qt}}$ (lower on canvas, closer to camera) render later.
- [ ] **AC7 (Spec Drift Alignment):** Synchronize drifted test markers `F-DSN-CANVAS-001-C-002` in `test_scene_canvas_view.py` and `F-DSN-CANVAS-008` in `test_canvas_pane_widget.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Static Image Drawbox Fitting
- In `src/pacdesigner/canvaspane/drawing/static_drawing.py`:
  - When `drawbox` is provided, expose `drawbox_rect: QRectF | None`.
  - In `compute_ground_position()`, maintain framework parity:
    $x_{\text{game}} = \text{bottom\_left.x} + \text{width} / 2.0$, $y_{\text{game}} = \text{bottom\_left.y}$.
- In `src/pacdesigner/canvaspane/elements/drawable_element.py`:
  - If the attached drawing possesses a `drawbox`, render the pixmap inside the inverted-Y `drawbox` rectangle:
    $qt\_x = \min(BL.x, TR.x)$
    $qt\_y = H_{\text{scene}} - \max(BL.y, TR.y)$
    $qt\_w = |TR.x - BL.x|$
    $qt\_h = |TR.y - BL.y|$
  - For free-standing sprites without a drawbox, scale around `pivot` using `effective_scale` and altitude offsets:
    $\text{dest\_x} = \text{pivot.x} - (\text{scaled\_w} / 2.0)$
    $\text{dest\_y} = \text{pivot.y} - \text{scaled\_h} - (\text{render\_y\_offset} \times \text{scale})$

#### Inverted-Y Coordinates & Movement Spawn Resolution
- In `src/pacdesigner/canvaspane/projection_builder.py`:
  - Retrieve `scene_height = float(target_h)`.
  - For `drawbox` entities:
    $\text{pivot\_x} = \min(BL.x, TR.x) + \text{width} / 2.0$
    $\text{ground\_y\_qt} = \text{scene\_height} - \min(BL.y, TR.y)$
    $\text{pivot} = \text{QPointF}(\text{pivot\_x}, \text{ground\_y\_qt})$
  - For animated sprites with movement configuration:
    - Use `model.movement.get_initial_spawn_position()` or `movement.position`.
    - If no drawbox and movement position exists:
      $\text{spawn\_pos} = \text{model.movement.get_initial_spawn_position()}$
      $\text{pivot\_x} = \text{spawn\_pos.x}$
      $\text{ground\_y\_qt} = \text{scene\_height} - (\text{spawn\_pos.y} + \text{model.ground\_offset})$
      $\text{pivot} = \text{QPointF}(\text{pivot\_x}, \text{ground\_y\_qt})$
  - For player preview:
    $\text{start} = \text{player\_config.start\_point}$
    $\text{player\_pivot} = \text{QPointF}(\text{start.x}, \text{scene\_height} - \text{start.y})$
    - Load player preview using `AnimatedDrawing(manifest_path=resolved_player_sheet_path)`.

#### LPC Spritesheet Support in AnimatedDrawing
- In `src/pacdesigner/canvaspane/drawing/animated_drawing.py`:
  - When `manifest_path` is a PNG file or LPC spritesheet:
    - Load `QPixmap(str(sheet_path))`.
    - Extract South idle frame: row = 10 (LPC WALK South), col = 0, size = 64x64 (or configurable LPC frame size).
    - Cache cropped `QPixmap` as `_frame_cache`.

#### Target Files & Work Packages

- **WP1: Static Drawing Drawbox Scaling & LPC Spritesheet Support**
  - Source: `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `src/pacdesigner/canvaspane/drawing/animated_drawing.py`
  - Tests: `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`, `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP2: Inverted-Y Coordinate Translation & Polymorphic Movement Spawn in ProjectionBuilder**
  - Source: `src/pacdesigner/canvaspane/projection_builder.py`, `src/pacdesigner/canvaspane/elements/drawable_element.py`, `src/pacdesigner/canvaspane/elements/player_element.py`
  - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`, `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP3: GamePane Depth Sorting Parity & Spec Drift Alignment**
  - Source: `src/pacdesigner/canvaspane/panes/game_pane.py`, `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`, `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
  - Tests: `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`, `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
  - Gate: Full QA gate via `poetry run python run_qa.py`

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)

| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/canvaspane/panes/game_pane.py` | Source | 87 | +10 | Keep (<200 LOC) |
| `src/pacdesigner/canvaspane/projection_builder.py` | Source | 203 | +35 | Keep (<250 LOC; decompose helper if approaching 280 LOC) |
| `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 93 | +20 | Keep (<200 LOC) |
| `src/pacdesigner/canvaspane/drawing/animated_drawing.py` | Source | 136 | +30 | Keep (<200 LOC) |
| `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 181 | +25 | Keep (<220 LOC) |
| `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 123 | +10 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py` | Test | 140 | +20 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 155 | +30 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 86 | +25 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py` | Test | 60 | +20 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py` | Test | 61 | +25 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py` | Test | 95 | +30 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 283 | 0 (Hash sync) | Keep (<300 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` | Test | 131 | +5 (Hash sync) | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../../engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: CanvasPane Drawing & Elements**
  - [MODIFY] `src/pacdesigner/canvaspane/protocols.py`
  - [MODIFY] `src/pacdesigner/canvaspane/drawing/static_drawing.py`
  - [MODIFY] `src/pacdesigner/canvaspane/drawing/animated_drawing.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/drawable_element.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/player_element.py`
- [x] **Component: CanvasPane Projection & GamePane**
  - [MODIFY] `src/pacdesigner/canvaspane/projection_builder.py`
  - [MODIFY] `src/pacdesigner/canvaspane/panes/game_pane.py`

#### Test Code Changes
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/panes/test_game_pane.py`

### 3. Execution Log / Notes
- **WP1:** Implemented drawbox scaling on `DrawableElement` (`drawbox_rect`), added LPC spritesheet direct frame extraction in `AnimatedDrawing` (South idle frame at row 10, col 0, 64x64). Added unit tests in `test_static_drawing.py`, `test_animated_drawing.py`, and `test_drawable_element.py`. Committed in `f457dd1`.
- **WP2:** Converted entity coordinates from bottom-left origin game space to top-left inverted-Y Qt canvas space ($y_{\text{qt}} = \text{scene\_height} - y_{\text{game}}$) in `SceneProjectionBuilder`. Added polymorphic movement spawn resolution (`BaseMovementConfig.get_initial_spawn_position()`) for animated sprites without drawbox. Resolved player preview spritesheet and spawn point. Added unit tests in `test_projection_builder.py`. Committed in `47c30c6`.
- **WP3:** Verified GamePane depth sorting back-to-front ordering parity ($y_{\text{qt}}$ ascending, $z\_index$ ascending). Renamed branch to `fix/task-206-gamepane-presentation-and-entity-projection` for compliance rule `DOC-TSK-001-C-01`. Synchronized AST code and test indexes. Executed full QA verification suite. Committed in `101195c`.
- **WP4 (Bugfix Addendum):**
  1. Resolved player & entity perspective scaling: decoupled depth sorting ground Y ($y_{\text{qt}}$) from perspective interpolation ground Y (`scene_ground_y`, un-inverted game coordinate Y) in `DrawableElement` and `PlayerCharacterElement`. Now correctly evaluates `perspective_scaling` against game coordinates.
  2. Resolved aerial entity altitude offset (`Bodenabstand`): passed `model.effective_render_y_offset` in `SceneProjectionBuilder` so movement-defined altitude offsets (e.g. bat ellipse `render_y_offset: 110`) are preserved.
  3. Added regression tests in `test_projection_builder.py` and `test_player_element.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/` (37 passed)
- [x] **Fast Pre-Flight:** `poetry run python run_qa.py --preflight` (Passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (Passed all 14 checks in 131s)

### 2. Compliance Check
- [x] Layer boundaries are respected (`src/pacdesigner` decoupled from game-specific logic).
- [x] Test coverage meets the framework threshold requirements (>90%).
- [x] All modules remain strictly under the 400 LOC ceiling (`CDE-PYT-018` / `CDE-TST-011`).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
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
  All checks passed! (131.78s elapsed)
========================================================================
```



---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 11 user turns / 511 agent steps
- **Phases (Tools & Turns):** Prep: 165 tools (5 user turns) | Impl: 324 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 165 calls
- **Total Tool Invocations:** 489
- **Top Tools:** `view_file`: 247 (50.5%), `run_command`: 167 (34.2%), `replace_file_content`: 27 (5.5%), `list_dir`: 16 (3.3%), `schedule`: 15 (3.1%)
- **Code Churn:** +877 / -572 lines (Net: +305, Total: 1449 across 13 files)
- **Read-to-Write Ratio:** 8.10 | **AST-to-View Ratio:** 0.30 | **Targeted Inspection Ratio:** 0.30

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `drawable_element.py` (39 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py`
  - `projection_builder.py` (29 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py`
  - `player_element.py` (21 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/player_element.py`
  - `animated_drawing.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/animated_drawing.py`
  - `static_drawing.py` (7 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/drawing/static_drawing.py`
  - `game_pane.py` (7 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/panes/game_pane.py`
  - `DSN-CANVAS.md` (7 views): `c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md`
  - `protocols.py` (7 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/protocols.py`
  - `background_element.py` (6 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/background_element.py`
  - `test_projection_builder.py` (6 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (39x on 'drawable_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (29x on 'projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (21x on 'player_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'animated_drawing.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'static_drawing.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'game_pane.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'DSN-CANVAS.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'protocols.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'background_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'test_projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (31 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (7 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (247 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-206-logs.zip` and place it in the same directory.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and zipped logs.
