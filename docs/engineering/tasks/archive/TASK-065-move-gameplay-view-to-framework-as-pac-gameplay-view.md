---
id: TASK-065
title: Move and Refactor GameplayView into Framework as Configurable PACGameplayView
type: task
status: completed
task_type: REFACTORING
description: "Move the core adventure gameplay view logic from `src/game/views/gameplay_view.py` into the engine framework under `src/pacframework/views/pac_gameplay_view.py`. Introduce a strongly-typed `PACGameCon."
tags: [task, refactoring, move, gameplay, view, framework]
conversation_id: 935cedb7-1234-4a31-a8ed-e7c39115a735
---

# TASK-065: Move and Refactor GameplayView into Framework as Configurable PACGameplayView

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `935cedb7-1234-4a31-a8ed-e7c39115a735`
  - **Design & Thought Log:** [TASK-065-thoughts.md](../../../scratch/TASK-065-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-065-logs.zip](./TASK-065-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Move the core adventure gameplay view logic from `src/game/views/gameplay_view.py` into the engine framework under `src/pacframework/views/pac_gameplay_view.py`. Introduce a strongly-typed `PACGameConfig` model/dataclass (deserializable from JSON/dictionary or code) that declaratively configures paths (assets, scenes, items, spritesheet, ink story), viewport dimensions, starting scene, initial inventory items, and UI fallback behaviors. Keep `src/game/main.py` purely as a lightweight game entry point and bootstrap orchestrator.

### 2. Functional & Technical Acceptance Criteria
- [ ] Define `PACGameConfig` (dataclass / Pydantic model) in `src/pacframework/core/config.py`:
  - Directories & files: `assets_dir: Path`, `scenes_dir: Path`, `items_file: Path`, `player_spritesheet: Path`, `ink_story_file: Path | None = None`.
  - Viewport & rendering: `screen_width: int = 640`, `screen_height: int = 360`, `screen_title: str = "PAC Game"`.
  - Scene & gameplay: `starting_scene: str = "room_street"`, `player_start_position: tuple[float, float] = (160.0, 90.0)`.
  - Initial state: `initial_items: list[str] = field(default_factory=list)`.
  - Fallbacks: `fallback_use_item_payload: str = "ink:fallback_use_item"`.
  - Helper factory / resolver methods: `PACGameConfig.from_dict(...)`, `PACGameConfig.from_json(...)`, or default path resolver.
- [ ] Move and refactor `GameplayView` to `src/pacframework/views/pac_gameplay_view.py` as `PACGameplayView`:
  - Eliminate all hardcoded `PROJECT_ROOT` relative paths inside framework code.
  - Eliminate hardcoded starter items (e.g. `small_key`) from `setup()`, populating items strictly from `config.initial_items`.
  - Eliminate hardcoded UI strings (e.g. `"Dieser Schlüssel passt hier nicht."`); route unmatched item actions to `config.fallback_use_item_payload` or configurable UI payload.
  - Dynamically compute hover and hit zones for UI bars based on `config.screen_height`, `menu_ui.bar_height`, and `inventory_ui.bar_height`.
  - Support full dependency injection: accept optional injected subsystems (`SceneManager`, `Inventory`, `InkRunner`, `CutsceneRunner`, `UIContainer`, `player`) with automatic bootstrapping from `PACGameConfig` when omitted.
  - Preserve headless testability (graceful fallback if Arcade Window context is absent).
- [ ] Refactor `src/game/main.py` and `GameWindow`:
  - Bootstrap the game by instantiating `PACGameConfig` (with paths, `initial_items=["small_key"]`, starting scene, and story file) and launching `PACGameplayView`.
  - Delete `src/game/views/gameplay_view.py` (or keep `src/game/views/` only for game-specific custom view extensions).
- [ ] Update all unit, functional, integration, and architecture compliance tests:
  - Add tests for `PACGameConfig` validation and defaults in `tests/functional/unit/pacframework/core/test_config.py`.
  - Update view unit/integration tests to target `PACGameplayView`.
  - Update `tests/compliance/architecture/test_layers.py` to recognize `pacframework.views` and verify ARC-LAY-001 through ARC-LAY-005.
- [ ] Synchronize architecture documentation (`docs/product/architecture/module_dependencies.md`, `tech_stack.md`).
- [ ] `run_qa.py` passes all quality gates.

### 3. Architecture & Design Specification (The "Design-Freeze")

```mermaid
graph TD
    subgraph Game_Layer ["Game Application (src/game/)"]
        GameMain["main.py (GameWindow)"]
        Config["PACGameConfig (JSON / Code)"]
    end

    subgraph Framework_Views ["PAC Framework Views (src/pacframework/views/)"]
        PACView["PACGameplayView (arcade.View)"]
    end

    subgraph Framework_Core ["PAC Framework Core Subsystems"]
        SceneManager["SceneManager"]
        SceneSection["SceneSection"]
        Inventory["Inventory"]
        InkRunner["InkRunner"]
        UIContainer["UIContainer (Inventory/Dialog/Menu)"]
        CutsceneRunner["CutsceneRunner"]
    end

    GameMain --> Config
    GameMain --> PACView
    PACView --> Config
    PACView --> SceneManager
    PACView --> SceneSection
    PACView --> Inventory
    PACView --> InkRunner
    PACView --> UIContainer
    PACView --> CutsceneRunner
```

#### Config Model (`src/pacframework/core/config.py`):
```python
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class PACGameConfig:
    assets_dir: Path
    scenes_dir: Path
    items_file: Path
    player_spritesheet: Path
    ink_story_file: Path | None = None
    screen_width: int = 640
    screen_height: int = 360
    screen_title: str = "Point & Click Adventure"
    starting_scene: str = "room_street"
    player_start_position: tuple[float, float] = (160.0, 90.0)
    initial_items: list[str] = field(default_factory=list)
    fallback_use_item_payload: str = "ink:fallback_use_item"
```

#### View Signature (`src/pacframework/views/pac_gameplay_view.py`):
```python
class PACGameplayView(arcade.View):
    def __init__(
        self,
        config: PACGameConfig,
        scene_manager: SceneManager | None = None,
        inventory: Inventory | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        ui: UIContainer | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
    ) -> None:
        ...
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (ARC-LAY-001, ARC-LAY-002, ARC-LAY-003, ARC-LAY-004, ARC-LAY-005).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Configuration (`src/pacframework/core/config.py`)**
  - [NEW] `src/pacframework/core/config.py` (`PACGameConfig` model and helper resolvers)
- [x] **Component: Framework Views (`src/pacframework/views/`)**
  - [NEW] `src/pacframework/views/__init__.py`
  - [NEW] `src/pacframework/views/pac_gameplay_view.py` (`PACGameplayView`)
  - [DELETE] `src/game/views/gameplay_view.py`
  - [DELETE] `src/game/views/__init__.py`
- [x] **Component: Game Bootstrap (`src/game/main.py`)**
  - [MODIFY] `src/game/main.py` (instantiate `PACGameConfig` and launch `PACGameplayView`)
- [x] **Component: Framework Root Export (`src/pacframework/__init__.py`)**
  - [MODIFY] `src/pacframework/__init__.py`
- [x] **Component: Narrative Scripting & Assets (`dialogue/main_story.ink`, `assets/story/main_story.json`)**
  - [MODIFY] `dialogue/main_story.ink` (added `fallback_use_item` knot)
  - [MODIFY] `assets/story/main_story.json`
- [x] **Component: Architecture Documentation**
  - [MODIFY] `docs/product/architecture/module_dependencies.md`

#### Test Code Changes
- [x] **Unit & Integration Tests**
  - [NEW] `tests/functional/unit/pacframework/core/test_config.py`
  - [NEW] `tests/functional/unit/pacframework/views/test_pac_gameplay_view.py`
  - [MODIFY] `tests/functional/integration/game/views/test_gameplay_loop.py`
  - [MODIFY] `tests/functional/unit/game/test_main.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/scene/test_scene_section.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_inventory_ui.py`
  - [DELETE] `tests/functional/unit/game/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- Successfully extracted generic Point & Click orchestration logic from `GameplayView` to `PACGameplayView`.
- Introduced `PACGameConfig` with `initial_items`, dynamic hover boundary resolution, configurable fallbacks, and full headless safety.
- All functional and compliance checks passing with 92.09% overall coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/` (PASSED)
- [x] **Pyright:** `poetry run python -m pyright src/` (PASSED)
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v` (PASSED - 155 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (PASSED)

### 2. Compliance Check
- [x] Framework codebase contains zero hardcoded project-relative game asset path couplings.
- [x] Code coverage meets threshold requirements (92.09% total, all modules >= 80%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-065-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

