---
id: SPEC-SESSION-022
title: "Scene-Bundle & Shared-Core Project Asset Layout"
type: general
status: completed
created: 2026-12-25
conversation_id: 29676cfd-c720-431b-a45a-1e53bd714e8d
target_specs:
  - SPEC-FW-PROJECT-LAYOUT
---

# SPEC-SESSION-022: Scene-Bundle & Shared-Core Project Asset Layout

## 1. Session Goal
Establish a scalable, high-cohesion project and asset directory standard (`SPEC-FW-PROJECT-LAYOUT`) designed for full Point & Click Adventure games with 50–100+ scenes. Define the canonical **Scene-Bundle + Shared-Core** structure, its `AssetConfig` defaults, recursive scene discovery, scene-local-first path resolution, distributed localization/Ink composition, and the resulting Scene Designer (`pacdesigner`) workflows in formal feature form.

## 2. Baseline Context (Current Limitations)
- **`AssetConfig` & `SceneLoader` (`src/pacframework/core/engine/asset_config.py`, `src/pacframework/core/json/loader.py`):**
  - Currently resolve scenes flat at `assets/data/scenes/<scene_id>.yaml` with no recursive zone/bundle discovery.
  - All visual assets (`assets/backgrounds/`, `assets/objects/`) are flat type-first directories, which degrade severely at 50–100 scenes (200–500+ parallax layer PNGs in a single directory).
- **`PACDesigner` (`src/pacdesigner/dialogs/scoped_asset_picker.py`, `new_scene_dialog.py`, `document_context.py`):**
  - `NewSceneDialog` and `Save Scene As...` target flat `assets/data/scenes/<scene_id>.yaml`.
  - `ScopedAssetPicker` defaults to flat `assets/backgrounds` or `assets/objects` regardless of the active scene, forcing manual folder navigation for every asset assignment.
- **`demo_game/`:**
  - Currently serves as a minimal framework verification harness and can be migrated cleanly to the new layout without backwards-compatibility shims.

## 3. Captured Requirements & Decisions
- **Scene Definition Filename:** Fixed canonical `scene.yaml` (also supporting `.yml`/`.json`) inside each Scene Bundle directory `assets/scenes/[<zone>/]<scene_id>/`.
- **Optional Transparent Zone Grouping:** Both `assets/scenes/<scene_id>/scene.yaml` and `assets/scenes/<zone>/<scene_id>/scene.yaml` are discovered recursively; `<zone>` is purely organizational and `scene_id` remains globally unique (`scene.id == parent_dir.name`).
- **Scene-Local-First Path Resolution:** Asset paths in `scene.yaml` resolve relative to `<scene_bundle_dir>/` first, then fall back to `<assets_dir>/` (e.g., `shared/...`). Moving a scene bundle between zones never breaks internal asset references.
- **Single Dedicated Specification:** All base layout, configuration, loader, localization/story, and Scene Designer impact features are defined cohesively in `docs/product/specs/fw/FW-PROJECT-LAYOUT.md` with `related_specs` cross-references.
- **Runtime vs. Pre-Production Separation:** `assets/` contains strictly runtime-ready data; non-runtime creative and pre-production artifacts (story, storyboard, puzzle graph, art bible, anchor images) live outside `assets/` in `doc/`.

## 4. Architecture & Documentation Impact Checklist (For Follow-Up Implementation Task)
- `docs/domain/glossary.md` — add `Scene Bundle`, `Shared Core`, and `Zone` to Ubiquitous Language.
- `src/pacframework/core/engine/asset_config.py` — update defaults to `scenes/` and `shared/` roots.
- `src/pacframework/core/json/loader.py` — recursive Scene Bundle discovery, `scene.id == parent.name` validation, global uniqueness check, and scene-local-first path resolution helper.
- `src/pacframework/core/i18n/` — merge `shared/i18n/<lang>/` with scene-local `scenes/**/<scene_id>/i18n/<lang>.yaml`.
- `src/pacframework/testing/` — update pytest content-validation plugin for Scene-Bundle + Shared-Core layout.
- `src/pacdesigner/` — grouped scene switcher, bundle-scaffolding `NewSceneDialog`, scene-scoped `ScopedAssetPicker` & `AudioPreviewPicker` with `shared/` quick-switch and scene-local path serialization.
- `demo_game/assets/` — migrate reference demo game to Scene-Bundle + Shared-Core layout.
- `docs/user/framework/` & `docs/user/designer/` — update quickstart and authoring guides.

## 5. Progress Log
- **2026-12-25:** Initialized `SPEC-SESSION-022` on branch `docs/spec-session-022-project-asset-layout`.
- **2026-12-25:** Locked 4 foundational architecture decisions with user (`scene.yaml`, optional `<zone>` grouping, scene-bundle-first path resolution, unified `FW-PROJECT-LAYOUT.md` spec).
- **2026-12-25:** Drafted `docs/product/specs/fw/FW-PROJECT-LAYOUT.md` (`F-FW-PROJECT-LAYOUT-001` through `F-FW-PROJECT-LAYOUT-007`) for interactive review.
- **2026-12-25:** Completed `/review-spec`: added `Scene Bundle`, `Shared Core`, and `Zone` to `docs/domain/glossary.md`; added optional scene-exclusive `sprites/` subfolder under `<scene_id>/`; tightened 0..1 Zone depth (`^[A-Za-z0-9_-]+$`), multi-format bundle conflict rejection, manifest-relative image resolution, and staged `Scene Debug View` bundle-dir resolution (`F-FW-PROJECT-LAYOUT-004-C-005`); promoted `FW-PROJECT-LAYOUT.md` and all 7 features + 27 constraints to `DEFINED` with synchronized SHA-256 hashes.
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-022`.
