---
id: UG-FW-DEV-UI
title: UI Layering, Built-In HUD, Modals & Custom Hooks
type: userguide
status: active
description: Python developer guide for PriorityUIManager Z-ordering, modal focus stacks, edge-hover HUD visibility, built-in UI overlays, ArcadeGUIElement, and debug rendering.
tags: [userguide, framework, game-developer, ui, hud, modals, arcade-gui]
---

# UI Layering, Built-In HUD, Modals & Custom Hooks

PACFramework provides a layered, priority-ordered UI stack with built-in adventure HUD components and clean protocol hooks for custom canvas or `arcade.gui` overlays.

---

## 1. Priority UI Layering & Event Consumption

`PriorityUIManager` manages all UI overlays implementing `UIElementProtocol` (`priority`, `is_visible`, `is_modal`, `update`, `on_draw`, mouse and key handlers):
- **Rendering:** Draws visible elements in **ascending** `priority` order (bottom-to-top).
- **Input Routing:** Dispatches `dispatch_mouse_press`, `dispatch_mouse_release`, `dispatch_mouse_motion`, and `dispatch_key_press` in **descending** `priority` order (top-to-bottom).
- **Short-Circuit Consumption:** Returning `True` from any visible element's input handler halts propagation immediately so clicks never leak through to lower UI panels or `SceneSection`.

---

## 2. Modal Focus Stack & Built-In System Modals

`PriorityUIManager` manages modal overlays through `push_modal`, `pop_modal`, and `has_active_modal`:
- While a modal is active, input dispatches exclusively to the topmost modal element.
- While `has_active_modal()` is `True`, `PACGameplayView` automatically pauses background gameplay updates (scene, player movement, cutscenes) while continuing to update and render the modal.
- **Built-In Modals:**
  - `PauseModalUI`: Modal pause overlay dispatching gameplay control commands.
  - `SaveLoadModalUI`: 10-slot save/load grid (`SaveSlotCard`) operating in save or load mode via `CommandDispatcher`.

---

## 3. Edge-Hover HUD Visibility & Dialogue Suppression

`HUDVisibilityController` keeps the viewport uncluttered during exploration using hysteresis zones:
- Moving the pointer into the top trigger zone (`>= top_trigger_y`) reveals `DefaultMenuUI`; retreating below `top_hide_y` hides it.
- Moving into the bottom trigger zone (`<= bot_trigger_y`) reveals `DefaultInventoryUI`; retreating above `bot_hide_y` hides it.
- While a dialogue overlay is active (`dialog_ui.active`), both hover-triggered HUD bars are automatically suppressed.

---

## 4. Built-In Inventory Bar, Menu Bar & Dialogue Overlays

Out-of-the-box HUD sections communicate reactively through `EventBus` and `CommandDispatcher`:
- **`DefaultInventoryUI`:** Computes slot geometry and hit-testing via `InventoryLayout`, draws collected item icons and tooltips, publishes `ItemSelectedEvent` on slot click, and clears selection on `ClearSelectedItemRequestedEvent`.
- **`DefaultMenuUI`:** Renders top-bar actions and dispatches decoupled `GameCommand` objects via `CommandDispatcher`.
- **`DefaultDialogUI`:** Displays localized speaker labels and dialogue text above the scene and invokes `on_advance` callbacks when the player advances or dismisses dialogue.

---

## 5. Dual Canvas & `arcade.gui` Extension Hooks

Combine custom canvas-drawn panels with `arcade.gui` widget trees or replace any default UI section without modifying `PACGameplayView`:
- **`ArcadeGUIElement`:** Adapts an `arcade.gui.UIManager` widget tree to `UIElementProtocol` so widgets participate natively in `PriorityUIManager` Z-order tiers and event consumption.
- **Protocol Substitution:** Supply custom implementations of `InventoryUIProtocol`, `MenuUIProtocol`, or `DialogUIProtocol` through `UIContainer` and `GameUIBuilder`. Requesting an unregistered UI component raises `UIComponentNotFoundError(EngineError)`.

