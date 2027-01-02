---
id: SPEC-FW-UI-HUD
context_id: FW-UI-HUD
title: "Framework UI Layering, Built-In HUD, Modal Dialogs & Custom UI Hooks"
type: specification
status: ACTIVE
description: "Defines PriorityUIManager Z-ordering and input routing, modal focus stack with automatic gameplay pause, edge-hover HUD visibility control, built-in inventory/menu/dialogue/pause/save-load UI sections, and dual canvas plus arcade.gui extension hooks."
last_updated: 2027-01-02
tags: [specification, framework, ui, hud, modals, arcade-gui, protocols]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-NARRATIVE-CUTSCENES
---

# SPEC-FW-UI-HUD: Framework UI Layering, Built-In HUD, Modal Dialogs & Custom UI Hooks

## Context

### Scope & Boundaries
- **In Scope:** `PriorityUIManager` Z-order layering and event routing, modal focus stack (`push_modal`, `pop_modal`, `has_active_modal`) and gameplay pause integration, `HUDVisibilityController` edge-hover trigger/hysteresis zones and dialogue suppression, built-in HUD and modal overlays (`DefaultInventoryUI`, `InventoryLayout`, `DefaultMenuUI`, `DefaultDialogUI`, `DefaultCursorUI`, `PauseModalUI`, `SaveLoadModalUI`, `SaveSlotCard`), context-aware hover cursor rendering and world hotspot hover tooltips, scene debug overlay rendering (`SceneDebugRenderer`), and custom UI extensibility via `UIElementProtocol`, specialized `*UIProtocol` contracts (`CursorUIProtocol`), `UIContainer`, and `ArcadeGUIElement`.
- **Out of Scope:** Inventory data persistence and item-on-hotspot action rules (`SPEC-FW-INTERACTION-INVENTORY`), Ink knot evaluation and cutscene state machines (`SPEC-FW-NARRATIVE-CUTSCENES`), screen-to-GUI and screen-to-world coordinate projection math (`SPEC-FW-VIEWPORT-CAMERA`), and savegame file serialization format (covered by platform services specifications).

### Narrative Story
> **As a** game developer shipping a polished point-and-click adventure UI,
> **I want to** get ready-to-use HUD bars, dialogue boxes, and pause/save-load modals out of the box while retaining clean protocol hooks to replace any panel with custom canvas art or `arcade.gui` widgets,
> **So that** UI input never leaks into the game world and custom aesthetics require zero changes to `PACGameplayView`.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Assembles and registers default or custom UI components via `GameUIBuilder` and `GameEnvironmentBuilder`.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Supplies GUI-space coordinates (`screen_to_virtual`) for UI hit-testing independently of world camera pan and zoom.
- [SPEC-FW-INTERACTION-INVENTORY](./FW-INTERACTION-INVENTORY.md) — Supplies `InventoryManager` state, receives `ItemSelectedEvent` and `ItemCombinedEvent`, publishes `ClearSelectedItemRequestedEvent`, and executes `GameCommand` actions triggered by menu and modal buttons.
- [SPEC-FW-NARRATIVE-CUTSCENES](./FW-NARRATIVE-CUTSCENES.md) — Drives `DefaultDialogUI` via `DialogUIProtocol.show_dialog` and `on_advance` callbacks.

---

## Features

### F-FW-UI-HUD-001: Priority UI Layering & Event Consumption
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `c4c4e`

