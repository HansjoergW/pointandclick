---
id: UC-FW-011
title: Savegame Slot Persistence, State Restoration & Runtime i18n Switching
type: usecase
status: approved
description: "Player modifies game state (position, scene, inventory, Ink flags), saves to a slot, mutates state further, reloads the slot to verify full restoration, and switches runtime i18n languages with fallback resolution."
subsystem: pacframework
category: SAVEGAME_AND_I18N
actor: Player
tags: [usecase, pacframework, e2e, player, savegame, i18n, localization]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py
  test_marker: UC-FW-011
---

# UC-FW-011: Savegame Slot Persistence, State Restoration & Runtime i18n Switching

## Metadata
- **Category:** `SAVEGAME_AND_I18N`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox with `tmp_path` save directory and `add_i18n_to_sandbox` providing `en` (default) and `de` YAML translation catalogs (including a partial key in `de` to test fallback to `en`).
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Savegame Roundtrip & Full State Restoration

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `click_world` | `x=300, y=55` + `advance_until` arrival | Player moves to `(300, 55)` in `scene_primary`. |
| 2 | `save_to_slot` | `slot=1` | Save file and metadata are written inside isolated `tmp_path` save directory. |
| 3 | `transition_to_scene` | `scene_id=scene_secondary` | Active scene changes to `scene_secondary`. |
| 4 | `load_from_slot` | `slot=1` | Runtime restores `scene_primary`, player position `(300, 55)`, inventory, and Ink state cleanly. |

### Scenario B: Runtime i18n Language Switching & Fallback

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `switch_language` | `lang=de` | Localized strings resolve in German and registered language-change listeners fire. |
| 2 | `resolve_translation` | Key missing from `de` but present in `en` | Falls back deterministically to default language (`en`) rather than crashing. |

---

## 3. Boundary & Error Scenarios
- Loading an empty or non-existent save slot fails gracefully without corrupting current runtime state.
- Switching to an unsupported language code falls back cleanly or raises a controlled validation error without crashing the UI.
