---
id: TASK-019
title: Implement Item Use on Hotspots
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement item-on-hotspot interaction logic in `GameplayView` and `SceneSection`. Add a second starter item `small_key` ("Kleiner Schlüssel") to `data/items.json` to verify wrong-item handling vs corr."
tags: [task, feature_implementation, implement, item, use, on]
conversation_id: c2c29c7e-bca4-4498-b9ce-fb82fde9176a
---

# TASK-019: Implement Item Use on Hotspots

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](../../../mvpgame/mvp_backlog.md)
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md) (ARC-GAM-003)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c2c29c7e-bca4-4498-b9ce-fb82fde9176a`
  - **Design & Thought Log:** N/A
  - **Execution Logs Archive:** [TASK-019-logs.zip](./TASK-019-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement item-on-hotspot interaction logic in `GameplayView` and `SceneSection`. Add a second starter item `small_key` ("Kleiner Schlüssel") to `data/items.json` to verify wrong-item handling vs correct-item (`key`) usage on hotspots (such as the tavern door). When an item is selected in `InventoryUI`, clicking a hotspot walks the player character to `walk_to` and dispatches the specific `use_item_<item_id>` action (or fallback response), clearing the selected item afterwards. Update `module_dependencies.md` upon completion.

### 2. Functional & Technical Acceptance Criteria
- [x] Add `small_key` ("Kleiner Schlüssel") to `data/items.json` and add it to `Inventory` in `GameplayView.setup()`.
- [x] `SceneSection` passes the currently selected item ID to `on_hotspot_action(hotspot, selected_item_id)`.
- [x] `GameplayView.handle_hotspot_action(hotspot, item_id)` checks for `use_item_<item_id>` action inside the hotspot's action dictionary.
- [x] Clicking the door with `small_key` selected displays fallback response `"Dieser Schlüssel passt hier nicht."` and deselects the item.
- [x] Clicking the door with `key` ("Rostiger Schlüssel") selected walks the player to the door and triggers `ink:use_key_on_door`.
- [x] Executing `use_key_on_door` evaluates the Ink knot, displays dialogue, and handles `# EVENT: CHANGE_SCENE(room_inside)` / scene loading.
- [x] Deselects the item in `InventoryUI` after interaction.
- [x] `module_dependencies.md` is updated to reflect item-use action dispatching.
- [x] Headless unit tests verify correct item vs wrong item usage on hotspots.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Add `small_key` definition to `data/items.json`.
- **Interface & API Changes:**
  - `SceneSection.on_hotspot_action`: updated signature `Callable[[dict[str, Any], str | None], None]`.
  - `GameplayView.handle_hotspot_action`: updated signature `(hotspot: dict[str, Any], selected_item: str | None = None)`.
  - `InventoryUI`: add `clear_selection()` helper method.
- **Design Decisions & Patterns:**
  - Item-first verb application: active item modifies hotspot action resolution.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (including ARC-GAM-003).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Data, UI & Game Views**
  - [MODIFY] [items.json](file:///c:/ieu/projects/pointAndClick/data/items.json)
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/ui/inventory_ui.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/scene/scene_section.py)
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/game/views/gameplay_view.py)
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
- Added `small_key` definition to `data/items.json`.
- Added `clear_selection()` method to `InventoryUI`.
- Updated `SceneSection` and `GameplayView` to pass `selected_item` to `handle_hotspot_action`.
- Handled `use_item_<id>` matching vs wrong-item fallback response (`"Dieser Schlüssel passt hier nicht."`).
- Added unit tests `test_wrong_item_on_door` and `test_correct_item_on_door` in `tests/functional/unit/test_gameplay.py`.
- Updated sequence diagram in `module_dependencies.md`.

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
====================== 41 passed in 3.54s ======================

SUMMARY
[PASS]  Ruff Format Check
[PASS]  Ruff Lint Check
[PASS]  Pyright Type Check
[PASS]  Pytest + Coverage
All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-019-logs.zip`.
- [x] Update the `Execution Logs Archive` link in metadata.
- [x] Archive task to `docs/engineering/tasks/archive/TASK-019-implement-item-use-on-hotspots.md`.
