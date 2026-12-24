---
id: TASK-321
title: Persist and Restore Parallax Scrollbar Camera Offset in Scene Settings
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-321: Persist and Restore Parallax Scrollbar Camera Offset in Scene Settings."
tags: [task, bug_fix]
---

# TASK-321: Persist and Restore Parallax Scrollbar Camera Offset in Scene Settings

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Specifications: [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md), [DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md)
  - Reported Reproduction Scene: [room_wild_west.yaml](../../../../demo_game/assets/data/scenes/room_wild_west.yaml)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `9b989458-6509-4696-a388-7b9907fca21b`
  - **Implementation Conversation ID:** `9b989458-6509-4696-a388-7b9907fca21b`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-321-thoughts.md](../../../scratch/TASK-321-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-321-preparation-logs.zip](./TASK-321-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-321-logs.zip](./TASK-321-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-321-retro-logs.zip](./TASK-321-retro-logs.zip) (Optional)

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
Fix a PACDesigner canvas rendering bug where wide parallax-scrolling scenes (e.g., `room_wild_west.yaml`, `1500x360` with `640x360` viewport) appear completely black on `GamePane` after reopening or switching scenes while `Walkbox` guides remain visible on `GuidePane`/`EditorPane`. Persist and restore the parallax scrollbar / `GamePane` virtual camera offset alongside `pan_offset` and `zoom` in `.pac/scenes/<scene_id>.json` so the restored viewport window and `GamePane` clipping rectangle always remain synchronized.

### 2. Functional & Technical Acceptance Criteria
- [x] Closing or switching away from a wide parallax scene (e.g. `room_wild_west.yaml`, `1500x360` with `640x360` viewport) after scrubbing the parallax scrollbar persists `camera_x` and `camera_y` alongside `center_x`, `center_y`, and `zoom` in `.pac/scenes/<scene_id>.json`.
- [x] Reopening or switching back to that scene restores both the canvas pan/zoom and the parallax scrollbar / `GamePane` virtual camera offset (`camera_x`, `camera_y`) without double-shifting `_pan_offset` when `Pin GamePane` is enabled, so `GamePane` renders visible scene art inside the viewport.
- [x] Switching from a scrolled wide parallax scene to a different scene without saved settings resets the parallax scrollbars and `GamePane` camera offset to `(0.0, 0.0)` without leaking the previous scene's scroll position or corrupting `_pan_offset`.
- [x] Opening a scene whose existing pre-fix `.pac/scenes/<scene_id>.json` lacks `camera_x`/`camera_y` (or stores a stale `pan_offset` that has zero overlap with the restored `GamePane` viewport rectangle) automatically recovers by falling back to `zoom_to_fit()` instead of rendering a black canvas.
- [x] All unit tests, compliance checks, Pyright type checks, and Ruff checks pass via `poetry run python run_qa.py` with >=90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Bug Reproduction & Root Cause
- **Observed Behavior:** Opening `demo_game/assets/data/scenes/room_wild_west.yaml` in PACDesigner renders a completely black (`#141414`) `GamePane` canvas while the `Walkbox` polygon remains visible on `EditorPane`/`GuidePane`. All other scenes (`room_street`, `room_alley`, `room_inside`) render normally, and checking out an older git commit does not resolve the issue.
- **Expected Behavior:** Reopening or switching back to a wide parallax scene restores both the canvas viewport pan/zoom and the parallax scrollbar (`GamePane` virtual camera offset) consistently so `GamePane` renders visible scene art inside the viewport.
- **Verified Root Cause Analysis:**
  1. `room_wild_west.yaml` defines `world_bounds: 1500 x 360` with a `640 x 360` gameplay viewport (horizontal parallax scrolling).
  2. When scrubbing the horizontal parallax scrollbar right with `Pin GamePane` enabled (`canvas/pin_game_pane = true` in `QSettings`), `CanvasPaneWidget._on_parallax_scroll_changed()` shifts `_pan_offset.x` by `-dx * _zoom` to keep the clipped `GamePane` stationary on screen (in the reported workspace, `demo_game/.pac/scenes/room_wild_west.json` recorded `center_x = -1580.84`, `center_y = 254.90`, `zoom = 1.92`, positioning the visible canvas at world `X ≈ 823..1080`).
  3. `WorkspaceCoordinator.persist_current_scene_settings()` persists `pan_offset` and `zoom` into `CameraConfigModel`, **but omits the parallax scrollbar / `GamePane` virtual camera offset (`camera_x`, `camera_y`)**.
  4. On reload, `WorkspaceCoordinator.restore_current_scene_settings()` restores `pan_offset = (-1580.84, 254.90)` and `zoom = 1.92`, while the parallax scrollbar resets to `0` (`GamePane.camera_x = 0.0`). `GamePane.draw()` clips all rendering to `QRectF(0, 0, 640, 360)`. Because `[823..1080]` has zero overlap with `[0..640]`, `GamePane` is completely clipped out and only the dark canvas frame (`QColor(20, 20, 20)`) is drawn.
  5. `GuidePane` and `EditorPane` are not clipped to `GamePane`'s viewport rect, so the `Walkbox` remains visible. Narrow scenes (`640 x 360`) have no horizontal parallax scroll offset, so their restored `pan_offset` stays within `[0..640]`. Checking out an older git commit did not fix the issue because `demo_game/.pac/` is git-ignored and persisted `room_wild_west.json` across checkouts.
  6. Additionally, `CanvasPaneWidget._on_scene_loaded()` updates scrollbar ranges without resetting scrollbar values to `0` (with signals blocked), which can leak a previous scene's parallax offset or trigger `valueChanged` pan compensation during scene switches.

