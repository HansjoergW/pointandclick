---
id: UC-FW-006
title: Walkbox Clamping, Obstacle Detour Pathfinding & Autonomous Movement
type: usecase
status: approved
description: "Player clicks outside the walkbox and across blocking obstacles to verify clamping and A* detours, triggers a walk-to scene transition to an EntranceModel, and observes autonomous patrol and ellipse NPC movement."
subsystem: pacframework
category: NAVIGATION_AND_MOVEMENT
actor: Player
tags: [usecase, pacframework, e2e, player, navigation, pathfinding, movement]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_navigation_and_movement.py
  test_marker: UC-FW-006
---

# UC-FW-006: Walkbox Clamping, Obstacle Detour Pathfinding & Autonomous Movement

## Metadata
- **Category:** `NAVIGATION_AND_MOVEMENT`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox patched via `patch_scene_in_sandbox` to include a blocking drawable (`blocks_movement: true`) inside `scene_primary`'s walkbox, alongside `patrol_entity`, `ellipse_entity`, and `exit_to_secondary` transition hotspot.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Out-of-Bounds Clamping & Obstacle Detour A*

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `click_world` | `x=300, y=280` (above walkbox top edge) | Target clamps onto nearest reachable walkbox boundary; player walks to clamped boundary and halts. |
| 2 | `click_world` | Coordinate on opposite side of blocking obstacle | A* routes player around obstacle footprint without intersecting the blocked area. |

### Scenario B: Autonomous Patrol/Ellipse Controllers & Walk-To Scene Transition

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `advance_frames` | `count=45` | `patrol_entity` advances along patrol waypoints and `ellipse_entity` orbits smoothly along its ellipse trajectory. |
| 2 | `click_hotspot` | `hotspot_id=exit_to_secondary` | Player walks to `walk_to` target and transitions to `scene_secondary`, spawning at the matching `EntranceModel` position. |

---

## 3. Boundary & Error Scenarios
- Clicking directly inside a `blocks_movement: true` obstacle footprint clamps the destination outside the obstacle before computing the A* path.
- Rapid successive walkbox clicks replace the active path cleanly without teleporting the player.