`PriorityUIManager` orchestrates all registered UI overlays by explicit integer priority, rendering bottom-to-top and dispatching mouse and keyboard input top-to-bottom with short-circuit consumption.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-001-C-001` | UI overlays register with `PriorityUIManager` conforming to `UIElementProtocol` (`priority`, `is_visible`, `is_modal`, `update`, `on_draw`, mouse and key event handlers). | `IMPLEMENTED` | `true` | `f577d` |
| `F-FW-UI-HUD-001-C-002` | `PriorityUIManager.draw` renders visible elements in ascending priority order (lowest to highest), while `dispatch_mouse_press`, `dispatch_mouse_release`, `dispatch_mouse_motion`, and `dispatch_key_press` iterate in descending priority order. | `IMPLEMENTED` | `true` | `f4344` |
| `F-FW-UI-HUD-001-C-003` | When a visible UI element returns `True` from an input handler, `PriorityUIManager` stops propagation immediately so clicks do not leak through to lower UI layers or `SceneSection`. | `IMPLEMENTED` | `true` | `64370` |

---

### F-FW-UI-HUD-002: Modal Focus Stack & Built-In System Modals
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `b13bc`

Modal overlays capture input exclusively via a managed focus stack and automatically pause background gameplay simulation while open, with built-in Pause and 10-slot Save/Load dialogs.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-002-C-001` | `PriorityUIManager` manages modal overlays via `push_modal`, `pop_modal`, and `has_active_modal`; when a modal is active, input dispatches exclusively to the topmost modal element. | `IMPLEMENTED` | `true` | `14580` |
| `F-FW-UI-HUD-002-C-002` | While `has_active_modal()` returns `True`, `PACGameplayView` pauses background gameplay updates (scene, player movement, cutscenes) while continuing to update and render the active modal UI. | `IMPLEMENTED` | `true` | `b4327` |
| `F-FW-UI-HUD-002-C-003` | Built-in `PauseModalUI` renders a modal pause overlay and dispatches gameplay control commands, while `SaveLoadModalUI` renders a 10-slot save/load grid (`SaveSlotCard`) supporting both save and load modes via `CommandDispatcher`. | `IMPLEMENTED` | `true` | `da3ef` |

---

### F-FW-UI-HUD-003: Edge-Hover HUD Visibility & Dialogue Suppression
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `55752`

`HUDVisibilityController` reveals and hides the top menu bar and bottom inventory bar based on pointer edge-hover trigger zones with hysteresis, automatically suppressing them during active dialogue.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-003-C-001` | Moving the pointer into the top trigger zone (`>= top_trigger_y`) reveals `DefaultMenuUI` and retreating below `top_hide_y` hides it; moving into the bottom trigger zone (`<= bot_trigger_y`) reveals `DefaultInventoryUI` and retreating above `bot_hide_y` hides it. | `IMPLEMENTED` | `true` | `3411a` |
| `F-FW-UI-HUD-003-C-002` | While a dialogue overlay is active (`dialog_ui.active`), `HUDVisibilityController` suppresses the hover-triggered HUD bars to prevent interaction overlap. | `IMPLEMENTED` | `true` | `58eac` |

---

### F-FW-UI-HUD-004: Built-In Inventory Bar, Menu Bar & Dialogue Overlays
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f1dc8`

