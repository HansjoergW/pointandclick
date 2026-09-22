---
id: ARC-ADR-006-PRESENTATION-COORDINATORS-AND-COMMANDS
title: ADR-006: Presentation Coordinators and Game Commands Architecture
type: architecture
status: approved
description: Architectural Decision Record establishing presentation coordinators and game command dispatching for PACGameplayView modularization and UI-agnostic extensibility.
tags: [architecture, presentation, coordinators, commands, gameplay-view, ui-decoupling, adr]
---

# ADR-006: Presentation Coordinators and Game Commands Architecture

## Status
Approved / In Review (TASK-108)

## Context
`PACGameplayView` ([gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)) acts as the primary game view in the Point & Click Adventure framework. With the continuous addition of features (scene transitions with entrances and camera snapping, declarative audio/spatial emitter tracking, save and load dialogs with framebuffer screenshots, hotspot action resolution, and fallback handling), this class grew past 1,000 lines.

This introduced several architectural challenges:
1. **Massive View Controller / High Cognitive Load:** A single module bundled multiple distinct orchestration concerns, harming maintainability and imposing heavy context/token costs on AI pair-programming agents.
2. **Coupling of UI Triggers to View Implementation Details:** UI components (such as menu buttons or hotkeys) invoked methods directly on the view (`gameplay_view.save_game()`, `gameplay_view.show_pause_menu()`).
3. **Future UI Migration (`arcade.gui`):** Enabling dialogs (pause, save/load, inventory) to be replaced modularly by `arcade.gui` widgets or custom overlays without reimplementing gameplay logic requires a unified, UI-agnostic action abstraction.

## Decision

We establish two orthogonal architectural patterns in the presentation layer (`src/pacframework/presentation/`):

### 1. Presentation Coordinators (`src/pacframework/presentation/coordinators/`)
We partition the monolithic orchestration logic of `PACGameplayView` across four specialized, cohesive **View Coordinators**:

- **`SceneTransitionCoordinator` (`scene_coordinator.py`):**
  - Encapsulates `change_scene(target_scene, player_pos)`.
  - Resolves entrances and spawn positions.
  - Configures camera bounds (`camera_bounds`), snaps the camera, and synchronizes viewports.
  - Triggers scene entrance cutscenes or Ink knots.
- **`GameplayAudioCoordinator` (`audio_coordinator.py`):**
  - Encapsulates sound effect and jingle preloading.
  - Manages scene audio (music crossfade, ambience loops, declarative emitter registration).
  - Performs per-frame spatial audio calculations (emitter position relative to camera/listener position).
- **`SaveLoadCoordinator` (`save_load_coordinator.py`):**
  - Captures screenshots from the Arcade window/framebuffer via PIL and constructs the `SaveGameDataModel` structure.
  - Delegates persistence to `SaveGameManager`.
  - Restores scene, player position, inventory, and Ink variables upon loading.
  - Manages the lifecycle of the modal save/load dialog.
- **`InteractionCoordinator` (`interaction_coordinator.py`):**
  - Resolves interaction payloads (selected inventory item, standard actions).
  - Handles fallbacks (default dialogue on incompatible items, error audio cues).
  - Forwards actions to the `HotspotActionRegistry`.

`PACGameplayView` instantiates and delegates to these coordinators. Coordinators reside in the presentation layer because they depend on Arcade-specific types (camera, window, framebuffer, UI modals), while the domain core (`src/pacframework/core/`) remains 100% headless.

```mermaid
graph TD
    subgraph Presentation_Views ["Presentation Views"]
        PACView["PACGameplayView (arcade.View)"]
    end

    subgraph Presentation_Coordinators ["Presentation Coordinators"]
        SceneCoord["SceneTransitionCoordinator"]
        AudioCoord["GameplayAudioCoordinator"]
        SaveLoadCoord["SaveLoadCoordinator"]
        InteractCoord["InteractionCoordinator"]
    end

    subgraph Core_Subsystems ["Core / Domain Subsystems (Headless)"]
        SceneMgr["SceneManager"]
        AudioDrv["AudioDriver"]
        SaveMgr["SaveGameManager"]
        InkRun["InkRunner"]
        InvMgr["InventoryManager"]
    end

    PACView --> SceneCoord
    PACView --> AudioCoord
    PACView --> SaveLoadCoord
    PACView --> InteractCoord

    SceneCoord --> SceneMgr
    SceneCoord --> InkRun
    AudioCoord --> AudioDrv
    SaveLoadCoord --> SaveMgr
    SaveLoadCoord --> InvMgr
    InteractCoord --> InkRun
```

