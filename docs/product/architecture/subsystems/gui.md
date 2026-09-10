---
id: ARC-PRESENTATION-GUI
title: Presentation GUI & UI Subsystem
type: architecture
status: approved
description: Architectural specification for the Priority UI Manager, UI element protocols, modal focus stack, and dual support for arcade.gui and custom canvas overlays.
tags: [architecture, subsystem, ui, gui, arcade-gui, priority-ui-manager, modal-stack]
---

# Subsystem: Presentation GUI & Priority UI Manager

## 1. Überblick & Motivation

Das **GUI Subsystem** der Presentation-Schicht orchestriert alle visuellen Benutzeroberflächen, HUD-Elemente, Menüleisten und modalen Fenster über dem Spielgeschehen.

### Kernziele der Architektur:
1. **Dual-GUI-Support (Custom Canvas & `arcade.gui`):** 
   - Entwickler können wahlweise Standard-Widgets aus **`arcade.gui`** (`UIFlatButton`, `UIBoxLayout`, Slider, Eingabefelder etc.) nutzen,
   - **Eigene Canvas-Renderings** (wie Retro-Pixel-Art Inventare, Sprechblasen, Action-Coins mit direkten Arcade-Draw-Calls) einbinden,
   - Oder beide Ansätze modular mischen.
2. **Entkopplung & Priority Layering (Z-Order):**
   - Benutzeroberflächen registrieren sich über ein einheitliches `UIElementProtocol` mit einer expliziten Priorität (`priority: int`).
   - Das Rendering und die Event-Propagierung erfolgen deterministisch von der höchsten zur niedrigsten Priorität.
3. **Modaler Focus Stack & Pause-Modus:**
   - Modale Dialoge (z. B. Speicher-/Ladedialog, Pause-Menü, Settings oder blockierende Ink-Dialoge) fangen Eingaben ab (`is_modal=True`, `blocks_input=True`).
   - Unterbrechbare Spielsysteme (Bewegung, Cutscenes, Szenen-Animationen) pausieren automatisch während aktiver Modals (`is_gameplay_paused()`).

---

## 2. Klassenstruktur & Komponenten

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

## 3. Standard-Prioritäten (Z-Order Hierarchie)

| Ebene / Komponente | Standard-Priorität | Modalität | Beschreibung |
| :--- | :--- | :--- | :--- |
| **System Modals** (`SaveLoadModalUI`, Confirmation Prompts) | `1000` | Ja (`is_modal=True`) | Höchste Ebene; überdeckt alles, pausiert Spiel. |
| **Narrative Dialoge** (`DefaultDialogUI`, Choice Prompts) | `500` | Optional / Konfigurierbar | Dialogboxen und Auswahlmöglichkeiten. |
| **Hover Menüs** (`DefaultMenuUI` Top Bar) | `200` | Nein | Menüleiste am oberen Bildschirmrand. |
| **Inventar** (`DefaultInventoryUI` Bottom Bar) | `100` | Nein | Inventarleiste am unteren Bildschirmrand. |
| **HUD / Action Coins** (Verb Coins, Tooltips) | `50` | Nein | Kontextsensitive HUD-Elemente im GUI-Space. |
| **Gameplay Scene** (`SceneSection`) | `0` | Nein | Basis-Rendering der Spielwelt (wird separat gerendert). |

---

## 4. Sequenzdiagramme: Event-Routing & Modal Stack

### 4.1 Input-Dispatching (Maus- & Tastatur-Events)

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler
    participant View as PACGameplayView
    participant UIMgr as PriorityUIManager
    participant Modal as SaveLoadModalUI (Prio 1000)
    participant InvUI as DefaultInventoryUI (Prio 100)
    participant Scene as SceneSection (World)

    Player->>View: on_mouse_press(screen_x, screen_y)
    View->>View: gui_x, gui_y = screen_to_gui(screen_x, screen_y)
    View->>UIMgr: dispatch_mouse_press(gui_x, gui_y, button, modifiers)
    
    alt Aktives Modal auf dem Modal Stack
        UIMgr->>Modal: on_mouse_press(gui_x, gui_y, button, modifiers)
        Modal-->>UIMgr: True (handled)
        UIMgr-->>View: True (Event konsumiert)
        Note over View,Scene: Keine Weitergabe an Inventar oder Szene!
    else Normales UI Layering (kein Modal)
        UIMgr->>InvUI: on_mouse_press(gui_x, gui_y, button, modifiers)
        alt Klick war im Inventar
            InvUI-->>UIMgr: True (handled)
            UIMgr-->>View: True
        else Klick außerhalb des Inventars
            InvUI-->>UIMgr: False (unhandled)
            UIMgr-->>View: False (UI nicht getroffen)
            View->>View: world_x, world_y = screen_to_world(screen_x, screen_y)
            View->>Scene: on_mouse_press(world_x, world_y)
        end
    end