- **Data Model Changes:**
  - `CameraConfigModel` (`src/pacdesigner/state/workspace_models.py`): add `camera_x: float = 0.0` and `camera_y: float = 0.0`. `to_dict()` serializes them via `asdict(self)`; `from_dict()` reads them with `0.0` defaults when absent (preserving compatibility with existing `.pac/scenes/<scene_id>.json` files).
- **Interface & API Changes:**
  - `CanvasPaneWidget` (`src/pacdesigner/canvaspane/canvas_pane_widget.py`):
    - Add `@property def camera_offset(self) -> Point`: returns `self._last_camera_offset`.
    - Extend `def set_viewport_state(self, *, zoom: float, pan_offset: QPointF, camera_offset: Point | None = None) -> None`: sets `_zoom` and `_pan_offset`, and when `camera_offset is not None`, applies it via `_apply_camera_offset(offset=camera_offset)` (clamping to scrollbar ranges, updating `_h_scrollbar`/`_v_scrollbar` with `blockSignals(True)` per `P-CDE-QT6-001`, updating `_last_camera_offset`, and calling `self._pane_manager.set_camera_offset(offset=self._last_camera_offset)` without triggering `_on_parallax_scroll_changed` double-shift).
    - Add `def is_game_pane_in_view(self) -> bool`: returns `True` if the widget has zero size or if the world-space `GamePane` viewport rect (`QRectF(camera_x, camera_y, vp_w, vp_h)`) intersects the currently visible world-space widget rect; returns `False` when completely off-screen/clipped out.
    - Add private helper `def _reset_parallax_scrollbars(self) -> None`: resets `_h_scrollbar` and `_v_scrollbar` to `0` with `blockSignals(True)`, resets `_last_camera_offset = Point(x=0.0, y=0.0)`, and syncs `self._pane_manager.set_camera_offset(...)`. Called in `_on_scene_loaded()` before `zoom_to_fit()`.
  - `WorkspaceCoordinator` (`src/pacdesigner/app/workspace_coordinator.py`):
    - `persist_current_scene_settings()`: include `camera_x=self._window.canvas_view.camera_offset.x` and `camera_y=self._window.canvas_view.camera_offset.y` in `CameraConfigModel`.
    - `restore_current_scene_settings()`: pass `camera_offset=Point(x=cfg.camera.camera_x, y=cfg.camera.camera_y)` to `self._window.canvas_view.set_viewport_state(...)`. Immediately after restoring, if `not self._window.canvas_view.is_game_pane_in_view()`, invoke `self._window.canvas_view.zoom_to_fit()` so stale/pre-fix `.pac/scenes/<scene_id>.json` files cannot leave `GamePane` completely off-screen.
