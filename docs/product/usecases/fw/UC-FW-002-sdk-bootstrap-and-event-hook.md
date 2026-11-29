---
id: UC-FW-002
title: Game Developer SDK Bootstrap & EventBus Hook
type: usecase
status: approved
description: "Game Developer scaffolds a synthetic PACGameConfig, injects a custom EventBus subscriber, boots PACGameplayView via builders, and observes SceneChangedEvent on boot and scene transition."
subsystem: pacframework
category: ENGINE_BOOTSTRAP_AND_SDK
actor: Game Developer
tags: [usecase, pacframework, e2e, sdk, bootstrap, event-bus]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_sdk_bootstrap.py
  test_marker: UC-FW-002
---

# UC-FW-002: Game Developer SDK Bootstrap & EventBus Hook

## Metadata
- **Category:** `ENGINE_BOOTSTRAP_AND_SDK`
- **Subsystem:** `pacframework`
- **Actor:** `Game Developer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Empty `tmp_path` workspace where `BootstrapAppDriver` scaffolds synthetic game assets and constructs a `PACGameConfig` with `starting_scene="scene_primary"` and `initial_items=["key_secondary"]`.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Declarative Config, Custom EventBus Subscription & Scene Transition

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `scaffold_game_config` | `starting_scene=scene_primary`, `initial_items=[key_secondary]` | Synthetic `PACGameConfig` is constructed pointing to isolated sandbox assets. |
| 2 | `subscribe_event` | `event_type=SceneChangedEvent` | Custom game handler is registered on an injected `EventBus`. |
| 3 | `boot_runtime` | `GameContextBuilder` + `GameEnvironmentBuilder` | `PACGameplayView` boots into `scene_primary`, inventory contains `key_secondary`, and initial `SceneChangedEvent` is observed. |
| 4 | `transition_to_scene` | `scene_id=scene_secondary` | Active scene transitions to `scene_secondary` and the custom subscriber receives a second `SceneChangedEvent` for `scene_secondary`. |

---

## 3. Boundary & Error Scenarios
- Unsubscribing the returned callback prevents subsequent `SceneChangedEvent` notifications from reaching the removed handler.
- Window teardown closes the headless Arcade window cleanly without leaking OpenGL contexts.
