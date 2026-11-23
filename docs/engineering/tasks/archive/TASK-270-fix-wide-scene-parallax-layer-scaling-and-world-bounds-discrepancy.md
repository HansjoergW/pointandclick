---
id: TASK-270
title: Fix Wide-Scene Parallax Layer Scaling and World Bounds Discrepancy
type: task
status: validating
task_type: BUG_FIX
description: "Task TASK-270: Fix Wide-Scene Parallax Layer Scaling and World Bounds Discrepancy."
tags: [task, bug_fix]
---

# TASK-270: Fix Wide-Scene Parallax Layer Scaling and World Bounds Discrepancy

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [game_config.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/config/game_config.yaml) (`640x360` virtual resolution)
  - Bug Report: User-reported wide-scene framing discrepancy (`room_wide_street` shows full height in `pacdesigner`, only bottom half in Game / RunDebug)
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `325f590c-2575-4eaa-9f1e-ec35e63289d6`
  - **Implementation Conversation ID:** `325f590c-2575-4eaa-9f1e-ec35e63289d6`
  - **Retrospective Conversation ID:** `325f590c-2575-4eaa-9f1e-ec35e63289d6`
  - **Design & Thought Log:** [TASK-270-thoughts.md](../../../scratch/TASK-270-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-270-preparation-logs.zip](./TASK-270-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-270-logs.zip](./TASK-270-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-270-retro-logs.zip](./TASK-270-retro-logs.zip) (Optional)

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
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Resolve the visual framing discrepancy for wide parallax scenes (`room_wide_street`) between `pacdesigner` and the runtime game / RunDebug preview, where the game only displays the bottom half of the scene. Update both `ParallaxSceneryRenderer` (`pacframework`) and `ParallaxLayerElement` (`pacdesigner`) to scale parallax layers proportionally to `world_bounds.height` (fallback: `viewport_height`), and align `demo_game/assets/data/scenes/room_wide_street.yaml` to `world_bounds: 1920 x 360` matching the `640 x 360` virtual resolution.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Framework Parallax Proportional Scaling):** `ParallaxSceneryRenderer.draw_layers` scales parallax layer textures proportionally so their rendered height matches `world_bounds.height` (or `viewport_height` if `world_bounds` is absent), preserving aspect ratio (`scaled_w = tex_w * (target_h / tex_h)`) for both tiled (`repeat_x=True`) and non-tiled layers.
- [x] **AC-2 (Designer Parallax Proportional Scaling):** `ParallaxLayerElement.draw_game_pane` scales parallax layer pixmaps proportionally to `world_height`, preserving aspect ratio and tiling with scaled dimensions so `pacdesigner` matches runtime framing 1:1.
- [x] **AC-3 (`room_wide_street.yaml` Alignment):** `demo_game/assets/data/scenes/room_wide_street.yaml` defines `world_bounds: { width: 1920, height: 360 }`, scales walkbox, spawn/entrance, hotspots, drawings, and audio emitters proportionally into `[0..1920] x [0..360]`, and ensures `layer_buildings_mid` (`scroll_factor_x: 0.5`) covers the full horizontal scroll range without gaps.
- [x] **AC-4 (Zero Regression & QA Gate):** Reproduction tests fail before the fix and pass after; `room_wide_street.yaml` validates cleanly against `data/schemas/scene.schema.json`; `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Bug Reproduction & Root Cause
- **Observed Behavior:** In `pacdesigner`, `room_wide_street` displays the full vertical scene (sky, mountains, buildings, promenade). When launched in the game or RunDebug preview, only the bottom half (`y in [0, 360]`) is visible and the scene appears zoomed in 2×.
- **Expected Behavior:** A horizontal-scrolling wide scene (`room_wide_street`) displays the full vertical framing from sky to promenade identically in `pacdesigner`, RunDebug preview, and direct game launch.
- **Root Cause Hypothesis:** `game_config.yaml` defines virtual resolution `640 x 360`, whereas `room_wide_street.yaml` specifies `world_bounds: 3840 x 720` with `720px`-tall parallax PNGs (`1280x720`, `2560x720`, `3840x720`). At runtime, the `640 x 360` camera clamps to the bottom half (`y in [0, 360]`) around the player at `y=60`, and `ParallaxSceneryRenderer.draw_layers` draws non-1:1 parallax textures at raw pixel dimensions (`720` tall) instead of scaling proportionally to `world_bounds.height` (unlike `background_image`).

- **Data Model Changes:** Update `demo_game/assets/data/scenes/room_wide_street.yaml` (`world_bounds: 1920 x 360`, scaled coordinates, `layer_buildings_mid.scroll_factor_x: 0.5`). No schema changes required.
- **Interface & API Changes:** None. Internal rendering calculations updated in `ParallaxSceneryRenderer.draw_layers` (with private helper `_compute_layer_draw_size`) and `ParallaxLayerElement.draw_game_pane` (with private helper `_compute_scaled_size`).
- **Design Decisions & Patterns:**
  - Proportional height scaling: `target_h = float(world_bounds.height)` (or `viewport_height` when `world_bounds` is `None`); `scale = target_h / base_h`; `scaled_w = base_w * scale`, `scaled_h = target_h`.
  - Existing full-world fit rule in `ParallaxSceneryRenderer` (`scroll_factor == (1.0, 1.0)`, `offset == (0, 0)`, `world_bounds` present) remains intact so `1:1` ground layers always match `world_bounds.width x world_bounds.height`.
  - Both `ParallaxSceneryRenderer` and `ParallaxLayerElement` share identical scaling formulas to guarantee 1:1 visual parity between runtime and `pacdesigner`.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Unit Tests**
    - Source: None
    - Tests:
      - `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py`
    - Gate: Confirm new reproduction tests fail before fix (`poetry run pytest ...`)
  - [x] **WP2: Proportional Parallax Scaling & Wide-Scene Alignment**
    - Source:
      - `src/pacframework/presentation/rendering/parallax_scenery_renderer.py`
      - `src/pacdesigner/canvaspane/elements/parallax_layer_element.py`
      - `demo_game/assets/data/scenes/room_wide_street.yaml`
    - Tests:
      - `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py`
      - `tests/functional/unit/pacframework/presentation/ui/test_scene_section_parallax.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - [x] **WP3: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/presentation/rendering/parallax_scenery_renderer.py` | Source | 209 | +20 | Keep (<= 500 LOC green zone) |
  | `src/pacdesigner/canvaspane/elements/parallax_layer_element.py` | Source | 145 | +15 | Keep (<= 500 LOC green zone) |
  | `demo_game/assets/data/scenes/room_wide_street.yaml` | Data | 140 | 0 | Keep |
  | `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py` | Test | 131 | +55 | Keep (<= 500 LOC green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py` | Test | 0 (NEW) | +95 | Keep (<= 500 LOC green zone) |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Parallax Rendering**
  - [MODIFY] [parallax_scenery_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/rendering/parallax_scenery_renderer.py) — Added `_compute_layer_draw_size()` and scaled tiled & non-tiled parallax layers proportionally to `world_bounds.height` (fallback: `viewport_height`).
