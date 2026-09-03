---
id: TASK-014
title: Implement Dialog Textbox UI
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement a Dialog Textbox UI component in the engine framework (`pacframework.ui.dialog_ui`) to display speaker names, dialogue text, and choice options at the bottom of the screen. The UI connects t."
tags: [task, feature_implementation, implement, dialog, textbox, ui]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-014: Implement Dialog Textbox UI

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-014-logs.zip](./TASK-014-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a Dialog Textbox UI component in the engine framework (`pacframework.ui.dialog_ui`) to display speaker names, dialogue text, and choice options at the bottom of the screen. The UI connects to `InkRunner` output and advances when clicked or when key inputs are pressed.

### 2. Functional & Technical Acceptance Criteria
- [x] A `DialogUI` component exists under `src/pacframework/ui/dialog_ui.py`.
- [x] `DialogUI` renders a semi-transparent dark box overlay at the bottom of the screen with a border.
- [x] Speaker names (e.g., "Alter Mann") are displayed in a distinct color/style above or beside the dialogue text.
- [x] Dialogue text is displayed word-wrapped and clearly legible.
- [x] Calling `show_dialog(text, speaker)` activates the dialog box; calling `hide()` hides it.
- [x] Mouse clicks or pressing `SPACE` / `ENTER` triggers a callback or advances the dialog state.
- [x] Headless unit tests verify dialog state transitions, text formatting, and visibility logic.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - Create `DialogUI` class in `src/pacframework/ui/dialog_ui.py`.
  - Properties & Attributes: `active: bool`, `speaker: str | None`, `text: str`, `box_height: int = 140`.
  - Public Methods: `show_dialog(text: str, speaker: str | None = None, on_advance = None)`, `hide()`, `draw(screen_width: int, screen_height: int)`, `handle_click(x: float, y: float, screen_width: int) -> bool`.
  - Integrate `DialogUI` instance into `GameWindow` in `src/game/main.py`.
- **Design Decisions & Patterns:**
  - Decouple UI rendering from narrative execution. `DialogUI` receives plain strings to display.
  - Safe headless rendering using `try...except RuntimeError` for Arcade drawing calls.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework UI & Game Application**
  - [NEW] [dialog_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/dialog_ui.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/__init__.py)
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Created `DialogUI` class under `src/pacframework/ui/dialog_ui.py`.
- Implemented semi-transparent background box, gold border, speaker label, word-wrapped dialogue text, and advance hint.
- Handled mouse click and keyboard (`SPACE`/`ENTER`) events to advance dialogue.
- Added unit test suite `TestDialogUI` covering show/hide, advance callbacks, click handling, and headless drawing.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (Framework UI does not depend on Game).
- [x] Ruff lint, Ruff format, Pyright, Pytest pass with 90%+ coverage.

### 3. Test & Verification Output
```text
============================== 28 passed in 2.14s ==============================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-014-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-014-implement-dialog-textbox-ui.md`.
