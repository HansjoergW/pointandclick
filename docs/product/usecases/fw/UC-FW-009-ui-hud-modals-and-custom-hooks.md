---
id: UC-FW-009
title: Built-In HUD, Modal Input Blocking & Custom UI Hooks
type: usecase
status: approved
description: "Player opens built-in modal HUD overlays (dialog, pause menu) verifying priority input blocking, and Game Developer registers a custom UI element through GameUIBuilder."
subsystem: pacframework
category: UI_AND_HUD
actor: Player
tags: [usecase, pacframework, e2e, player, sdk, ui, hud, modals]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_ui_and_hud.py
  test_marker: UC-FW-009
---

# UC-FW-009: Built-In HUD, Modal Input Blocking & Custom UI Hooks

## Metadata
- **Category:** `UI_AND_HUD`
- **Subsystem:** `pacframework`
- **Actor:** `Player` *(plus `Game Developer` custom UI hook scenario)*
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox loaded into `PACGameplayView` with built-in `DefaultDialogUI`, `DefaultInventoryUI`, and `DefaultMenuUI` registered in `PriorityUIManager`.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Priority Modal Input Blocking (`DefaultMenuUI` & `DefaultDialogUI`)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `press_key` | `ESCAPE` | `DefaultMenuUI` opens as a gameplay-pausing modal overlay (`is_menu_open == True`). |
| 2 | `click_world` | `x=300, y=55` | Scene click is blocked by modal overlay; `is_player_moving` remains `False`. |
| 3 | `press_key` | `ESCAPE` | `DefaultMenuUI` closes; subsequent `click_world(300, 55)` moves the player normally. |

### Scenario B: Custom UI Element Registration (`Game Developer`)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `register_custom_ui` | Custom `ArcadeGUIElement` via `GameUIBuilder` | Custom element receives priority input/update lifecycle alongside built-in HUD components. |

### Scenario C: Startup Main Menu & Custom View Replacement (`Player` & `Game Developer`)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `boot_start_view` | `MainMenuConfig(title=...)` | Headless window displays `PACMainMenuView` with configured title and Play/Load/Language/Quit actions. |
| 2 | `click_main_menu_button` | `action_id="language"` | Active locale cycles (`en` → `de`) and menu labels refresh live. |
| 3 | `click_main_menu_button` / `press_main_menu_key` | `action_id="load"`, then `ESCAPE` | Embedded `SaveLoadModalUI` opens in `LOAD` mode and closes back to the main menu on `ESCAPE`. |
| 4 | `click_main_menu_button` | `action_id="play"` | Transitions to `PACGameplayView` preserving the shared `GameContext` and selected language (`de`). |
| 5 | `boot_start_view` | `main_menu_factory=CustomStartupMenuView` | Custom `arcade.View` replaces `PACMainMenuView` cleanly via `GameEnvironmentBuilder.with_main_menu_view`. |

### Scenario D: Context-Aware Hover Cursor, Tooltip & Custom Substitution

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `hover_hotspot` | `hotspot_id=door_primary` | `DefaultCursorUI` updates cursor state (`exit`/primary verb) and renders hover tooltip lines. |
| 2 | `hover_world` | Walkable ground, then non-walkable space | Cursor state transitions to `walk` on walkable ground and `default` on non-walkable space. |
| 3 | `press_key` / `hover_hotspot` | `P` (Pause modal open), hover `door_primary` | Modal suppresses hover updates and resets cursor state to `default` with empty tooltip. |
| 4 | `leave_window` | — | `DefaultCursorUI` marks pointer outside window and restores OS cursor visibility. |
| 5 | `boot_runtime_with_custom_cursor` | `RecordingCustomCursorUI` | Custom `CursorUIProtocol` substitutes `DefaultCursorUI` via `GameEnvironmentBuilder.with_cursor_ui`. |

---

## 3. Boundary & Error Scenarios
- Opening and closing modals repeatedly never leaves `PriorityUIManager` stuck in a gameplay-paused state.
- High-priority UI overlays consume mouse clicks before lower-priority HUD bars or scene hotspots.
- In `DefaultInventoryUI`, left-clicking a second Inventory Item while one is already selected publishes `ItemCombinedEvent` instead of switching selection (verified end-to-end in `UC-FW-007`).
