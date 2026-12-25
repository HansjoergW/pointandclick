---
id: UC-FW-013
title: Scene-Bundle and Shared-Core Project Asset Layout
type: usecase
status: approved
description: "Game Developer and Content Author organize a standalone game project using Scene Bundles and Shared Core, verifying AssetConfig defaults, 0..1 Zone discovery, scene-local-first path resolution, distributed i18n, pytest plugin validation, and Scene Designer picker/scaffolding ergonomics."
subsystem: pacframework
category: PROJECT_ASSET_LAYOUT
actor: Game Developer
tags: [usecase, pacframework, e2e, project-layout, scene-bundle, shared-core]
traceability:
  test_file: tests/functional/e2e/pacframework/test_project_layout_e2e.py
  test_marker: UC-FW-013
---

# UC-FW-013: Scene-Bundle and Shared-Core Project Asset Layout

## Metadata
- **Category:** `PROJECT_ASSET_LAYOUT`
- **Subsystem:** `pacframework`
- **Actor:** `Game Developer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated `tmp_path` standalone game project structured with `assets/config/game_config.yaml`, `assets/shared/` (`Shared Core`), and `assets/scenes/[<zone>/]<scene_id>/` (`Scene Bundle`).
- **Active Runtime Mode:** Headless `PACGameConfig`, `SceneLoader`, `SceneManager`, `LocalizationManager`, `pacframework.testing.validators_scenes`, and `pacdesigner` (`ProjectResolver`, `NewSceneDialog`, `ScopedAssetPicker`, `AudioPreviewPicker`).

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Canonical Layout, AssetConfig Defaults, Discovery & Scene-Local-First Resolution

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `create_scene_bundle_project` | `assets/config/`, `assets/shared/`, `assets/scenes/intro/`, `assets/scenes/town/saloon_int/` | `PACGameConfig.from_file` resolves `shared_dir`, `scenes_dir`, `items_file`, `player_sprite`, `ink_story_file`, and `i18n_dir` via convention defaults while respecting explicit overrides. |
| 2 | `discover_and_validate_bundles` | `SceneLoader.discover_scene_bundles` | Discovers both ungrouped (`zone=None`) and 1-level Zone (`zone="town"`) bundles, rejects mismatched `scene.id`, duplicate `scene_id`, multi-format bundles, and invalid Zone names. |
| 3 | `resolve_scene_local_and_shared_assets` | `PACGameConfig.resolve_scene_asset_path` | Resolves scene-local paths first, `shared/...` directly against `assets/shared/`, rejects `..` traversal escaping `assets_dir`, preserves references across Zone moves, and resolves staged previews against real `scene_bundle_dir`. |
| 4 | `verify_distributed_i18n_and_plugin` | `LocalizationManager`, `validate_scene_bundles`, `validate_i18n_parity` | Merges `shared/i18n/<lang>/` with `<scene_bundle>/i18n/<lang>.yaml` and validates bundles and distributed catalogs via the pytest plugin validators. |

### Scenario B: Scene Designer Discovery, Grouped Switcher & Scene-Scoped Pickers

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 5 | `discover_and_format_designer_bundles` | `ProjectResolver`, `NewSceneDialog` | Lists Zone-prefixed labels (`town / saloon_int`), populates `NewSceneDialog` Zone combobox, and rejects globally duplicate `Scene ID`s. |
| 6 | `pick_scene_and_shared_assets` | `ScopedAssetPicker`, `AudioPreviewPicker` | Defaults to active Scene Bundle subfolders (`backgrounds/`, `objects/`, `audio/`), toggles to `assets/shared/`, and serializes in-bundle paths as scene-local and external paths as `shared/...`. |