- **Design Decisions & Patterns:**
  - **Layer Alignment:** Strictly respects `pacdesigner` layer flow (`designer.state` <- `designer.canvaspane` <- `designer.app`); no `pacframework` changes required.
  - **Signal Lifecycle Safety (`P-CDE-QT6-001`):** Programmatic scrollbar updates during restore and scene reset use `blockSignals(True)` in `try/finally` blocks to guarantee `_on_parallax_scroll_changed()` never double-shifts `_pan_offset`.
  - **Method Decomposition (`CDE-PYT-021`):** Split scrollbar reset (`_reset_parallax_scrollbars`), camera offset application (`_apply_camera_offset`), and visibility overlap check (`is_game_pane_in_view`) into small cohesive helpers on `CanvasPaneWidget`.
  - **PySide6 C++ Whitelist (`P-CDE-PYT-007`):** Only uses existing Qt APIs (`QPointF`, `QRectF`, `blockSignals`, `setValue`, `intersects`) — no new unwhitelisted C++ methods required.
  - **E2E Coverage (`DOC-SPC-006`):** `DSN-CANVAS` (17/17 features, 110/110 constraints) and `DSN-PROJECT-IO` (6/6 features, 22/24 covered, 0 uncovered) have zero uncovered items and zero spec drift (`DOC-SPC-002` clean). Bug fix is fully verifiable via headless unit tests mirroring the three affected modules.
- **Declarative Overrides & Behavior Suppression:** Not applicable (no engine behavior suppression).
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None (reproduction tests must fail before implementation)
    - Tests:
      - `tests/functional/unit/pacdesigner/state/test_workspace_manager.py` (add `CameraConfigModel` `camera_x`/`camera_y` roundtrip and default deserialization test)
      - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` (add tests reproducing: (a) `set_viewport_state` restoring `camera_offset` without double-shifting `_pan_offset` when `pin_game_pane=True`, (b) scene load resetting stale parallax scrollbar offset to `(0, 0)`, (c) `is_game_pane_in_view()` detecting completely clipped-out `GamePane` matching `room_wild_west` coordinates)
      - `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` (add tests reproducing: (a) `persist_current_scene_settings` / `restore_current_scene_settings` roundtripping `camera_x`/`camera_y`, (b) stale/pre-fix config with out-of-view `pan_offset` falling back to `zoom_to_fit()`)
    - Gate: Targeted pytest confirms new reproduction tests fail before fix; `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Implement Parallax Camera Offset Persistence, Restore & Stale-State Guard**
    - Source:
      - `src/pacdesigner/state/workspace_models.py` (`CameraConfigModel`)
      - `src/pacdesigner/canvaspane/canvas_pane_widget.py` (`camera_offset`, `set_viewport_state`, `_apply_camera_offset`, `_reset_parallax_scrollbars`, `is_game_pane_in_view`)
      - `src/pacdesigner/app/workspace_coordinator.py` (`persist_current_scene_settings`, `restore_current_scene_settings`)
    - Tests:
      - `tests/functional/unit/pacdesigner/state/test_workspace_manager.py`
      - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
      - `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`
    - Gate: Targeted pytest passes all reproduction and existing tests + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/workspace_models.py` | Source | 190 | +8 | Keep (Green Zone, ~198 LOC) |
  | `src/pacdesigner/canvaspane/canvas_pane_widget.py` | Source | 356 | +55 | Keep (Green Zone, ~411 LOC) |
  | `src/pacdesigner/app/workspace_coordinator.py` | Source | 314 | +15 | Keep (Green Zone, ~329 LOC) |
  | `tests/functional/unit/pacdesigner/state/test_workspace_manager.py` | Test | 85 | +20 | Keep (Green Zone, ~105 LOC) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` | Test | 256 | +75 | Keep (Green Zone, ~331 LOC) |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 172 | +55 | Keep (Green Zone, ~227 LOC) |
