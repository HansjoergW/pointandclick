---
id: TASK-108
title: Refactor PACGameplayView into Focused Coordinators for Agent-Driven Development
type: task
status: in_progress
task_type: REFACTORING
description: Refactor the monolithic PACGameplayView (1000+ lines) into focused, decoupled presentation coordinators (SceneCoordinator, AudioCoordinator, SaveLoadCoordinator, InteractionCoordinator) to optimize token efficiency and agent comprehension.
tags: [task, refactoring, gameplay-view, presentation, modularization, architecture]
conversation_id: "0b86e316-ae2b-4093-895d-1ad9f95db61d"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-006-PRESENTATION-COORDINATORS-AND-COMMANDS
---

# TASK-108: Refactor PACGameplayView into Focused Coordinators for Agent-Driven Development

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md](../../../product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md)
  - Architecture Specifications:
    - [docs/product/architecture/module_dependencies.md](../../../product/architecture/module_dependencies.md)
    - [docs/product/architecture/subsystems/gui.md](../../../product/architecture/subsystems/gui.md)
  - Active Guidelines: [doc/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b86e316-ae2b-4093-895d-1ad9f95db61d`
  - **Design & Thought Log:** [TASK-108-thoughts.md](../../../scratch/TASK-108-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-108-logs.zip](./TASK-108-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` in [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py) has grown past 1,000 lines of code as a central orchestrator. Because AI coding agents frequently inspect this file when making gameplay, interaction, audio, or UI changes, reading and editing this large monolithic view incurs high token overhead and increased risk of context truncation.

The goal is to refactor `PACGameplayView` into focused, highly cohesive coordinator modules under `pacframework.presentation.coordinators` (e.g. `SceneTransitionCoordinator`, `GameplayAudioCoordinator`, `SaveLoadCoordinator`, `InteractionCoordinator`). `PACGameplayView` will retain its role as the top-level Arcade View and event router, delegating domain and presentation subsystems to dedicated coordinators so each individual file remains concise (< 300 lines), self-contained, and easily digestible for agent-driven engineering.

### 2. Functional & Technical Acceptance Criteria
- [x] **Public View API Preservation:** Existing public View methods (`setup`, `change_scene`, `handle_hotspot_action`, `save_game`, `load_game`, `screen_to_world`, `screen_to_gui`, `evaluate_condition_variable`, `trigger_dialog_or_knot`) must retain identical behavior and keyword-only signatures.
- [x] **Focused Coordinator Separation:**
  - `SceneTransitionCoordinator`: Manages scene loading, player spawn position resolution across entrances, world camera boundary snapping, and initial cutscene triggering.
  - `GameplayAudioCoordinator`: Manages scene audio synchronization (music crossfade, ambience loop, emitter registration, real-time spatial emitter updates relative to listener/camera).
  - `SaveLoadCoordinator`: Manages thumbnail capture, state serialization/deserialization, and save/load dialog lifecycle.
  - `InteractionCoordinator`: Manages hotspot action payload resolution, item-use fallback, and dispatch to `HotspotActionRegistry`.
- [x] **Game Command Pattern Infrastructure:**
  - Implements `GameCommand` (Protocol), `CommandContext`, and `CommandDispatcher` in `src/pacframework/presentation/commands/`.
  - Implements core presentation commands (`SaveGameCommand`, `LoadGameCommand`, `TogglePauseCommand`, `QuitGameCommand`, `ChangeSceneCommand`).
  - Decouples UI triggering mechanisms from concrete view internals.
- [x] **File Size & Token Efficiency:** `gameplay_view.py` must shrink significantly (targeting < 350 lines). Each new coordinator module must stay strictly under 250 lines.
- [x] **Strict Architectural Compliance:** All new coordinator classes must reside in `src/pacframework/presentation/coordinators/`, commands in `src/pacframework/presentation/commands/`, follow layer rules (`ARC-LAY`), and use clear semantic naming.
- [x] **Zero Regressions:** The full automated test suite (including headless integration tests and demo game loop) and QA verification gate (`poetry run python run_qa.py`) must pass with 100% success and minimum 90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Architectural Placement Decision (Presentation / View Coordinators)
- **Layer Classification:** Die Coordinators sind Teil des **Presentation Layers** (`src/pacframework/presentation/coordinators/`).
- **Rationale:** Sie agieren als View-gebundene Sub-Controller / Orchestratoren des View-Lifecycles (Coordinator-Pattern). Sie vermitteln zwischen Arcade-View-Ereignissen (Screen-/World-Koordinaten, Window-Framebuffers für Screenshots, modale Dialoge, Kamera-Positionen) und den Core-Subsystemen (SceneManager, InkRunner, AudioDriver, InventoryManager). Sie gehören bewusst nicht in den Domain-Core, um Core-Abstraktionen frei von View-/Arcade-Abhängigkeiten zu halten.

#### Module Structure
Create package `src/pacframework/presentation/coordinators/`:
1. `scene_coordinator.py` (`SceneTransitionCoordinator`):
   - Handles `change_scene(target_scene, player_pos)`.
   - Resolves spawn points from entrance mappings or start points.
   - Adjusts camera bounds and snaps camera.
   - Triggers initial cutscenes.
2. `audio_coordinator.py` (`GameplayAudioCoordinator`):
   - Preloads configured sounds during setup.
   - Applies scene audio tracks (music crossfade, ambience loop, spatial emitters).
   - Updates positional emitters with listener/camera position and entity coordinates every frame.
3. `save_load_coordinator.py` (`SaveLoadCoordinator`):
   - Captures downscaled thumbnail PNG bytes via Arcade / PIL.
   - Assembles `SaveGameDataModel` and invokes `SaveGameManager.save_slot()`.
   - Restores narrative state, inventory items, scene and player positioning from `SaveGameDataModel`.
   - Manages save/load dialog open/close lifecycle.
4. `interaction_coordinator.py` (`InteractionCoordinator`):
   - Resolves hotspot action payload (selected item check, fallback dialog & sfx, action key fallback).
   - Dispatches payload to `HotspotActionRegistry`.

#### Command Pattern Integration & Package Placement
Um vollständige Modularität, Testbarkeit und UI-Unabhängigkeit (z. B. für die zukünftige Migration auf `arcade.gui`, Input-Actions oder Hotkeys) zu gewährleisten, werden UI- und Gameplay-Aktionen als **Commands** gekapselt:
- **Package:** `src/pacframework/presentation/commands/`
  - *Begründung:* Die Commands steuern den View-Lebenszyklus und Präsentationsaktionen (`SaveGameCommand`, `LoadGameCommand`, `TogglePauseCommand`, `QuitGameCommand`, `ChangeSceneCommand`). Sie entkoppeln beliebige Trigger (Top-Menü, Hotkeys, künftige `arcade.gui` Buttons, Debug-Konsolen) von der konkreten `PACGameplayView`.
- **Core Interfaces & Dispatching:**
  - `base.py`: `GameCommand` (Protocol mit `execute(*, context: CommandContext) -> None`) und `CommandContext` (Data-Container / Facade mit Zugriff auf View und Coordinators).
  - `dispatcher.py`: `CommandDispatcher` (zum synchronen oder entkoppelten Ausführen von Commands).
- **Fester Katalog der 8 konkreten Commands:**
  1. **Szenen- und Welten-Navigation (`scene_commands.py`):**
     - `ChangeSceneCommand(target_scene: str, player_pos: Point | None = None)` -> Delegiert an `SceneTransitionCoordinator.change_scene(...)`
  2. **Spielstand & Persistenz (`save_load_commands.py`):**
     - `SaveGameCommand(slot_id: str = "quicksave")` -> Delegiert an `SaveLoadCoordinator.save_game(slot_id=...)`
     - `LoadGameCommand(slot_id: str = "quicksave")` -> Delegiert an `SaveLoadCoordinator.load_game(slot_id=...)`
     - `OpenSaveDialogCommand()` -> Delegiert an `SaveLoadCoordinator.open_save_dialog()`
     - `OpenLoadDialogCommand()` -> Delegiert an `SaveLoadCoordinator.open_load_dialog()`
     - `CloseModalDialogCommand()` -> Schließt das aktive modale Fenster vom Modal-Stack
  3. **Spielsteuerung & Lifecycle (`gameplay_control_commands.py`):**
     - `TogglePauseCommand()` -> Schaltet Gameplay-Pause und modales Pause-Overlay um
     - `ToggleFullscreenCommand()` -> Schaltet Vollbildmodus um und aktualisiert Viewports
     - `QuitGameCommand(confirm: bool = False)` -> Beendet das Spiel / schließt das Fenster

#### Delegation Flow in `PACGameplayView`
`PACGameplayView` instantiates and holds instances of these coordinators und des Command-Dispatchers:
- `self.scene_coordinator = SceneTransitionCoordinator(...)`
- `self.audio_coordinator = GameplayAudioCoordinator(...)`
- `self.save_load_coordinator = SaveLoadCoordinator(...)`
- `self.interaction_coordinator = InteractionCoordinator(...)`
- `self.command_dispatcher = CommandDispatcher(context=CommandContext(view=self, ...))`
When arcade callbacks or public methods are invoked (`on_update`, `change_scene`, `save_game`, `handle_hotspot_action`, `on_key_press`), `PACGameplayView` delegates directly to the appropriate coordinator or executes a Command via `command_dispatcher`.

#### Synchronization with System Architecture Documentation
Als Teil der Task-Fertigstellung müssen folgende Dokumente synchronisiert werden:
- [docs/product/architecture/module_dependencies.md](../../../product/architecture/module_dependencies.md): Ergänzung der neuen Module `presentation.coordinators` und `presentation.commands` im Mermaid-Diagramm und Layer-Katalog.
- [docs/product/architecture/subsystems/gui.md](../../../product/architecture/subsystems/gui.md): Dokumentation der UI-Entkopplung über das Command-Pattern.
- [docs/product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md](../../../product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md): Verbindlicher Architekturentscheid.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Presentation Commands**
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/__init__.py)
  - [NEW] [base.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/base.py) (GameCommand Protocol & CommandContext)
  - [NEW] [dispatcher.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/dispatcher.py) (CommandDispatcher)
  - [NEW] [scene_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/scene_commands.py) (ChangeSceneCommand)
  - [NEW] [save_load_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/save_load_commands.py) (SaveGameCommand, LoadGameCommand, OpenSaveDialogCommand, OpenLoadDialogCommand, CloseModalDialogCommand)
  - [NEW] [gameplay_control_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/commands/gameplay_control_commands.py) (TogglePauseCommand, ToggleFullscreenCommand, QuitGameCommand)
