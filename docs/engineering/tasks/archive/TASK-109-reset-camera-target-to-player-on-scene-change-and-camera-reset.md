---
id: TASK-109
title: Reset Camera Target to Player on Scene Change and Camera Reset
type: task
status: in_progress
task_type: BUG_FIX
description: Ensure the CameraController tracking target resets to the player during scene transitions and upon camera_reset cutscene steps/Ink events so wide-scrolling scenes track the player correctly after interactions.
tags: [task, bug-fix, camera, cutscenes, gameplay-view, scene-transition]
conversation_id: "fb2610b6-e763-4dc9-9d62-6bb6fa89d267"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-109: Reset Camera Target to Player on Scene Change and Camera Reset

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `fb2610b6-e763-4dc9-9d62-6bb6fa89d267`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-109-logs.zip](./TASK-109-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When interacting with entities that trigger camera zoom (e.g. talking to the old man in `room_street`), the `camera_zoom` cutscene step redirects the camera's tracking target to the NPC. When the cutscene completes with `camera_reset`, the zoom factor resets to 1.0, but the target remains locked onto the NPC. Furthermore, transitioning to another scene (`change_scene`) sets new bounds and snaps the camera, but does not rebind `camera_controller.set_target(target=self.player)`. Consequently, when navigating to wide-scrolling scenes (like `room_wide_street`), the camera fails to follow the player when moving rightwards.

The solution is:
1. Re-bind the camera tracking target to `self.player` during every `change_scene()` in `PACGameplayView`.
2. Ensure cutscene `camera_reset` steps re-bind tracking target back to player if no other target is specified, or re-acquire the player from the cutscene context.
3. Ensure Ink `CAMERA_RESET` events reset the camera tracking target to player context.

### 2. Functional & Technical Acceptance Criteria
- [x] **Scene Transition Target Rebinding:** `PACGameplayView.change_scene` rebinds `self.camera_controller.set_target(target=self.player)`.
- [x] **Cutscene Camera Reset Target Rebinding:** `handle_camera_reset` in `cutscene_handlers.py` resets tracking target to the player if context provides one.
- [x] **Ink Event Camera Reset:** `_handle_camera_reset` in `ink_event.py` resets tracking target to `context.player` if available.
- [x] **Zero Regressions & Full Coverage:** All existing camera and cutscene tests pass, regression unit tests verify camera target resetting, and `poetry run python run_qa.py` passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **`PACGameplayView.change_scene`**:
  After bounds setting and snapping to `self.player.position`, call `self.camera_controller.set_target(target=self.player)`.
- **`CutsceneContext` & `handle_camera_reset`**:
  In `handle_camera_reset`, if `camera` resolver is present and `context.entity_resolver.get_entity(entity_id="player")` exists, call `camera.set_target(target=player_ent)`.
- **`ink_event._handle_camera_reset`**:
  If `hasattr(context, "player") and context.player` and `hasattr(context, "camera_controller")`, call `context.camera_controller.set_target(target=context.player)`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **pacframework.presentation.views.gameplay_view**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
- [x] **pacframework.core.registries.cutscene_handlers**
  - [MODIFY] [cutscene_handlers.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/cutscene_handlers.py)
- [x] **pacframework.core.registries.ink_event**
  - [MODIFY] [ink_event.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/ink_event.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Functional & Integration Tests**
  - [MODIFY] [test_camera_zoom_effects.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_zoom_effects.py)
  - [MODIFY] [test_gameplay_loop.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/game/views/test_gameplay_loop.py)

### 3. Execution Log / Notes
- Rebound `self.camera_controller.set_target(target=self.player)` in `PACGameplayView.change_scene` right after bounds and snap update.
- Updated `handle_camera_reset` in `cutscene_handlers.py` to resolve entity `player` and reset camera target.
- Updated `_handle_camera_reset` in `ink_event.py` to rebind `context.player` target if present.
- Updated `test_camera_zoom_effects.py` to verify target restoration to player upon `camera_reset` and Ink `CAMERA_RESET`.
- Added integration test `test_scene_transition_rebinds_camera_target_to_player` in `test_gameplay_loop.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/functional/` -> PASSED
- [x] **Static Code Analysis (Linting/Formatting/Typecheck):** `poetry run python run_qa.py` -> PASSED

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (>= 90%).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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

## IV. Post-Implementation & Archiving
- [ ] Finalize task and run archiving scripts upon user review.
