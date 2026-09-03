---
id: TASK-028
title: Inventory Icons and Tooltips
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Replace the text representation of items in the inventory slots with 32x32 pixel art icons. Display the item's name as a hover tooltip when the user moves the mouse cursor over an inventory slot.
tags: [task, feature_implementation, inventory, icons, tooltips]
conversation_id: 73a5929e-6783-45e5-be14-f1733312b661
---

# TASK-028: Inventory Icons and Tooltips

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md#L154-L157)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `73a5929e-6783-45e5-be14-f1733312b661`
  - **Execution Logs Archive:** [TASK-028-logs.zip](./TASK-028-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace the text representation of items in the inventory slots with 32x32 pixel art icons. Display the item's name as a hover tooltip when the user moves the mouse cursor over an inventory slot.

### 2. Functional & Technical Acceptance Criteria
- [x] Instead of item text, the 32x32 icon specified in the item database is drawn centered inside its inventory slot.
- [x] If the mouse hovers over an inventory slot containing an item, a hover tooltip displays the item's name.
- [x] If the mouse leaves the inventory slots, the tooltip disappears.
- [x] Tooltip rendering is visually clean, high-contrast, and does not overlap with other game overlays when not hovered.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **InventoryUI Changes:**
  - Load item texture dynamically when drawing inventory items. Cache loaded textures in the `InventoryUI` to avoid reloading files every frame.
  - Track hover state: store current cursor coordinates or the hovered slot index.
  - Draw the icon centered inside the slot rect: `slot_x + (slot_width - icon_width) // 2`, `slot_y + (slot_height - icon_height) // 2`.
  - Draw tooltip text near the cursor or above the hovered slot if a slot is hovered.
- **Data Model Changes:** None (items.json already contains the paths to the icons).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: UI**
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/inventory_ui.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- The tooltip is drawn correctly and cleared immediately if the mouse moves out of bounds or y > bar_height.
- Handled headless tests correctly by wrapping arcade rendering inside the try/except block.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-028-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
