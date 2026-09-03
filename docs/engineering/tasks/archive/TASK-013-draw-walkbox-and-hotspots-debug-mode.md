---
id: TASK-013
title: Draw Walkbox and Hotspots (Debug Mode)
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement a debug mode toggle key (e.g., `F3` or `D`) in the game window and engine scene manager to visually render walkbox polygon outlines and hotspot polygon outlines. This assists developers with."
tags: [task, feature_implementation, draw, walkbox, hotspots, debug]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-013: Draw Walkbox and Hotspots (Debug Mode)

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-013-logs.zip](./TASK-013-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a debug mode toggle key (e.g., `F3` or `D`) in the game window and engine scene manager to visually render walkbox polygon outlines and hotspot polygon outlines. This assists developers with verifying scene geometry, walkability boundaries, and interaction areas during testing.

### 2. Functional & Technical Acceptance Criteria
- [x] Pressing `F3` or `D` toggles a `debug_mode` boolean state in `GameWindow` and passes/sets it in `SceneManager`.
- [x] When debug mode is enabled, `SceneManager.draw_debug()` or `SceneManager.draw_scene_layers()` draws the outlines of all active scene walkbox polygons (in green/lime).
- [x] When debug mode is enabled, hotspot polygons are rendered with visible outlines (in cyan/red or labeled with hotspot ID/name).
- [x] When debug mode is disabled, debug geometry is not rendered.
- [x] Unit tests cover debug drawing state toggling and rendering logic without errors in headless mode.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (uses existing scene JSON polygon structures).
- **Interface & API Changes:**
  - Add `debug_mode: bool` property/attribute to `SceneManager` (default `False`).
  - Add `draw_debug()` method in `SceneManager` to render polygon outlines via `arcade.draw_polygon_outline()`.
  - Add key handling for `arcade.key.F3` / `arcade.key.D` in `GameWindow.on_key_press()` to toggle `debug_mode`.
- **Design Decisions & Patterns:**
  - Decouple input handling (`GameWindow`) from rendering logic (`SceneManager`).
  - `SceneManager` handles drawing debug primitives directly using Arcade's drawing functions.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Scene Management & Arcade Window**
  - [MODIFY] [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_manager.py)
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Added `self.debug_mode = False` and `draw_debug()` to `SceneManager`.
- Updated `GameWindow.on_draw()` to call `self.scene_manager.draw_debug()` after foreground rendering.
- Handled `F3` and `D` keys in `GameWindow.on_key_press()` to toggle `debug_mode`.
- Added unit tests `test_debug_mode_toggle` and `test_draw_debug` in `test_gameplay.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (Framework does not depend on Game).
- [x] Ruff lint, Ruff format, Pyright, Pytest pass with 90%+ coverage.

### 3. Test & Verification Output
```text
============================== 24 passed in 2.06s ==============================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-013-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-013-draw-walkbox-and-hotspots-debug-mode.md`.
