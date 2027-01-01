---
id: ARC-PRESENTATION-GUI
title: Presentation GUI & UI Subsystem
type: architecture
status: approved
description: Architectural specification for the Priority UI Manager, UI element protocols, modal focus stack, and dual support for arcade.gui and custom canvas overlays.
tags: [architecture, subsystem, ui, gui, arcade-gui, priority-ui-manager, modal-stack]
---

# Subsystem: Presentation GUI & Priority UI Manager

## 1. Overview & Motivation

The **GUI Subsystem** in the presentation layer orchestrates all visual interfaces, HUD elements, menu bars, and modal dialogues above the game world.

### Architectural Goals:
1. **Dual GUI Support (Custom Canvas & `arcade.gui`):**
   - Developers can use standard widgets from **`arcade.gui`** (`UIFlatButton`, `UIBoxLayout`, sliders, text inputs),
   - Render **custom canvas elements** (retro pixel art inventory bars, speech bubbles, action verb coins using direct Arcade drawing calls),
   - Or combine both approaches modularly.
2. **Decoupling & Priority Layering (Z-Order):**
   - User interfaces register via a unified `UIElementProtocol` with an explicit priority integer (`priority: int`).
   - Rendering and input event dispatch proceed deterministically from highest to lowest priority.
3. **Modal Focus Stack & Pause Handling:**
   - Modal dialogues (e.g. save/load screens, pause menus, settings panels, blocking Ink dialogues) capture input (`is_modal=True`).
   - Interruptible gameplay systems (movement, cutscenes, room animations) pause automatically while modals are active (`has_active_modal()`).

---

## 2. Class Hierarchy & Architecture

```mermaid
classDiagram
    class UIElementProtocol {
        <<protocol>>
        +int priority
        +bool is_visible
        +bool is_modal
        +update(delta_time: float) None
        +on_draw() None
        +on_mouse_press(x: float, y: float, button: int, modifiers: int) bool
        +on_mouse_release(x: float, y: float, button: int, modifiers: int) bool
        +on_mouse_motion(x: float, y: float, dx: float, dy: float) bool
        +on_key_press(symbol: int, modifiers: int) bool
    }

    class PriorityUIManager {
        -list~UIElementProtocol~ _elements
        -list~UIElementProtocol~ _modal_stack
        +register_element(element: UIElementProtocol) None
        +unregister_element(element: UIElementProtocol) None
        +push_modal(element: UIElementProtocol) None
        +pop_modal() UIElementProtocol
        +has_active_modal() bool
        +update(delta_time: float) None
        +draw() None
        +dispatch_mouse_press(x: float, y: float, button: int, modifiers: int) bool
        +dispatch_mouse_release(x: float, y: float, button: int, modifiers: int) bool
        +dispatch_mouse_motion(x: float, y: float, dx: float, dy: float) bool
        +dispatch_key_press(symbol: int, modifiers: int) bool
    }

    class ArcadeGUIElement {
        +arcade.gui.UIManager manager
        +int priority
        +bool is_visible
        +bool is_modal
        +add_widget(widget: UIWidget) None
    }

    class DefaultInventoryUI {
        +int priority
        +bool is_visible
        +bool is_modal
    }

    class DefaultMenuUI {
        +int priority
        +bool is_visible
        +bool is_modal
    }

    class DefaultDialogUI {
        +int priority
        +bool is_visible
        +bool is_modal
    }

    class SaveLoadModalUI {
        +int priority
        +bool is_visible
        +bool is_modal
    }

    UIElementProtocol <|.. ArcadeGUIElement : implements
    UIElementProtocol <|.. DefaultInventoryUI : implements
    UIElementProtocol <|.. DefaultMenuUI : implements
    UIElementProtocol <|.. DefaultDialogUI : implements
    UIElementProtocol <|.. SaveLoadModalUI : implements
    PriorityUIManager o-- UIElementProtocol : manages
```

---

## 3. Standard Priority Tiers (Z-Order Hierarchy)