```

---

### 4.2 Modal Dialog Lifecycle & Gameplay-Pause

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler (drückt ESC / Menü Save)
    participant View as PACGameplayView
    participant UIMgr as PriorityUIManager
    participant Modal as SaveLoadModalUI

    Player->>View: open_save_dialog()
    View->>UIMgr: push_modal(save_load_modal)
    UIMgr->>Modal: open(mode=SAVE)
    
    loop Pro Frame (on_update)
        View->>UIMgr: has_active_modal()
        UIMgr-->>View: True (Pausiere Gameplay)
        Note over View: Überspringe scene.update(), player.update(), cutscene.update()
        View->>UIMgr: update(delta_time)
        UIMgr->>Modal: update(delta_time)
    end

    Player->>Modal: Schließen / Speichern bestätigt
    Modal->>UIMgr: pop_modal()
    UIMgr-->>View: has_active_modal() == False
    Note over View: Gameplay läuft normal weiter
```

---

## 5. Dual-GUI Support (`arcade.gui` Integration)

Für Entwickler, die moderne Formulare, Buttons oder erweiterte Layouts mit `arcade.gui` erstellen möchten, stellt das Framework den `ArcadeGUIElement`-Adapter bereit:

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
        event = arcade.gui.events.UIMousePressEvent(self.ui_manager, x=x, y=y, button=button, modifiers=modifiers)
        return self.ui_manager.dispatch_ui_event(event)

    def close(self) -> None:
        self.is_visible = False
```

---

## 6. UI-Entkopplung via Game Command Pattern (`presentation.commands`)

Um Benutzeroberflächen (`arcade.gui`, Custom Canvas Overlays oder Menüleisten) vollständig von der internen Spiellogik der `PACGameplayView` und ihrer Coordinators zu entkoppeln, verwenden UI-Komponenten das **Command-Muster**:

```mermaid
graph LR
    UI["UI Element (Button / Key / Menu)"] -->|"dispatch(command)"| Dispatcher["CommandDispatcher"]
    Dispatcher -->|"execute(context)"| Command["GameCommand (e.g. SaveGameCommand)"]
    Command -->|"delegate"| Coord["Coordinator (e.g. SaveLoadCoordinator)"]
```

### Vorteile für UI-Autoren:
- **Keine Abhängigkeit zur View:** Ein Save-Button in einem `arcade.gui.UIBoxLayout` muss keine Methoden auf `PACGameplayView` aufrufen, sondern dispatcht lediglich `SaveGameCommand(slot_id="slot_1")`.
- **Wiederverwendbarkeit:** Dieselbe Aktion (`TogglePauseCommand`, `QuitGameCommand`, `LoadGameCommand`) kann gleichermaßen über ein In-Game-Menü, Hotkeys, die Top-Menüleiste oder Skripte gefeuert werden.

### Fester Katalog der Präsentations-Commands:
1. **Szenenwechsel:** `ChangeSceneCommand(target_scene: str, player_pos: Point | None = None)`
2. **Speichern & Laden:**
   - `SaveGameCommand(slot_id: str = "quicksave")`
   - `LoadGameCommand(slot_id: str = "quicksave")`
   - `OpenSaveDialogCommand()`
   - `OpenLoadDialogCommand()`
   - `CloseModalDialogCommand()`
3. **Spielsteuerung:**
   - `TogglePauseCommand()`
   - `ToggleFullscreenCommand()`
   - `QuitGameCommand(confirm: bool = False)`

---

## 7. Event-gestützte Entkopplung & Erweiterbarkeit (`presentation.events`)

Zusätzlich zu unidirektionalen Commands nutzt das GUI-Subsystem die zentrale **`EventBus`**-Infrastruktur (`pacframework.presentation.events`), um:
- **UI-Zustandsänderungen zu publizieren:** z. B. `PauseStateChangedEvent(is_paused=True)` informiert den Audio-Coordinator automatisch darüber, den Master-Bus zu muten, ohne dass die View oder der Pause-Dialog direkte Methoden aufrufen müssen.
- **Benutzer-Hooks zu ermöglichen:** Entwickler können z. B. auf `GameSavedEvent` reagieren, um eigene Benachrichtigungen (Toasts) oder Cloud-Syncs anzustoßen.
- **Entfernung von View-Middle-Man-Methoden:** Weder UI-Widgets noch Coordinators rufen Weiterleitungsmethoden auf `PACGameplayView` auf. Alle Interaktionen laufen entkoppelt über den `EventBus`.

---

## 8. HUD Edge-Hover Steuerung (`HUDVisibilityController`)

Um die Sichtbarkeit temporärer HUD-Leisten (obere Menüleiste, untere Inventarleiste) sauber von der View-Logik zu trennen, kapselt der **`HUDVisibilityController`** (`pacframework.presentation.ui.hud_visibility_controller`) die Koordinaten- und Schwellenwertprüfungen:
- **Obere Menüleiste (`menu_ui`):** Aktivierung bei Annäherung des Mauszeigers an den oberen Bildschirmrand (`top_trigger_y`), Ausblenden bei Unterschreiten der Hysterese-Kante (`top_hide_y`).
- **Untere Inventarleiste (`inventory_ui`):** Aktivierung bei Annäherung an den unteren Bildschirmrand (`bot_trigger_y`), Ausblenden bei Überschreiten von `bot_hide_y`.
- **Dialog-Unterdrückung:** Wenn ein blockierender Dialog aktiv ist (`dialog_ui.active`), wird die Inventarleiste automatisch deaktiviert, um Interaktionskonflikte zu vermeiden.