The framework ships ready-to-use default HUD components for inventory slots, top menu actions, and narrative dialogue boxes that communicate reactively via `EventBus` and `CommandDispatcher`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-004-C-001` | `DefaultInventoryUI` computes slot bounds and hit-testing via `InventoryLayout`, renders collected item icons and hover tooltips, publishes `ItemSelectedEvent` on slot click, and clears active selection on `ClearSelectedItemRequestedEvent`. | `IMPLEMENTED` | `true` | `f3a4f` |
| `F-FW-UI-HUD-004-C-002` | `DefaultMenuUI` renders configurable top-bar menu actions and dispatches decoupled `GameCommand` objects through `CommandDispatcher` without referencing `PACGameplayView`. | `IMPLEMENTED` | `true` | `1fb97` |
| `F-FW-UI-HUD-004-C-003` | `DefaultDialogUI` renders speaker names and dialogue text overlays above the scene and invokes registered `on_advance` callbacks when the player advances or dismisses dialogue. | `IMPLEMENTED` | `true` | `70245` |
| `F-FW-UI-HUD-004-C-004` | When an Inventory Item (`A`) is already selected in `DefaultInventoryUI` and the player left-clicks a different Inventory Item (`B != A`), `DefaultInventoryUI` publishes `ItemCombinedEvent(source_item_id=A, target_item_id=B)` instead of switching selection; clicking `A` again, right-clicking, or clicking empty bar space deselects `A`. | `IMPLEMENTED` | `true` | `8e9de` |

---

### F-FW-UI-HUD-005: Dual Canvas & `arcade.gui` Extension Hooks
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `1d369`

Game developers can combine custom canvas-drawn overlays with `arcade.gui` widget trees and substitute any default UI section through protocol contracts and `GameUIBuilder`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-005-C-001` | `ArcadeGUIElement` adapts an `arcade.gui.UIManager` widget tree to `UIElementProtocol`, forwarding draw, update, mouse, and keyboard events within `PriorityUIManager` priority tiers. | `IMPLEMENTED` | `true` | `bc1b3` |
| `F-FW-UI-HUD-005-C-002` | Game projects can replace default UI panels with custom implementations conforming to `InventoryUIProtocol`, `MenuUIProtocol`, or `DialogUIProtocol` via `UIContainer` and `GameUIBuilder` without modifying `PACGameplayView`. | `IMPLEMENTED` | `true` | `9a9ad` |
| `F-FW-UI-HUD-005-C-003` | Requesting an unregistered or missing UI component raises `UIComponentNotFoundError(EngineError)`. | `IMPLEMENTED` | `true` | `189c0` |

---

### F-FW-UI-HUD-006: Scene Debug Overlay & Window Lifecycle Wiring
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `38f00`

Diagnostic geometry overlays and global window/modal lifecycle events are handled through dedicated presentation components without bloating `PACGameplayView`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-006-C-001` | `SceneDebugRenderer` renders walkbox polygons, hotspot regions, and obstacle footprints in world space when debug mode is active (`ToggleDebugModeRequestedEvent`). | `IMPLEMENTED` | `true` | `498ef` |
| `F-FW-UI-HUD-006-C-002` | `WindowLifecycleCoordinator` handles global window and modal lifecycle events (`ToggleFullscreenRequestedEvent`, `TogglePauseRequestedEvent`, `QuitGameRequestedEvent`, and dialog open/close requests) against the window and `PriorityUIManager`. | `IMPLEMENTED` | `true` | `79bc1` |

---

### F-FW-UI-HUD-007: Default Startup Main Menu View & Custom Replacement Hook
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `bcc5d`

The framework provides a standalone, minimal default startup `PACMainMenuView` (`arcade.View`) supporting Play, Load, Language cycling, and Quit, while exposing a clean protocol and builder hook so game projects can replace it with a fully custom view.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-007-C-001` | `PACMainMenuView` renders on the fixed virtual canvas via `ViewportManager` with optional declarative `main_menu.title` (falling back to `window.title`) and `main_menu.background_image`, exposing Play, Load, Language, and Quit actions via mouse and keyboard navigation. | `IMPLEMENTED` | `true` | `22b60` |
| `F-FW-UI-HUD-007-C-002` | Activating Play transitions into `PACGameplayView` via `on_play`, activating Load opens `SaveLoadModalUI` in `LOAD` mode and delegates confirmed slot selection to `on_load_slot(slot_id)` (with `ESCAPE` returning to the menu), and activating Quit invokes `on_quit` (or closes the active window). | `IMPLEMENTED` | `true` | `fbe01` |
| `F-FW-UI-HUD-007-C-003` | The Language action cycles through `LocalizationManager.get_available_languages()` via `set_language(...)`, refreshes menu button labels live, and is hidden when one or fewer languages are configured. | `IMPLEMENTED` | `true` | `82fac` |
| `F-FW-UI-HUD-007-C-004` | Game developers can replace `PACMainMenuView` with any custom `arcade.View` conforming to `MainMenuViewProtocol` through `GameEnvironmentBuilder.with_main_menu_view(main_menu_factory=...)` without modifying framework internals. | `IMPLEMENTED` | `true` | `1cc93` |

---