| Tier / Component | Default Priority | Modality | Description |
| :--- | :--- | :--- | :--- |
| **System Modals** (`SaveLoadModalUI`, Confirmations) | `1000` | Yes (`is_modal=True`) | Topmost tier; renders over all elements, pauses gameplay. |
| **Narrative Dialogues** (`DefaultDialogUI`, Choice Prompts) | `500` | Configurable | Text dialogue boxes and branching choices. |
| **Hover Menus** (`DefaultMenuUI` Top Bar) | `200` | No | Edge-hover menu bar along the top screen boundary. |
| **Inventory** (`DefaultInventoryUI` Bottom Bar) | `100` | No | Edge-hover inventory bar along the bottom screen boundary. |
| **HUD / Action Coins** (Verb Coins, Tooltips) | `50` | No | Contextual HUD overlays in GUI space. |
| **Gameplay Scene** (`SceneSection`) | `0` | No | Base game world rendering (drawn separately). |

---

## 4. Sequence Diagrams: Event Routing & Modal Stack

### 4.1 Input Dispatching (Mouse & Keyboard Events)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Player
    participant View as PACGameplayView
    participant UIMgr as PriorityUIManager
    participant Modal as SaveLoadModalUI (Prio 1000)
    participant InvUI as DefaultInventoryUI (Prio 100)
    participant Scene as SceneSection (World)

    Player->>View: on_mouse_press(screen_x, screen_y)
    View->>View: gui_x, gui_y = screen_to_gui(screen_x, screen_y)
    View->>UIMgr: dispatch_mouse_press(gui_x, gui_y, button, modifiers)
    
    alt Active Modal on Modal Stack
        UIMgr->>Modal: on_mouse_press(gui_x, gui_y, button, modifiers)
        Modal-->>UIMgr: True (handled)
        UIMgr-->>View: True (Event consumed)
        Note over View,Scene: No propagation to inventory or scene!
    else Normal UI Layering (No Active Modal)
        UIMgr->>InvUI: on_mouse_press(gui_x, gui_y, button, modifiers)
        alt Click was inside inventory
            InvUI-->>UIMgr: True (handled)
            UIMgr-->>View: True
        else Click was outside inventory
            InvUI-->>UIMgr: False (unhandled)
            UIMgr-->>View: False (UI not hit)
            View->>View: world_x, world_y = screen_to_world(screen_x, screen_y)
            View->>Scene: on_mouse_press(world_x, world_y)
        end
    end
```

---

### 4.2 Modal Dialogue Lifecycle & Gameplay Pause

```mermaid
sequenceDiagram
    autonumber
    actor Player as Player (ESC / Menu Save)
    participant View as PACGameplayView
    participant UIMgr as PriorityUIManager
    participant Modal as SaveLoadModalUI

    Player->>View: open_save_dialog()
    View->>UIMgr: push_modal(save_load_modal)
    UIMgr->>Modal: open(mode=SAVE)
    
    loop Each Frame (on_update)
        View->>UIMgr: has_active_modal()
        UIMgr-->>View: True (Pause gameplay)
        Note over View: Skip scene.update(), player.update(), cutscene.update()
        View->>UIMgr: update(delta_time)
        UIMgr->>Modal: update(delta_time)
    end

    Player->>Modal: Close / Confirm Save
    Modal->>UIMgr: pop_modal()
    UIMgr-->>View: has_active_modal() == False
    Note over View: Gameplay resumes
```

---

## 5. Dual GUI Support (`arcade.gui` Integration)

For interfaces built using `arcade.gui` widgets and layouts, the framework provides the `ArcadeGUIElement` adapter:

```python
import arcade.gui
from pacframework.presentation.ui.protocols import UIElementProtocol


class CustomSettingsDialog:
    """Example settings dialog built on arcade.gui wrapped in UIElementProtocol."""

    def __init__(self, *, priority: int = 1000) -> None:
        self.priority = priority
        self.is_visible = False
        self.is_modal = True
        self.ui_manager = arcade.gui.UIManager()

        # Build layout
        self.layout = arcade.gui.UIBoxLayout()
        button = arcade.gui.UIFlatButton(text="Resume Game", width=200)
        button.on_click = lambda event: self.close()
        self.layout.add(button)
        self.ui_manager.add(arcade.gui.UIAnchorWidget(child=self.layout))

    def on_draw(self) -> None:
        if self.is_visible:
            self.ui_manager.draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> bool:
        if not self.is_visible:
            return False
        # Forward event into arcade.gui widget tree
        event = arcade.gui.events.UIMousePressEvent(
            self.ui_manager, x=x, y=y, button=button, modifiers=modifiers
        )
        return self.ui_manager.dispatch_ui_event(event)

    def close(self) -> None:
        self.is_visible = False
