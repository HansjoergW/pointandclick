---
id: TASK-022
title: Define UI Layout and Resolution
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Define the overall screen resolution for the game window (640x360) and structurally establish layouts (positions, sizes, boundaries) for the main game view, the auto-hiding top menu bar UI, the auto-h.
tags: [task, feature_implementation, define, ui, layout, resolution]
conversation_id: 6852aeab-d09c-467a-93fa-7e7f776a5934
---

# TASK-022: Define UI Layout and Resolution

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [MVP Backlog](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)
  - Layout Specification: [Layout Design](file:///c:/ieu/projects/pointAndClick/docs/product/design/layout.md)
  - Active Guidelines: [Game Architecture Guideline](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/game_architecture_guideline.md), [Python Coding Guideline](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `6852aeab-d09c-467a-93fa-7e7f776a5934`
  - **Design & Thought Log:** [TASK-022-thoughts.md](../../../scratch/TASK-022-thoughts.md)
  - **Execution Logs Archive:** [TASK-022-logs.zip](./TASK-022-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Define the overall screen resolution for the game window (640x360) and structurally establish layouts (positions, sizes, boundaries) for the main game view, the auto-hiding top menu bar UI, the auto-hiding bottom inventory bar UI, and the dialogue textbox UI to ensure proper visual rendering and consistency.

### 2. Functional & Technical Acceptance Criteria
- [x] Centralize resolution settings (640x360) in the configuration (`main.py`).
- [x] Define precise coordinates and bounding areas for:
  - Main game view (scene background/foreground rendering).
  - Top menu bar (hover at `Y >= 345`, height `35px`).
  - Inventory bar UI (hover at `Y <= 15`, height `45px`).
  - Dialogue textbox UI (height `90px`, margin `10px`).
- [x] Refactor existing drawings (scene layers, inventory UI, dialogue UI) to respect these layout constants.
- [x] Create layout documentation and SVG mockup in `docs/product/design/layout.md`.
- [x] All QA checks (Ruff, Pyright, and tests) pass.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Added `MenuUI` component; updated `InventoryUI`, `DialogUI`, `GameplayView` layouts.
- **Design Decisions & Patterns:** Auto-hiding top menu bar and bottom inventory bar triggered by mouse hover.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: UI Layout Configuration & Components**
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)
  - [NEW] [menu_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/menu_ui.py)
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/inventory_ui.py)
  - [MODIFY] [dialog_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/dialog_ui.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
- [x] **Component: Scene Data & Documentation**
  - [NEW] [layout.md](file:///c:/ieu/projects/pointAndClick/docs/product/design/layout.md)
  - [MODIFY] [room_street.json](file:///c:/ieu/projects/pointAndClick/data/scenes/room_street.json)
  - [MODIFY] [room_alley.json](file:///c:/ieu/projects/pointAndClick/data/scenes/room_alley.json)
  - [MODIFY] [room_inside.json](file:///c:/ieu/projects/pointAndClick/data/scenes/room_inside.json)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/` (45 passed)
- [x] **Static Code Analysis (Linting/Formatting/Type Checking):** `poetry run python run_qa.py` (Passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

---

## IV. Post-Implementation & Archiving
- [x] Completed task markdown file moved to archive.