- [x] **Component: Presentation Coordinators**
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/__init__.py)
  - [NEW] [scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/scene_coordinator.py)
  - [NEW] [audio_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/audio_coordinator.py)
  - [NEW] [save_load_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/save_load_coordinator.py)
  - [NEW] [interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/coordinators/interaction_coordinator.py)
- [x] **Component: Gameplay View**
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_base.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/commands/test_base.py)
  - [NEW] [test_dispatcher.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/commands/test_dispatcher.py)
  - [NEW] [test_scene_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/commands/test_scene_commands.py)
  - [NEW] [test_save_load_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/commands/test_save_load_commands.py)
  - [NEW] [test_gameplay_control_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/commands/test_gameplay_control_commands.py)
  - [NEW] [test_scene_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py)
  - [NEW] [test_audio_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_audio_coordinator.py)
  - [NEW] [test_save_load_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py)
  - [NEW] [test_interaction_coordinator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py)

#### Documentation Changes
- [x] [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md) (Add presentation.coordinators and presentation.commands to diagrams and catalog)
- [x] [MODIFY] [subsystems/gui.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/gui.md) (Document UI decoupling with GameCommand pattern and 8 concrete commands)
- [x] [NEW] [ADR-006-presentation-coordinators-and-commands.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-006-presentation-coordinators-and-commands.md) (Establish coordinators and commands architecture)

### 3. Execution Log / Notes
- Implemented presentation commands and coordinator modules cleanly following single responsibility principle and `ARC-LAY` presentation boundaries.
- Refactored `gameplay_view.py` to instantiate and delegate to coordinators and dispatch commands.
- Fixed Polygon vertices parameter structure in interaction coordinator test.
- Corrected docstring in `audio_coordinator.py` to meet Google docstring format requirements (`Returns:` block).
- Successfully executed full QA pipeline (`run_qa.py`) with 100% pass across framework and demo game.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/coordinators/ tests/functional/unit/pacframework/presentation/commands/`
- [x] **Integration Tests:** `poetry run pytest tests/functional/integration/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (presentation layer cleanly separates coordinators without core dependency violations).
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
- [ ] Zip the conversation log folder to `TASK-108-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
