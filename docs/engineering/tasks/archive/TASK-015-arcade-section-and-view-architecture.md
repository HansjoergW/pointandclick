---
id: TASK-015
title: Refactor Architecture to Arcade View and Section Standard
type: task
status: completed
task_type: REFACTORING
description: "Refactor the game architecture to conform to `ARC-GAM-003` by structuring game states into `arcade.View` (`GameplayView`) and UI components into modular `arcade.Section` objects (`SceneSection`, `Dial."
tags: [task, refactoring, arcade, section, view, architecture]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-015: Refactor Architecture to Arcade View and Section Standard

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [module_dependencies.md](../../../product/architecture/module_dependencies.md)
  - Active Guidelines: [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md) (ARC-GAM-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-015-logs.zip](./TASK-015-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor the game architecture to conform to `ARC-GAM-003` by structuring game states into `arcade.View` (`GameplayView`) and UI components into modular `arcade.Section` objects (`SceneSection`, `DialogueSection` with `modal=True`). Update `module_dependencies.md` upon completion.

### 2. Functional & Technical Acceptance Criteria
- [x] Create `GameplayView` (`arcade.View`) in `src/game/views/gameplay_view.py`.
- [x] Create `SceneSection` (`arcade.Section`) for rendering background, foreground, and debug layers.
- [x] Refactor `DialogUI` / `DialogueSection` (`arcade.Section` with `modal=True`) to automatically isolate input events when dialogue is displayed.
- [x] Refactor `GameWindow` in `src/game/main.py` to launch `GameplayView` via `show_view()`.
- [x] Update `module_dependencies.md` with new View and Section relationships.
- [x] All functional unit tests and compliance checks pass cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - Create package `src/game/views/` with `__init__.py` and `gameplay_view.py`.
  - Create `SceneSection` in `src/pacframework/scene/scene_section.py`.
  - Refactor `DialogUI` in `src/pacframework/ui/dialog_ui.py` to inherit from `arcade.Section` (with `modal=True`).
  - `GameWindow` delegates to `show_view(GameplayView())`.
- **Design Decisions & Patterns:**
  - Use Arcade's built-in `SectionManager` for section registration and event dispatching.
  - Set `modal=True` on `DialogUI` section so input events do not leak to the scene section while dialogue is open.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Views, Sections & Framework UI**
  - [NEW] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/game/views/__init__.py)
  - [NEW] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [dialog_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/dialog_ui.py)
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Added guideline rule `ARC-GAM-003` to `game_architecture_guideline.md`.
- Implemented `GameplayView` (`arcade.View`), `SceneSection` (`arcade.Section`), and refactored `DialogUI` (`arcade.Section` with `modal=True`).
- Updated `GameWindow` in `main.py` to use `show_view(GameplayView())`.
- Updated `module_dependencies.md` with complete SectionManager and View sequence diagrams.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] All ARC-GAM-003 guidelines and compliance checks pass.

### 3. Test & Verification Output
```text
============================== 28 passed in 2.15s ==============================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-015-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-015-arcade-section-and-view-architecture.md`.