- [x] **Component: Scene Designer Parallax Projection**
  - [MODIFY] [parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/parallax_layer_element.py) — Added `_compute_scaled_size()` and scaled pixmap draw & tiling step proportionally to `world_height`.
- [x] **Component: Scene Designer Viewport Synchronization**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py) — Added `viewport_dimensions` property returning the project's virtual camera resolution (`640x360`), distinct from `world_bounds`.
  - [MODIFY] [canvas_pane_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/canvas_pane_widget.py) — Added `refresh_parallax_scrollbars()` facade to recalculate parallax scrollbar ranges when viewport size changes.
  - [MODIFY] [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py) — Added `_sync_game_pane_viewport()` syncing `GamePane` clipping viewport and parallax scrollbars on init, `project_root_changed`, and `scene_loaded`.
- [x] **Component: Framework Preview Camera Initialization**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py) — Re-bind `viewport_coordinator.window` and call `setup_cameras()` in `PACGameplayView.setup()` when the view was constructed before `arcade.Window` (fixing missing `world_camera` and inverted parallax scrolling in RunDebug preview).
- [x] **Component: Demo Game Wide Scene**
  - [MODIFY] [room_wide_street.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/scenes/room_wide_street.yaml) — Aligned `world_bounds` to `1920 x 360`, proportionally adjusted scene coordinates, and set `layer_buildings_mid.scroll_factor_x: 0.5`.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_parallax_scenery_renderer.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py) — Added proportional scaling reproduction tests for non-repeating and repeating parallax layers.
  - [NEW] [test_parallax_layer_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_parallax_layer_element.py) — Added proportional scaling, tiling, and protocol unit tests for `ParallaxLayerElement`.
  - [MODIFY] [test_document_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_document_context.py) — Added `test_viewport_dimensions_remains_virtual_resolution_with_world_bounds`.
  - [MODIFY] [test_main_window.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_main_window.py) — Added `test_main_window_syncs_game_pane_viewport_to_project_resolution`.
  - [MODIFY] [test_preview_bootstrap.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/test_preview_bootstrap.py) — Added `test_preview_window_initializes_world_camera_for_scrolling`.

