# TASK-028: Inventory Icons and Tooltips

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md#L154-L157)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `73a5929e-6783-45e5-be14-f1733312b661`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace the text representation of items in the inventory slots with 32x32 pixel art icons. Display the item's name as a hover tooltip when the user moves the mouse cursor over an inventory slot.

### 2. Functional & Technical Acceptance Criteria
- [ ] Instead of item text, the 32x32 icon specified in the item database is drawn centered inside its inventory slot.
- [ ] If the mouse hovers over an inventory slot containing an item, a hover tooltip displays the item's name.
- [ ] If the mouse leaves the inventory slots, the tooltip disappears.
- [ ] Tooltip rendering is visually clean, high-contrast, and does not overlap with other game overlays when not hovered.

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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: UI**
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/inventory_ui.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/test_gameplay.py`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
*(To be populated during execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-028-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
