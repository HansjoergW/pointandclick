---
id: UC-FW-001
title: Walkbox Navigation, Hotspot Interaction & Dialogue
type: usecase
status: approved
description: "Player clicks a walkable position to move across the scene, then clicks an NPC hotspot to walk to the entity and trigger modal Ink dialogue."
subsystem: pacframework
category: INTERACTION_AND_INVENTORY
actor: Player
tags: [usecase, pacframework, e2e, player, navigation, hotspot, dialogue]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_walk_and_interact.py
  test_marker: UC-FW-001
---

# UC-FW-001: Walkbox Navigation, Hotspot Interaction & Dialogue

## Metadata
- **Category:** `INTERACTION_AND_INVENTORY`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated `SyntheticGameFixture` sandbox loaded into `PACGameplayView` at `scene_primary` with `npc_character` patrolling inside the walkbox.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver` (or visible desktop window under `--game-headed --slowmo`).

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Walkbox Click, NPC Hotspot Arrival & Ink Dialogue

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `click_world` | `x=300, y=55` | Player initiates pathfinding movement toward the clicked walkbox coordinate. |
| 2 | `advance_until` | `not is_player_moving` | Player arrives within tolerance of `(300, 55)` and halts cleanly. |
| 3 | `click_hotspot` | `hotspot_id=npc_character` | Player begins walking toward the NPC interaction target. |
| 4 | `advance_until` | `is_dialog_active` | Upon arrival, `HotspotClickedEvent` resolves the NPC's default action and `DefaultDialogUI` displays modal dialogue text. |

---

## 3. Boundary & Error Scenarios
- Clicking outside the walkbox clamps the destination onto the nearest reachable walkbox boundary rather than stalling or raising an error.
- Advancing simulation deterministically via `advance_until` guarantees repeatable arrival timing without wall-clock sleeps.