### F-FW-UI-HUD-008: Context-Aware Hover Cursor & World Hotspot Tooltip
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `bb29e`

Moving the pointer across the gameplay scene dynamically tracks the topmost active Hotspot, renders a context-aware cursor icon reflecting the resolved interaction verb or selected Inventory Item, and displays a lightweight world hover tooltip with optional LMB/RMB verb hints.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-UI-HUD-008-C-001` | `PACGameplayView` / `SceneSection` resolves the topmost active `HotspotModel` under the pointer on mouse motion (skipping hover updates and resetting to `default` cursor state while a modal overlay, active dialogue, or active cutscene ActionList is running) and computes the active cursor state (`default`, `walk`, `look`, `use`, `talk`, `exit`, or `item`): an active Inventory Item maps to `item`; a hovered Hotspot whose resolved primary action payload starts with `change_scene:` maps to `exit`, otherwise to its resolved primary verb (`talk`, `use`, `walk`, `look`); walkable ground outside Hotspots maps to `walk`, and non-walkable empty space maps to `default`. | `IMPLEMENTED` | `true` | `007bf` |
| `F-FW-UI-HUD-008-C-002` | `DefaultCursorUI` (conforming to `CursorUIProtocol` and registered at top visual priority in `PriorityUIManager`, remaining active in `Scene Debug View`) renders the configured custom cursor texture from `CursorConfig` (with integer `pivot_offset`) or a built-in programmatic vector fallback icon when no custom asset is configured, and renders the selected Inventory Item icon attached to the pointer when an item is active; when custom cursor rendering is active, the OS cursor is hidden over the gameplay canvas and restored when leaving or when `CursorConfig.enabled` is `False`. | `IMPLEMENTED` | `true` | `8104c` |
| `F-FW-UI-HUD-008-C-003` | When `CursorConfig.show_hover_tooltip` is `True` and the pointer hovers an active Hotspot (with no modal, dialogue, or cutscene ActionList active), `DefaultCursorUI` renders a viewport-clamped hover tooltip displaying the localized Hotspot `name` (`name_key` via `LocalizationManager`, falling back to `name`), or `"Use <Item> on <Hotspot>"` when an Inventory Item is selected, alongside optional compact LMB/RMB verb hints when `CursorConfig.show_verb_hints` is `True` in `two_button` mode. | `IMPLEMENTED` | `true` | `cb8bd` |
| `F-FW-UI-HUD-008-C-004` | Game developers can replace `DefaultCursorUI` with a custom implementation conforming to `CursorUIProtocol` through `UIContainer` and `GameUIBuilder` without modifying `PACGameplayView`. | `IMPLEMENTED` | `true` | `f97bd` |
| `F-FW-UI-HUD-008-C-005` | `CursorState` includes `GET` (`"get"`): hovering an active Hotspot whose resolved primary verb is `get` (and whose payload does not start with `change_scene:`) maps to `CursorState.GET`, rendering the configured `CursorConfig.get` texture or a built-in grab vector icon and displaying the `Get` LMB verb hint in `two_button` mode. | `DEFINED` | `false` | `46c45` |

---

## References

### Ref: Subsystem Architecture & Implementation
- [Presentation GUI & Priority UI Manager](../../architecture/subsystems/gui.md)
- [UI & Inventory Subsystem](../../architecture/subsystems/ui_and_inventory.md)
- Implementation: `src/pacframework/presentation/ui/manager.py`, `src/pacframework/presentation/ui/protocols.py`, `src/pacframework/presentation/ui/arcade_gui_element.py`, `src/pacframework/presentation/ui/hud_visibility_controller.py`, `src/pacframework/presentation/ui/inventory_ui.py`, `src/pacframework/presentation/ui/inventory_layout.py`, `src/pacframework/presentation/ui/menu_ui.py`, `src/pacframework/presentation/ui/dialog_ui.py`, `src/pacframework/presentation/ui/pause_dialog.py`, `src/pacframework/presentation/ui/save_load_dialog.py`
