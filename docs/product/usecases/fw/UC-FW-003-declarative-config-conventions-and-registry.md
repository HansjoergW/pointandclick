---
id: UC-FW-003
title: Declarative Config, Asset Conventions & Custom Component Registry
type: usecase
status: approved
description: "Game Developer loads PACGameConfig from YAML/JSON, verifies convention-over-configuration AssetConfig resolution and explicit overrides, and registers a custom ComponentRegistry extension."
subsystem: pacframework
category: ENGINE_BOOTSTRAP_AND_SDK
actor: Game Developer
tags: [usecase, pacframework, e2e, sdk, bootstrap, config, registry]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_bootstrap_and_registry.py
  test_marker: UC-FW-003
---

# UC-FW-003: Declarative Config, Asset Conventions & Custom Component Registry

## Metadata
- **Category:** `ENGINE_BOOTSTRAP_AND_SDK`
- **Subsystem:** `pacframework`
- **Actor:** `Game Developer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated `tmp_path` sandbox with synthetic assets cloned via `create_synthetic_game_sandbox` and a declarative `game_config.yaml` written by `BootstrapAppDriver`.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: YAML Config Loading & Convention-Over-Configuration Resolution

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `write_config_file` | `format=yaml`, `assets_dir=synthetic_assets` (convention defaults) | `game_config.yaml` written to sandbox without explicit scene/item overrides. |
| 2 | `load_config_from_file` | `path=game_config.yaml` | `PACGameConfig.from_file` resolves `scenes_dir`, `items_file`, `player_sprite`, and `ink_story_file` automatically via conventions. |
| 3 | `boot_runtime` | Loaded `PACGameConfig` | `PACGameplayView` boots cleanly into `scene_primary` with resolved scenes and items. |

### Scenario B: Explicit Path Override & Custom Component Registration

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `load_config_from_file` | Explicit `scenes_dir` override | Explicit path override takes precedence over convention default. |
| 2 | `register_custom_component` | `registry=hotspot_action`, `prefix="custom:"` | Custom handler registers cleanly without modifying framework code and executes when dispatched. |

### Scenario C: Two-Button Interaction & Cursor Configuration

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `write_config_file` / `load_config_from_file` | `gameplay.interaction_mode`, `walk_to_on_look`, `fallback_look_payload`, `cursor` (`CursorConfig`) | `PACGameConfig` validates two-button gameplay settings and custom `CursorConfig` assets with integer `pivot_offset`. |

---

## 3. Boundary & Error Scenarios
- Loading a missing or malformed YAML/JSON config file raises a descriptive configuration error rather than failing silently.
- Registering a custom extension in a test does not leak state into subsequent tests (clean registry isolation).
