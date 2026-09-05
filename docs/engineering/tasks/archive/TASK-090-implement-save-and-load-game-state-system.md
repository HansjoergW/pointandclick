---
id: TASK-090
title: Implement Save and Load Game State System
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Design and implement a robust save and load system in pacframework for serializing/deserializing game state (current scene, player position, inventory, Ink story state, entity states).
tags: [task, savegame, persistence, serialization, pacframework, state]
conversation_id: "86b5e2fd-aa25-4374-a0f1-e82523a10bac"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-090: Implement Save and Load Game State System

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `86b5e2fd-aa25-4374-a0f1-e82523a10bac`
  - **Design & Thought Log:** [TASK-090-thoughts.md](../../../scratch/TASK-090-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-090-logs.zip](./TASK-090-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Implement a robust, decoupled save and load persistence system in `pacframework`. The engine must decouple the core serialization/deserialization logic from the UI presentation layer, enabling custom save dialogs, arbitrary file paths, as well as slot-based management (e.g. 10 customizable slots, quicksave, autosave). The Ink story runtime acts as the single source of truth for narrative and world progress flags. Each save state includes structured metadata and an optional downscaled screenshot thumbnail for slot rendering in load/save menus.

### 2. Functional & Technical Acceptance Criteria
- [x] **Core Persistence Decoupling (`SaveGameManager`):**
  - Implement `SaveGameManager` in `src/pacframework/core/savegame/save_manager.py` capable of saving/loading from arbitrary paths as well as managing configured save directories and slots.
  - Expose slot querying capabilities: `list_slots() -> list[SaveMetadata]`, `slot_exists(slot_id: str) -> bool`, `get_slot_metadata(slot_id: str) -> SaveMetadata | None`.
- [x] **Data Model & Schema (`SaveGameData` & `SaveMetadata`):**
  - Define strictly typed Pydantic models in `src/pacframework/core/savegame/models.py`.
  - `SaveMetadata`: `slot_id: str`, `timestamp: datetime`, `playtime_seconds: float`, `scene_title: str`, `scene_id: str`, `thumbnail_file: str | None`.
  - `SaveGameData`: `metadata: SaveMetadata`, `scene_id: str`, `player_position: tuple[float, float]`, `player_facing: str | float`, `inventory: list[str]`, `ink_state: dict[str, Any] | str`, `custom_data: dict[str, Any] = {}`.
  - Support both YAML and JSON format persistence.
- [x] **Ink Story State Serialization:**
  - Enhance `InkRunner` (or `bink` wrapper) to provide `get_state_data() -> dict[str, Any]` (or JSON string) and `load_state_data(state: dict[str, Any] | str) -> None`.
  - Ink variables act as the single source of truth for scene conditions and world state; restoring the Ink state and scene automatically recovers world flags.
- [x] **Screenshot Thumbnail Capture:**
  - Provide a helper utility to capture the current Arcade window framebuffer, downscale it (e.g., 320x180 px), and store it as a companion `.png` next to the save file.
- [x] **Minimal 10-Slot Save/Load Modal UI (`SaveLoadModalUI`):**
  - Implement an Arcade modal UI overlay in `src/pacframework/presentation/ui/save_load_dialog.py` displaying 10 interactive slot tiles (2x5 grid or scrollable list).
  - Mode toggle: Supports both `SAVE` mode (Save Game) and `LOAD` mode (Load Game).
  - Slot Tiles: Display thumbnail preview image (or placeholder for empty slots), timestamp, scene title, and playtime text.
  - Overwrite Warning: In `SAVE` mode, clicking an already occupied slot triggers an in-UI confirmation prompt (*"Slot bereits belegt. Überschreiben? (J/N)"*).
  - Integration with Top Menu (`DefaultMenuUI`): Clicking "Save" or "Load" in the top bar opens the `SaveLoadModalUI`.
- [x] **Overwrite Protection & Slot Safety:**
  - Provide safe overwrite detection so UI layers can prompt confirmation when `slot_exists(slot_id)` is true.
  - Atomic write mechanism (writing to a temp file first before replacing) to prevent save file corruption during sudden exits.
- [x] **Automated Testing & QA:**
  - Comprehensive unit and integration tests under `tests/functional/core/savegame/` covering save/load roundtrips, corrupted file handling, slot listing, modal UI state logic, and state integrity.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Subsystem Specification:** [save_and_load.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/save_and_load.md)
- **Data Model Changes:**
  - New package `src/pacframework/core/savegame/`.
  - Pydantic models in `src/pacframework/core/savegame/models.py`: `SaveMetadata`, `SaveGameData`.
- **Interface & API Changes:**
  - `PACGameConfig`: Add optional `save_directory` (default: `"saves"`) and `max_slots: int = 10`.
  - `InkRunner` in `src/pacframework/core/narrative/ink_runner.py`: Add `export_state() -> dict[str, Any]` and `import_state(*, state: dict[str, Any] | str) -> None`.
  - `SaveGameManager` in `src/pacframework/core/savegame/save_manager.py`:
    - `save_to_file(*, path: Path | str, game_state: SaveGameData, thumbnail_data: bytes | None = None) -> Path`
    - `load_from_file(*, path: Path | str) -> SaveGameData`
    - `save_slot(*, slot_id: str, game_state: SaveGameData, thumbnail_data: bytes | None = None) -> Path`
    - `load_slot(*, slot_id: str) -> SaveGameData`
    - `list_slots() -> list[SaveMetadata]`
    - `slot_exists(*, slot_id: str) -> bool`
    - `delete_slot(*, slot_id: str) -> bool`
  - `SaveLoadModalUI` in `src/pacframework/presentation/ui/save_load_dialog.py` (Arcade Section modal overlay with 10 slot buttons, thumbnail textures, confirmation dialog state).
  - Engine Exceptions in `src/pacframework/exceptions.py`: Add `SaveGameError`, `SaveGameCorruptedError`, `SaveSlotNotFoundError`.
- **Design Decisions & Patterns:**
  - **Single Source of Truth:** Ink runtime state holds all world flags and puzzle variables; no redundant scene object state tables.
  - **Decoupled Architecture:** Core save/load logic resides in framework core, strictly decoupled from any Arcade UI view or modal dialog.
  - **Atomic File Writing:** Writes save data to a temporary file before renaming to prevent incomplete/corrupted save files on crash.
  - **Dual Format Support:** Extends existing `load_data_file` and PyYAML support.
- **ADR Reference:** None required.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Savegame Persistence (`core/savegame`)**
  - [NEW] [src/pacframework/core/savegame/__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/savegame/__init__.py)
  - [NEW] [src/pacframework/core/savegame/models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/savegame/models.py)
  - [NEW] [src/pacframework/core/savegame/save_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/savegame/save_manager.py)
  - [MODIFY] [src/pacframework/core/narrative/ink_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/ink_runner.py)
  - [MODIFY] [src/pacframework/core/engine/game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py)
  - [MODIFY] [src/pacframework/core/engine/gameplay_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/gameplay_config.py)
  - [MODIFY] [src/pacframework/core/inventory/inventory_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/inventory/inventory_manager.py)
  - [MODIFY] [src/pacframework/exceptions.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/exceptions.py)
- [x] **Component: Presentation UI Overlay (`presentation/ui`)**
  - [NEW] [src/pacframework/presentation/ui/save_load_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/save_load_dialog.py)
  - [MODIFY] [src/pacframework/presentation/ui/menu_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/menu_ui.py)
  - [MODIFY] [src/pacframework/presentation/ui/scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/scene_section.py)
  - [MODIFY] [src/pacframework/presentation/views/gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
- [x] **Component: Rendering & Fallback (`rendering`)**
  - [MODIFY] [src/pacframework/rendering/entity_sprite_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/entity_sprite_renderer.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Compliance Tests**
  - [NEW] [tests/functional/unit/pacframework/core/savegame/test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/savegame/test_models.py)
  - [NEW] [tests/functional/unit/pacframework/core/savegame/test_save_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/savegame/test_save_manager.py)
  - [NEW] [tests/functional/unit/pacframework/presentation/ui/test_save_load_dialog.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_save_load_dialog.py)
  - [MODIFY] [tests/functional/unit/pacframework/core/narrative/test_ink_runner.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/narrative/test_ink_runner.py)
  - [MODIFY] [tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py)
  - [MODIFY] [tests/compliance/code/test_keyword_only_calls.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_keyword_only_calls.py)

### 3. Execution Log / Notes
- Implemented `SaveGameManager` with support for atomic YAML/JSON file persistence, thumbnail companion saving, and directory/slot management.
- Implemented `SaveLoadModalUI` Arcade section with 10 slots (2x5 grid), companion thumbnail previews, and overwrite warning prompts.
- Integrated quicksave (F5), quickload (F9), and menu triggers ("Save" / "Load" buttons) in `PACGameplayView`.
- Added multi-language keys for save/load dialog across `en`, `de`, `es`, `ja`.
- Fixed thumbnail capture to render cleanly without capturing the modal save dialog overlay itself.
- Fixed entity re-registration upon loading same scene from save state and restored scenery caching.
- Updated entity fallback visual from yellow disc to a crisp white 'X' cross and white direction indicator dot.
- All QA checks passed with 92.89% total test coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (`SaveGameManager` is headless and UI-agnostic).
- [x] Test coverage meets the framework's threshold requirements (>90% total, >=80% per module).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure - QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework: 261 passed)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game: 7 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 92.89% > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-090-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
