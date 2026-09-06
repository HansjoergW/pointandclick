---
id: TASK-094
title: Fix Pathfinding Degenerate Target Navigation, Ink Dialog Event Sequence, and Post-Dialog Scene Transitions
type: task
status: COMPLETED
task_type: BUG_FIX
description: Fix pathfinding bug where start == target routes to walkbox origin (40, 30), fix mouse click coordinate routing for inventory/menu UI overlays, add comprehensive movement logging, and defer disruptive narrative events like scene transitions until associated dialogue has been dismissed.
tags: [task, pathfinding, nav-nodes, ink, dialog, cutscene, scene-transition, gameplay-view, ui-coords, movement-logging]
conversation_id: "ac96099c-864d-480f-845c-21d58f394fed"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-094: Fix Pathfinding Degenerate Target Navigation, Ink Dialog Event Sequence, and Post-Dialog Scene Transitions

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ac96099c-864d-480f-845c-21d58f394fed`
  - **Design & Thought Log:** [TASK-094-thoughts.md](../../../scratch/TASK-094-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-094-logs.zip](./TASK-094-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fix three interacting bugs that disrupted hotspot interactions, character movement, and scene transitions:

1. **Pathfinding Degenerate Start==Target Bug (Root Cause of Player Walking to (40, 30)):**
   - When the player character already stands at the clamped destination coordinate of a hotspot (e.g. `start = (472, 80)` and hotspot `walk_to = (472, 120)` which clamps to `(472, 80)`), `find_path()` generates nodes with `start` and `end` identical.
   - Because `_generate_nav_nodes()` deduplicates identical nodes, `end` (Index 1) is removed from the front of the list. As a result, index 1 becomes the first walkbox corner node: `(40, 30)` (bottom-left walkbox / alley exit).
   - A* search then incorrectly calculates a 2.7-second path from `(472, 80)` to `(40, 30)`, making the character walk all the way to the bottom-left corner before firing `on_arrival`.
   - **Fix:** In `find_path()`, if `math.hypot(start.x - target.x, start.y - target.y) < 1.0` or `start == target`, immediately return `[start]` without constructing the graph or running A*. Also fix `_generate_nav_nodes` and `_astar_search` to handle `start_idx == end_idx` gracefully.

2. **Movement Destination & Arrival Logging:**
   - Add explicit log statements in `DestinationMovementController` and `PlayerCharacterEntity` when setting destinations, following waypoints, and reaching final targets.

3. **Deferred Narrative Events on Active Dialog:**
   - When an Ink narrative knot triggers both a dialogue line (e.g. *"The lock clicks loudly..."*) and a scene transition (`# EVENT: CHANGE_SCENE(...)`), ensure the scene transition only triggers after the dialogue has been dismissed by the player (`on_advance`), keeping narrative pacing clean.

4. **GUI vs. World Click Isolation:**
   - In `PACGameplayView.on_mouse_press()`, clicks on UI overlays (inventory bar and menu bar) must be checked against virtual GUI coordinates (`gui_y`) instead of world coordinates (`virt_y`) to prevent GUI clicks from leaking through into the scene.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Pathfinding Start == Target Guard:**
  - `find_path(start, end)` when `start` equals clamped `target` (e.g. `(472, 80)` to `(472, 80)`) returns `[start]` immediately.
  - Clicking a hotspot when already standing at its `walk_to` position triggers `on_arrival` immediately without any movement.
- [ ] **Movement Logging:**
  - `DestinationMovementController.set_destination()` logs starting position, target, and resolved waypoints (`logger.info("Destination set for %s: start=(%s, %s) target=(%s, %s) waypoints=%s", ...)`).
  - `DestinationMovementController.update()` logs arrival when reaching the final waypoint (`logger.info("Destination reached for %s at position: (%s, %s)", ...)`).
- [ ] **GUI vs. World Click Isolation:**
  - `PACGameplayView.on_mouse_press()` unprojects coordinates into both `world_x, world_y` (via `screen_to_world`) and `gui_x, gui_y` (via `screen_to_gui`).
  - Top menu bar and bottom inventory bar collision checks use `gui_y` and `gui_x` to prevent GUI clicks from leaking into the scene.