- **ADR Reference:** None required (internal workspace state persistence fix within existing `pacdesigner` architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene Designer Workspace State & Canvas**
  - [MODIFY] [workspace_models.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/workspace_models.py)
  - [MODIFY] [canvas_pane_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/canvas_pane_widget.py)
  - [MODIFY] [workspace_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_workspace_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_workspace_manager.py)
  - [MODIFY] [test_canvas_pane_widget.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py)
  - [MODIFY] [test_workspace_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py)

### 3. Execution Log / Notes
- **WP1:** Added 6 unit reproduction tests across `test_workspace_manager.py`, `test_canvas_pane_widget.py`, and `test_workspace_coordinator.py`. Targeted pytest confirmed all 6 new reproduction tests fail against pre-fix code (6 failed, 18 passed).
- **WP2:** Added `camera_x`/`camera_y` persistence to `CameraConfigModel`, added `camera_offset`, signal-blocked `set_viewport_state(..., camera_offset=...)`, `_reset_parallax_scrollbars()`, and `is_game_pane_in_view()` to `CanvasPaneWidget`, and wired persist/restore + stale-viewport `zoom_to_fit()` fallback in `WorkspaceCoordinator`. Verified `room_wild_west.yaml` renders 570 unique colors (vs 7 black/grey pre-fix) even with the existing stale `.pac/scenes/room_wild_west.json`.
- **WP3:** Executed full QA gate (`poetry run python run_qa.py`): 15/15 checks passed in 94.29s (Ruff, Pyright, ASE Static Compliance, Framework/Designer/Tools/Scripts/Skills/Demo Game Pytest + E2E).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted reproduction & regression suite (`24 passed in 1.82s`) -> `poetry run pytest tests/functional/unit/pacdesigner/state/test_workspace_manager.py tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (15/15 checks PASS in 94.29s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (94.29s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.31s)
  [PASS]  Ruff Lint Check (Framework) (0.31s)
  [PASS]  Pyright Type Check (Framework) (45.97s)
  [PASS]  ASE Static Compliance Check (51.16s)
  [PASS]  Pytest Functional (Framework) (59.69s)
  [PASS]  Pytest E2E (Scene Designer) (17.73s)
  [PASS]  Pytest E2E (Framework) (14.34s)
  [PASS]  Pytest Tools (51.43s)
  [PASS]  Pytest Repository Scripts (14.90s)
  [PASS]  Pytest Agent Skills (50.52s)
  [PASS]  Ruff Format Check (Demo Game) (0.24s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.32s)
  [PASS]  Pytest Functional (Demo Game) (16.19s)
  [PASS]  Pytest Compliance (Demo Game) (12.42s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 9 user turns / 77 agent steps
- **Phases (Tools & Turns):** Prep: 106 tools (7 user turns) | Impl: 65 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 106 calls
- **Total Tool Invocations:** 171
- **Top Tools:** `call_mcp_tool`: 41 (24.0%), `run_command`: 38 (22.2%), `update_focus`: 35 (20.5%), `read_file`: 28 (16.4%), `edit_file`: 22 (12.9%)
- **Code Churn:** +562 / -262 lines (Net: +300, Total: 824 across 8 files)
- **Read-to-Write Ratio:** 1.90 | **AST-to-View Ratio:** 1.46 | **Targeted Inspection Ratio:** 1.50

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (9 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-321` (no recurring active `LL-*` pattern triggered).
- Minor note: Prefer pure-Python AABB boundary comparisons over Qt `QRectF.intersects(...)` C++ bindings to stay naturally compliant with `CDE-PYT-001` without expanding `pyproject.toml` `pyside6_qt` whitelists; always verify `pacframework` model import paths (e.g. `WorldBoundsModel`) via `ast_find_symbol` before authoring test imports.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-321-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

