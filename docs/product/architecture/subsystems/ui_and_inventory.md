---
id: ARC-UI-AND-INVENTORY
title: Ui And Inventory
type: architecture
status: approved
description: Architecture specification for Ui And Inventory.
tags: [architecture, subsystem, ui, and, inventory]
---

# Subsystem: UI Containers, Inventory & Menu Overlay

## 1. Überblick & Motivation

Das **UI & Inventory Subsystem** orchestriert alle statischen Bildschirmelemente, die unabhängig von Kamerafahrten und Szenenwechseln über dem Spielgeschehen liegen:
- **UIContainer Pattern:** Entkoppelt modale UI-Komponenten (Dialoge, Menüs, Inventar) von der eigentlichen `PACGameplayView`. Jede UI-Komponente implementiert ein klares Protokoll (`*UIProtocol`).
- **Inventory Management:** Verwaltung von eingesammelten Gegenständen, Tooltip-Beschreibungen und Item-Auswahl (`InventoryManager` + `ItemModel`).
- **Hover-Triggered Bars:** Menü- und Inventarleisten blenden sich automatisch ein, wenn sich der Mauszeiger an den oberen bzw. unteren Bildschirmrand bewegt.

```mermaid
graph TD
    subgraph CoreInventory["1. Headless Inventory Engine (core/inventory/)"]
        ItemModel["ItemModel (ID, Name, Description, Icon)"]
        StateModel["InventoryStateModel (Collected Items)"]
        Manager["InventoryManager (add_item, has_item, remove_item)"]
    end

    subgraph UIProtocols["2. UI Protocol Interfaces (presentation/ui/protocols.py)"]
        Container["UIContainer"]
        InvProto["InventoryUIProtocol"]
        MenuProto["MenuUIProtocol"]
        DialogProto["DialogUIProtocol"]
    end

    subgraph PresentationSections["3. Arcade UI Sections (presentation/ui/)"]
        InvUI["DefaultInventoryUI (Bottom Bar, Slots, Drag)"]
        MenuUI["DefaultMenuUI (Top Bar, Save/Load, Settings)"]
        DialogUI["DefaultDialogUI (Choice Box, Text)"]
    end

    ItemModel --> Manager
    StateModel --> Manager
    Manager --> InvUI
    Container --> InvProto
    Container --> MenuProto
    Container --> DialogProto
    InvProto <|-- InvUI
    MenuProto <|-- MenuUI
    DialogProto <|-- DialogUI
```

---

## 2. Der UIContainer & Dependency Injection

Um Unit-Tests ohne Display zu ermöglichen und UI-Elemente austauschbar zu machen, registriert der `GameEnvironmentBuilder` alle Overlays im `PriorityUIManager`. Die `PACGameplayView` hält keine direkten UI-Referenzen mehr, sondern delegiert die Steuerung an `HUDVisibilityController` und koordinierende EventBus-Handler:

```python
# Presentation UI Bundling & HUD Controller
hud_controller = HUDVisibilityController(
    menu_ui=menu_ui,
    inventory_ui=inventory_ui,
    is_dialog_active_fn=lambda: dialog_ui.is_visible,
    virtual_height=config.virtual_height,
)

# Übergabe an den Spiel-View
view = PACGameplayView(
    context=context,
    ui_manager=ui_manager,
    hud_controller=hud_controller,
    camera_controller=camera_controller,
)
```

---

## 3. Hover-Bar Einblendmechanismus & Reaktivität

Die Rand-Hover-Erkennung für das obere Menü und die untere Inventarleiste ist vollständig in den `HUDVisibilityController` ausgelagert. Dieser unterdrückt die Leisten automatisch, sobald ein modaler Dialog aktiv ist.

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler-Mausbewegung
    participant View as PACGameplayView
    participant Ctrl as HUDVisibilityController
    participant InvUI as DefaultInventoryUI
    participant MenuUI as DefaultMenuUI

    Player->>View: on_mouse_motion(x, y)
    View->>Ctrl: on_mouse_motion(virtual_x, virtual_y)
    alt Dialog aktiv
        Ctrl->>MenuUI: enabled = False
        Ctrl->>InvUI: enabled = False
    else Maus am oberen Bildschirmrand (y >= top_trigger_y)
        Ctrl->>MenuUI: enabled = True (Leiste fährt ein)
    else Maus verlässt oberen Rand
        Ctrl->>MenuUI: enabled = False (Leiste schließt)
    end

    alt Maus am unteren Bildschirmrand (y <= bot_trigger_y)
        Ctrl->>InvUI: enabled = True (Inventar öffnet sich)
    else Maus verlässt unteren Rand
        Ctrl->>InvUI: enabled = False (Inventar schließt)
    end
```

### Event-gesteuerte Item-Auswahl (`ItemSelectedEvent`)
Die Auswahl und Abwahl von Inventargegenständen erfolgt reaktiv über den `EventBus`:
- `DefaultInventoryUI` publiziert `ItemSelectedEvent(item_id="...")` bei Klick auf ein Slot-Item.
- `SceneSection` lauscht auf `ItemSelectedEvent` und speichert die aktuelle Auswahl lokal.
- `InteractionCoordinator` publiziert `ClearSelectedItemRequestedEvent()`, woraufhin `DefaultInventoryUI` die Auswahl aufhebt.
- Keine direkte Kopplung (`self.scene_section.get_selected_item = self.inventory_ui.get_selected_item`) in `PACGameplayView`.

---

## 4. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/inventory/models.py` | `ItemModel`, `InventoryStateModel` | Pydantic-Definition für Gegenstände und Spielerinventar. |
| **Core** | `core/inventory/inventory_manager.py` | `InventoryManager` | Headless Hinzufügen, Entfernen und Abfragen von Gegenständen. |
| **Presentation** | `presentation/ui/protocols.py` | `InventoryUIProtocol`, `MenuUIProtocol`, `DialogUIProtocol` | Entkoppelte Interfaces für alle UI-Panels. |
| **Presentation** | `presentation/ui/container.py` | `UIContainer` | Bündelt alle UI-Sections zur Injektion in Gameplay-Views. |
| **Presentation** | `presentation/ui/hud_visibility_controller.py` | `HUDVisibilityController` | Steuert das automatische Ein- und Ausblenden von Menü und Inventar bei Rand-Hover. |
| **Presentation** | `presentation/ui/inventory_ui.py` | `DefaultInventoryUI` | Arcade Section für die Inventar-Leiste mit Slots und Tooltips. |
| **Presentation** | `presentation/ui/menu_ui.py` | `DefaultMenuUI` | Arcade Section für das Top-Menü (Optionen, Pause, Quit). |
| **Presentation** | `presentation/ui/pause_dialog.py` | `PauseModalUI` | Modales UI-Overlay zum Pausieren des Spielgeschehens. |
| **Presentation** | `presentation/ui/save_load_dialog.py` | `SaveLoadModalUI` | Modales Overlay zur Savegame-Verwaltung (Speichern/Laden). |
| **Presentation** | `presentation/ui/dialog_ui.py` | `DefaultDialogUI` | Arcade Section für Textboxen und Verzweigungs-Dialoge. |
| **Debug** | `debug/ui_overlay.py` | `UILayoutOverlay` | Visualisiert UI-Klickbereiche und Slot-Bounding-Boxen. |