- [ ] **Deferred Scene Transition upon Dialog:**
  - In `PACGameplayView._evaluate_ink_dialog()`, `CHANGE_SCENE` is deferred to `dialog_ui.show_dialog(..., on_advance=...)` if dialogue text is displayed.
  - If no dialogue text is displayed, `CHANGE_SCENE` executes immediately.
- [ ] **Player State Reset on Scene Transition:**
  - `change_scene()` clears active waypoints and `on_arrival` callbacks so the player starts idle at the new scene entrance.
- [ ] **Automated Headless Testing:**
  - Unit/Functional tests in `tests/functional/core/navigation/test_pathfinding_edge_cases.py` and `tests/functional/presentation/test_dialog_event_pacing.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pathfinding (`src/pacframework/core/navigation/pathfinding.py`):**
  - Add early return `if math.hypot(p_start[0] - p_end[0], p_start[1] - p_end[1]) < 0.5: return [start]` in `find_path()`.
  - In `_generate_nav_nodes`, ensure `start` and `end` indices are preserved or correctly mapped if deduplication occurs.
- **Click Routing in `PACGameplayView.on_mouse_press`:**
  - Obtain `gui_x, gui_y = self.screen_to_gui(screen_x=x, screen_y=y)`
  - Obtain `world_x, world_y = self.screen_to_world(screen_x=x, screen_y=y)`
  - Check `dialog_ui`, `menu_ui`, `inventory_ui` using `gui_x, gui_y`.
  - Pass `world_x, world_y` to `scene_section.on_mouse_press()`.
- **Dialog Event Handling in `PACGameplayView`:**
  - Separate events produced by `InkRunner.evaluate_knot()` into:
    - *Immediate events*: `ADD_ITEM`, `PLAY_SOUND`, `PLAY_SFX`, `PLAY_MUSIC`, `PLAY_UI`, `PLAY_JINGLE`.
    - *Deferred post-dialog events*: `CHANGE_SCENE`.
  - If `text_output` is non-empty, pass a deferred executor closure to `dialog_ui.show_dialog(text=..., speaker=..., on_advance=deferred_callback)`.
  - If `text_output` is empty/whitespace, execute all events immediately.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Navigation Controller & Pathfinding**
  - [MODIFY] `src/pacframework/core/navigation/controllers/destination.py` (Added movement destination & arrival logging)
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py` (Added start==target guard, deduplication safety, and refactored LOS helpers)
- [x] **Component: Presentation & UI Protocols**
  - [MODIFY] `src/pacframework/presentation/ui/protocols.py` (Added `on_advance` callback parameter to `DialogUIProtocol.show_dialog`)
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py` (GUI vs World click separation, deferred CHANGE_SCENE on dialog, reset player waypoints on scene change)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Functional Tests**
  - [NEW] `tests/functional/core/navigation/test_pathfinding_edge_cases.py`
  - [NEW] `tests/functional/presentation/test_dialog_event_pacing.py`

### 3. Execution Log / Notes
- Identified root cause in `_generate_nav_nodes` where identical start & target caused node deduplication to map end_idx to index 1 (which was the bottom-left walkbox corner `(40, 30)`).
- Added fast-path exit in `find_path` when `math.hypot(start - target) < 0.5`.
- Refactored `_is_line_of_sight_clear` to isolate walkbox & obstacle checks into small helper functions, satisfying cyclomatic complexity limits.
- Updated `PACGameplayView.on_mouse_press` to check inventory and menu bars using GUI virtual coordinates (`gui_x, gui_y`).
- Added `on_advance` deferred execution in `PACGameplayView._evaluate_ink_dialog` for scene change events so dialog text is dismissed prior to scene load.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/core/navigation/ tests/functional/presentation/` (PASSED)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets framework threshold (92.51% > 90% target).
- [x] Pyright type checking 100% clean (0 errors).
- [x] Ruff format & lint 100% clean.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework) - 279 passed
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game) - 7 passed
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%): 92.51%
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-094-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