### 3. Execution Log / Notes
- **WP1:** Authored 4 failing reproduction unit tests (2 in `test_parallax_scenery_renderer.py`, 2 in `test_parallax_layer_element.py`) plus 1 protocol test. Confirmed all 4 reproduction tests fail against unscaled `720px` drawing before fix (`4 failed, 5 passed`).
- **WP2:** Implemented proportional height scaling in `ParallaxSceneryRenderer` and `ParallaxLayerElement` and aligned `room_wide_street.yaml` to `1920 x 360`. All 14 targeted parallax unit tests passed (`14 passed in 1.71s`).
- **WP3:** Synchronized docstring audit cache (`docs/engineering/compliance/docstring_audit_cache.json`) via `scripts/audit_docstrings.py --update`. Full `poetry run python run_qa.py` suite passed 15/15 checks (126.47s).
- **Post-Review Fix (GamePane Viewport Sync):** Synced `GamePane` clipping viewport and `CanvasPaneWidget` parallax scrollbars to `DocumentContext.viewport_dimensions` (`640x360` from `game_config.yaml`) instead of staying at `GamePane.DEFAULT_VIEWPORT_WIDTH/HEIGHT` (`1280x720`). Verified with 23/23 targeted tests (`test_document_context.py`, `test_main_window.py`) and updated docstring audit cache.
- **Post-Review Fix (Preview World Camera Sync):** Fixed `PACGameplayView.setup()` to bind `viewport_coordinator.window` and initialize `world_camera`/`gui_camera` when `PACGameplayView` is instantiated prior to `arcade.Window` (as in `launch_preview_window`), restoring horizontal camera scrolling and parallax direction in RunDebug preview.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted parallax suites (`14 passed in 1.71s`) + full suite via `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (126.47s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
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
- **User Turns / Agent Steps:** 12 user turns / 102 agent steps
- **Phases (Tools & Turns):** Prep: 76 tools (4 user turns) | Impl: 139 tools (8 user turns)
- **Orientation Overhead:** Impl Orient: 11 calls (before first code edit) | Prep Orient: 76 calls
- **Total Tool Invocations:** 215
- **Top Tools:** `run_command`: 109 (50.7%), `edit_file`: 41 (19.1%), `read_file`: 40 (18.6%), `update_focus`: 19 (8.8%), `update_steps`: 5 (2.3%)
- **Code Churn:** +692 / -412 lines (Net: +280, Total: 1104 across 15 files)
- **Read-to-Write Ratio:** 1.80 | **AST-to-View Ratio:** 1.20 | **Targeted Inspection Ratio:** 1.23

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (40 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Audited against `docs/engineering/lessons_learned.md` (zero recurring operational pitfalls triggered).
- Architectural takeaway: Views or panes constructed prior to their host window or project config load (`PACGameplayView`, `GamePane`) must explicitly synchronize viewport/camera state on attach/load rather than relying solely on `__init__` defaults.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-270-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