```

---

## 6. UI Decoupling via Game Command Pattern (`presentation.commands`)

To decouple interface components (`arcade.gui`, custom canvas overlays, menu bars) from `PACGameplayView` internals, UI elements emit commands:

```mermaid
graph LR
    UI["UI Element (Button / Key / Menu)"] -->|"dispatch(command)"| Dispatcher["CommandDispatcher"]
    Dispatcher -->|"execute(context)"| Command["GameCommand (e.g. SaveGameCommand)"]
    Command -->|"delegate"| Coord["Coordinator (e.g. SaveLoadCoordinator)"]
```

### Benefits for UI Developers:
- **No View Dependency:** A button in an `arcade.gui.UIBoxLayout` dispatches `SaveGameCommand(slot_id="slot_1")` without inspecting or referencing `PACGameplayView`.
- **Reusability:** The same command (`TogglePauseCommand`, `QuitGameCommand`, `LoadGameCommand`) fires identically from in-game menus, hotkeys, top menu bars, or scripts.

### Presentation Commands Catalog:
1. **Scene Transitions:** `ChangeSceneCommand(target_scene: str, player_pos: Point | None = None)`
2. **Saving & Loading:**
   - `SaveGameCommand(slot_id: str = "quicksave")`
   - `LoadGameCommand(slot_id: str = "quicksave")`
   - `OpenSaveDialogCommand()`
   - `OpenLoadDialogCommand()`
   - `CloseModalDialogCommand()`
3. **Gameplay Lifecycle:**
   - `TogglePauseCommand()`
   - `ToggleFullscreenCommand()`
   - `QuitGameCommand(confirm: bool = False)`

---

## 7. Event-Driven Decoupling (`core.events`)

In addition to unidirectional commands, the GUI subsystem leverages the central `EventBus`:
- **Publishing State Changes:** e.g. `PauseStateChangedEvent(is_paused=True)` informs the audio coordinator to mute the master bus without tight coupling.
- **Custom Extensibility Hooks:** Game code can subscribe to events like `GameSavedEvent` to trigger toast notifications or cloud synchronizations.
- **Elimination of View Middlemen:** UI components and coordinators communicate directly via the typed event bus.

---

## 8. HUD Edge-Hover Control (`HUDVisibilityController`)

The `HUDVisibilityController` (`pacframework.presentation.ui.hud_visibility_controller`) manages screen-edge hover detection:
- **Top Menu Bar (`menu_ui`):** Reveals when the cursor reaches `top_trigger_y`; hides when retreating below `top_hide_y`.
- **Bottom Inventory Bar (`inventory_ui`):** Reveals when approaching `bot_trigger_y`; hides when retreating above `bot_hide_y`.
- **Dialogue Suppression:** When a dialogue is active (`dialog_ui.active`), the inventory bar suppresses automatically to avoid interaction overlap.

---

## 9. Context-Aware Hover Cursor & World Tooltip (`DefaultCursorUI`)

- **`CursorUIProtocol` & `DefaultCursorUI`** (`pacframework.presentation.ui.cursor_ui`): Registered at top visual priority (`priority=1000`) in `PriorityUIManager`, remaining active in `Scene Debug View` (`allow_menu=False`) while returning `False` from all input handlers so clicks route unobstructed.
- **Hover Resolution (`PACGameplayView`):** On `on_mouse_motion`, resolves the topmost active `HotspotModel` (suppressed and reset to `"default"` during modals, active dialogue, or active cutscenes) and derives `CursorState` (`"item"`, `"exit"` for `change_scene:` primary payloads, `"talk"`, `"use"`, `"walk"`, `"look"`, `"default"`).
- **OS Cursor & Substitution:** Hides the OS cursor over the gameplay canvas while custom cursor rendering is active and restores it on `on_mouse_leave`, `on_hide_view`, or when `CursorConfig.enabled=False`. Replaceable via `UIContainer.cursor_ui` or `GameEnvironmentBuilder.with_cursor_ui(...)`.
