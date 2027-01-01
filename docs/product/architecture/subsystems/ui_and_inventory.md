---
id: ARC-UI-AND-INVENTORY
title: Ui And Inventory
type: architecture
status: approved
description: Architecture specification for Ui And Inventory.
tags: [architecture, subsystem, ui, and, inventory]
---

# Subsystem: UI Containers, Inventory & Menu Overlay

## 1. Overview & Motivation

The **UI & Inventory Subsystem** orchestrates static on-screen interface elements positioned independently of camera pans and room transitions:
- **UIContainer Pattern:** Decouples modal UI components (dialogues, menus, inventory) from `PACGameplayView`. Each UI component conforms to a defined interface protocol (`*UIProtocol`).
- **Inventory Management:** Tracks collected items, tooltip descriptions, and item selection state (`InventoryManager` + `ItemModel`).
- **Hover-Triggered Bars:** Menu and inventory bars slide into view when the mouse cursor enters the top or bottom viewport trigger margins.

```mermaid
graph TD
    subgraph CoreInventory ["1. Headless Inventory Engine (core/inventory/)"]
        ItemModel["ItemModel (ID, Name, Description, Icon)"]
        StateModel["InventoryStateModel (Collected Items)"]
        Manager["InventoryManager (add_item, has_item, remove_item)"]
    end

    subgraph UIProtocols ["2. UI Protocol Interfaces (presentation/ui/protocols.py)"]
        Container["UIContainer"]
        InvProto["InventoryUIProtocol"]
        MenuProto["MenuUIProtocol"]
        DialogProto["DialogUIProtocol"]
    end

    subgraph PresentationSections ["3. Arcade UI Sections (presentation/ui/)"]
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

## 2. UIContainer & Dependency Injection

To enable display-free unit testing and facilitate interchangeable UI implementations, `GameEnvironmentBuilder` registers all overlay panels with the `PriorityUIManager`. `PACGameplayView` holds no direct references to concrete UI components, delegating control to `HUDVisibilityController` and coordinating EventBus handlers:

```python
# Presentation UI bundling, HUD Controller & PresentationContext
presentation = PresentationContext(
    ui_manager=ui_manager,
    hud_controller=hud_controller,
    camera_controller=camera_controller,
)

# Injection into gameplay view
view = PACGameplayView(
    context=context,
    presentation=presentation,
)
```

---

## 3. Edge-Hover Mechanism & Reactivity

Screen edge hover detection for the top menu bar and bottom inventory bar is encapsulated entirely in `HUDVisibilityController`. It suppresses both bars while modal dialogues or options menus are active:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Mouse Movement
    participant View as PACGameplayView
    participant Ctrl as HUDVisibilityController
    participant InvUI as DefaultInventoryUI
    participant MenuUI as DefaultMenuUI

    Player->>View: on_mouse_motion(x, y)
    View->>Ctrl: on_mouse_motion(virtual_x, virtual_y)
    alt Dialog active
        Ctrl->>MenuUI: enabled = False
        Ctrl->>InvUI: enabled = False
    else Mouse at top screen edge (y >= top_trigger_y)
        Ctrl->>MenuUI: enabled = True (Menu slides in)
    else Mouse leaves top edge
        Ctrl->>MenuUI: enabled = False (Menu closes)
    end

    alt Mouse at bottom screen edge (y <= bot_trigger_y)
        Ctrl->>InvUI: enabled = True (Inventory opens)
    else Mouse leaves bottom edge
        Ctrl->>InvUI: enabled = False (Inventory closes)
    end
```

### Event-Driven Item Selection (`ItemSelectedEvent`)
Selection and deselection of inventory items occur reactively via the `EventBus`:
- `DefaultInventoryUI` publishes `ItemSelectedEvent(item_id="...")` when clicking an inventory slot item.
- `SceneSection` subscribes to `ItemSelectedEvent` and tracks active selection state locally.
- `InteractionCoordinator` publishes `ClearSelectedItemRequestedEvent()`, instructing `DefaultInventoryUI` to clear selection.
- No direct coupling (`self.scene_section.get_selected_item = self.inventory_ui.get_selected_item`) exists inside `PACGameplayView`.

---

## 4. Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/inventory/models.py` | `ItemModel`, `InventoryStateModel` | Pydantic definitions for items and player inventory. |
| **Core** | `core/inventory/inventory_manager.py` | `InventoryManager` | Headless item addition, removal, and queries. |
| **Presentation** | `presentation/ui/protocols.py` | `InventoryUIProtocol`, `MenuUIProtocol`, `DialogUIProtocol`, `CursorUIProtocol` | Decoupled interfaces for all UI panels and hover cursor overlays. |
| **Presentation** | `presentation/ui/container.py` | `UIContainer` | Bundles UI sections (`inventory_ui`, `dialog_ui`, `menu_ui`, `cursor_ui`) for injection into gameplay views. |
| **Presentation** | `presentation/ui/cursor_ui.py` | `DefaultCursorUI` | Top-priority non-blocking hover cursor, held-item icon, and viewport-clamped world tooltip overlay (active in `Scene Debug View`). |
| **Presentation** | `presentation/ui/hud_visibility_controller.py` | `HUDVisibilityController` | Controls edge-hover visibility for top menu and bottom inventory bars. |
| **Presentation** | `presentation/ui/inventory_ui.py` | `DefaultInventoryUI` | Arcade Section for the inventory bar with slots, tooltips, item combining, and RMB `ItemExaminedEvent` dispatch. |
| **Presentation** | `presentation/ui/menu_ui.py` | `DefaultMenuUI` | Arcade Section for the top menu bar (options, pause, quit). |
| **Presentation** | `presentation/ui/pause_dialog.py` | `PauseModalUI` | Modal UI overlay pausing gameplay. |
| **Presentation** | `presentation/ui/save_load_dialog.py` | `SaveLoadModalUI` | Modal overlay for savegame management (saving/loading). |
| **Presentation** | `presentation/ui/dialog_ui.py` | `DefaultDialogUI` | Arcade Section for dialogue textboxes and branching choices. |
| **Debug** | `debug/ui_overlay.py` | `UILayoutOverlay` | Visualizes UI click targets and slot bounding boxes. |
