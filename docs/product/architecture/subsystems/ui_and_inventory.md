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

Um Unit-Tests ohne Display zu ermöglichen und UI-Elemente austauschbar zu machen, bündelt der `UIContainer` alle Overlays:

```python
# Presentation UI Bundling
ui_container = UIContainer(
    inventory_ui=DefaultInventoryUI(inventory_manager),
    menu_ui=DefaultMenuUI(),
    dialog_ui=DefaultDialogUI(),
)

# Übergabe an den Spiel-View
view = PACGameplayView(config, ui_container=ui_container)
```

---

## 3. Hover-Bar Einblendmechanismus

```mermaid
sequenceDiagram
    autonumber
    actor Player as Spieler-Mausbewegung
    participant View as PACGameplayView
    participant InvUI as DefaultInventoryUI
    participant MenuUI as DefaultMenuUI

    Player->>View: on_mouse_motion(x, y)
    alt Maus ist am oberen Bildschirmrand (y > screen_h - threshold)
        View->>MenuUI: enabled = True (Leiste fährt ein)
    else Maus verlässt oberen Rand
        View->>MenuUI: enabled = False (Leiste schließt)
    end

    alt Maus ist am unteren Bildschirmrand (y < threshold)
        View->>InvUI: enabled = True (Inventar öffnet sich)
    else Maus verlässt unteren Rand
        View->>InvUI: enabled = False (Inventar schließt)
    end
```

---

## 4. Schichten-Zuordnung

| Schicht | Modul | Klasse | Verantwortung |
| :--- | :--- | :--- | :--- |
| **Core** | `core/inventory/models.py` | `ItemModel`, `InventoryStateModel` | Pydantic-Definition für Gegenstände und Spielerinventar. |
| **Core** | `core/inventory/inventory_manager.py` | `InventoryManager` | Headless Hinzufügen, Entfernen und Abfragen von Gegenständen. |
| **Presentation** | `presentation/ui/protocols.py` | `InventoryUIProtocol`, `MenuUIProtocol`, `DialogUIProtocol` | Entkoppelte Interfaces für alle UI-Panels. |
| **Presentation** | `presentation/ui/container.py` | `UIContainer` | Bündelt alle UI-Sections zur Injektion in Gameplay-Views. |
| **Presentation** | `presentation/ui/inventory_ui.py` | `DefaultInventoryUI` | Arcade Section für die Inventar-Leiste mit Slots und Tooltips. |
| **Presentation** | `presentation/ui/menu_ui.py` | `DefaultMenuUI` | Arcade Section für das Top-Menü (Optionen, Pause, Quit). |
| **Presentation** | `presentation/ui/pause_dialog.py` | `PauseModalUI` | Modales UI-Overlay zum Pausieren des Spielgeschehens. |
| **Presentation** | `presentation/ui/save_load_dialog.py` | `SaveLoadModalUI` | Modales Overlay zur Savegame-Verwaltung (Speichern/Laden). |
| **Presentation** | `presentation/ui/dialog_ui.py` | `DefaultDialogUI` | Arcade Section für Textboxen und Verzweigungs-Dialoge. |
| **Debug** | `debug/ui_overlay.py` | `UILayoutOverlay` | Visualisiert UI-Klickbereiche und Slot-Bounding-Boxen. |