---

## 6. Scene Debug Overlay & Window Lifecycle Wiring

- **`SceneDebugRenderer`:** Draws walkbox polygons, hotspot regions, and obstacle footprints in world space whenever debug mode is toggled (`ToggleDebugModeRequestedEvent`, default `F3`).
- **`WindowLifecycleCoordinator`:** Handles global window and modal lifecycle events (`ToggleFullscreenRequestedEvent`, `TogglePauseRequestedEvent`, `QuitGameRequestedEvent`, and dialog open/close requests) against the Arcade window and `PriorityUIManager`.

---

## 7. Startup Main Menu View & Custom Replacement (`PACMainMenuView`)

- **`PACMainMenuView`:** Standalone `arcade.View` rendered on the fixed virtual canvas (`ViewportManager`) with optional declarative `main_menu.title` and `main_menu.background_image` from `PACGameConfig`.
- **Built-In Actions:** **Play** (transitions to `PACGameplayView` with the shared `GameContext`), **Load** (opens embedded `SaveLoadModalUI` in `LOAD` mode; `ESCAPE` returns to the menu), **Language** (cycles through `LocalizationManager.get_available_languages()` with live label refresh; hidden when `<= 1` language is configured), and **Quit**.
- **Full Replacement Hook:** Implement `MainMenuViewProtocol` on any custom `arcade.View` and register a `MainMenuViewFactory` via `GameEnvironmentBuilder.create(config=config).with_main_menu_view(main_menu_factory=...).build_start_view()`.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-UI-HUD-001` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | `PriorityUIManager`, `UIElementProtocol`, ascending draw / descending input short-circuiting. |
| `F-FW-UI-HUD-002` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | Modal focus stack, automatic gameplay pause, `PauseModalUI`, and `SaveLoadModalUI`. |
| `F-FW-UI-HUD-003` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | `HUDVisibilityController` edge-hover trigger/hysteresis zones and dialogue suppression. |
| `F-FW-UI-HUD-004` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | Built-in `DefaultInventoryUI`, `DefaultMenuUI`, and `DefaultDialogUI` reactive sections. |
| `F-FW-UI-HUD-005` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | `ArcadeGUIElement`, `*UIProtocol` substitution via `UIContainer`/`GameUIBuilder`, `UIComponentNotFoundError`. |
| `F-FW-UI-HUD-006` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | `SceneDebugRenderer` world geometry overlay and `WindowLifecycleCoordinator`. |
| `F-FW-UI-HUD-007` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | Default startup `PACMainMenuView` (Play, Load, Language, Quit) and `MainMenuViewProtocol` replacement hook. |
| `F-FW-UI-HUD-008` | [FW-UI-HUD](../../../product/specs/fw/FW-UI-HUD.md) | Context-aware `DefaultCursorUI` (`CursorUIProtocol`), viewport-clamped hover tooltips, and custom cursor substitution. |

---

## Context-Aware Hover Cursor & Custom `CursorUIProtocol`

- `DefaultCursorUI` (`pacframework.presentation.ui.cursor_ui`) is registered automatically at top visual priority (`priority=1000`) in `PriorityUIManager` (including in `Scene Debug View`) and never blocks mouse/keyboard input.
- `PACGameplayView.on_mouse_motion` resolves the hovered `HotspotModel`, suppresses hover updates during modals, dialogue, or active cutscenes, and updates `cursor_ui.set_cursor_state(state=..., hover=...)` and `set_pointer_position(position=Point(...))`.
- Replace `DefaultCursorUI` with a custom `CursorUIProtocol` implementation via `UIContainer(cursor_ui=...)` or `GameEnvironmentBuilder.create(config=cfg).with_cursor_ui(cursor_ui=my_cursor).build()`.