---

### 2. Game Command Pattern (`src/pacframework/presentation/commands/`)
To decouple user actions completely from specific UI technologies (`arcade.Section`, `arcade.gui`, hotkeys, menu bars), we introduce the **Command Pattern**:

- **`GameCommand` (Protocol in `base.py`):**
  ```python
  class GameCommand(Protocol):
      def execute(self, *, context: CommandContext) -> None: ...
  ```
- **`CommandContext` (Data container in `base.py`):**
  Supplies the command with required runtime references (e.g. `view`, `scene_coordinator`, `save_load_coordinator`, etc.) without exposing these internal details to trigger UI elements.
- **`CommandDispatcher` (`dispatcher.py`):**
  Receives commands and executes them synchronously or asynchronously:
  ```python
  dispatcher.dispatch(command=SaveGameCommand(slot=1))
  ```
- **Standard Command Catalog:**
  1. **Scene and World Navigation (`scene_commands.py`):**
     - `ChangeSceneCommand(target_scene: str, player_pos: Point | None = None)`: Executes scene transitions, configures camera bounds, spawn point, and triggers entrance cutscenes.
  2. **Saved Game & Persistence (`save_load_commands.py`):**
     - `SaveGameCommand(slot_id: str = "quicksave")`: Generates thumbnail, serializes state, and persists to slot.
     - `LoadGameCommand(slot_id: str = "quicksave")`: Loads state and restores scene, player, inventory, and story variables.
     - `OpenSaveDialogCommand()`: Displays modal save dialog.
     - `OpenLoadDialogCommand()`: Displays modal load dialog.
     - `CloseModalDialogCommand()`: Closes the active modal window from the focus stack.
  3. **Gameplay Control & Lifecycle (`gameplay_control_commands.py`):**
     - `TogglePauseCommand()`: Toggles pause state and modal pause overlay (including audio mute/unmute).
     - `ToggleFullscreenCommand()`: Toggles fullscreen mode and updates viewports/cameras.
     - `QuitGameCommand(confirm: bool = False)`: Closes the window or returns to the title menu.

```mermaid
sequenceDiagram
    participant UI as UI Button / Key / Menu (arcade.gui or Section)
    participant Dispatcher as CommandDispatcher
    participant Command as GameCommand (e.g. SaveGameCommand)
    participant Coord as Coordinator (e.g. SaveLoadCoordinator)
    participant Core as Core Subsystem (e.g. SaveGameManager)

    UI->>Dispatcher: dispatch(command=SaveGameCommand(slot_id="slot_1"))
    Dispatcher->>Command: execute(context=context)
    Command->>Coord: save_game(slot_id="slot_1")
    Coord->>Core: save_slot(slot_id="slot_1", data=...)
    Coord-->>UI: Feedback / Modal update
```

---

## Consequences

### Positive
- **Drastic Reduction in File Size & Cognitive Complexity:** `gameplay_view.py` shrinks from >1,000 lines down to ~300 lines. Each coordinator remains compact (< 250 lines) adhering to the Single Responsibility Principle.
- **Interchangeable UI (`arcade.gui`-Ready):** Triggering an action via `arcade.gui.UIFlatButton`, menu click, or keyboard shortcut (`ESC`/`P`) uniformly produces a `GameCommand`.
- **High Testability:** Coordinators and commands can be tested in isolation using mocks without instantiating the entire `PACGameplayView`.
- **Consistent Layer Isolation:** Complies strictly with `ARC-LAY` (Core remains headless; Presentation encapsulates Arcade orchestration).

### Negative / Trade-offs
- **Additional Files:** Increases the module count under `src/pacframework/presentation/` (4 coordinators + command package).
- **Indirection:** Invocations pass through commands and coordinators instead of calling direct methods on `self`. This trade-off is well-justified by the resulting modularity and testability.
