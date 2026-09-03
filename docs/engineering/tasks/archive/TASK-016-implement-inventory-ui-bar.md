---
id: TASK-016
title: Implement Inventory UI Bar Component
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement an Inventory UI Bar component in the framework (`pacframework.ui.inventory_ui`) inheriting from `arcade.Section` to display collected items from the player's `Inventory` state. It renders it."
tags: [task, feature_implementation, implement, inventory, ui, bar]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-016: Implement Inventory UI Bar Component

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md) (ARC-GAM-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-016-logs.zip](./TASK-016-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement an Inventory UI Bar component in the framework (`pacframework.ui.inventory_ui`) inheriting from `arcade.Section` to display collected items from the player's `Inventory` state. It renders item icons/names in a top UI bar, supports item selection with visual highlight, and integrates into `GameplayView`. Update `module_dependencies.md` upon completion.

### 2. Functional & Technical Acceptance Criteria
- [x] An `InventoryUI` component exists under `src/pacframework/ui/inventory_ui.py` inheriting from `arcade.Section`.
- [x] `InventoryUI` connects to `pacframework.scene.inventory.Inventory` to read collected item IDs and metadata.
- [x] Renders a sleek top bar overlay (height: 60px) displaying slots for collected items.
- [x] Displays item names / placeholder icons inside slots.
- [x] Left-clicking an item selects it as `selected_item_id` (highlighted with a gold border).
- [x] Right-clicking or clicking an empty slot deselects the currently active item.
- [x] Registered as a section in `GameplayView`.
- [x] Update `module_dependencies.md` to document `InventoryUI`.
- [x] Headless unit tests verify item rendering, selection logic, and inventory state updates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (uses existing `Inventory` class and `items.json` database).
- **Interface & API Changes:**
  - Create `InventoryUI` class in `src/pacframework/ui/inventory_ui.py`.
  - Properties & Attributes: `inventory: Inventory`, `selected_item_id: str | None`, `bar_height: int = 60`.
  - Public Methods: `select_item(item_id: str | None)`, `get_selected_item() -> str | None`, `draw(screen_width: int, screen_height: int)`, `handle_click(x: float, y: float) -> bool`.
  - Register `InventoryUI` section in `GameplayView` (`src/game/views/gameplay_view.py`).
- **Design Decisions & Patterns:**
  - Inherit from `arcade.Section` with `left=0`, `bottom=screen_height - bar_height`, `width=screen_width`, `height=bar_height`.
  - Decouple item data (`Inventory`) from presentation (`InventoryUI`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (including ARC-GAM-003).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework UI & Game Views**
  - [NEW] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/inventory_ui.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/__init__.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Created `InventoryUI` section in `src/pacframework/ui/inventory_ui.py` with slot rendering, item selection, and right-click deselect.
- Integrated `InventoryUI` into `GameplayView` in `src/game/views/gameplay_view.py`.
- Added test suite `TestInventoryUI` in `tests/functional/unit/test_gameplay.py`.
- Updated `module_dependencies.md` and added mandatory rule to `.agents/AGENTS.md`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Compliance & Static Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Ruff lint, Ruff format, Pyright, Pytest pass with 100% success rate.

### 3. Test & Verification Output
```text
====================== 32 passed in 12.43s ======================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-016-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-016-implement-inventory-ui-bar.md`.
