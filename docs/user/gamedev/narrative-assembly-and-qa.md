---
id: UG-GD-NARRATIVE-QA
title: Narrative, Scene Assembly & QA
type: userguide
status: active
description: How to assemble Scene Bundles in PAC Scene Designer, compose distributed Ink scripts, author localization catalogs, and validate the game with PACFramework's pytest plugin.
tags: [userguide, gamedev, scene-assembly, ink, i18n, qa]
---

# Narrative, Scene Assembly & QA (Phases 6 & 7)

Once assets for a Zone or Vertical Slice are produced, Phase 6 assembles interactive `Scene Bundle`s and Ink narratives, and Phase 7 validates localization, schema integrity, and end-to-end playability.

---

## 1. Phase 6 — Scene Assembly (`scene.yaml` & `pacdesigner`)

1. **Create or Scaffold the Scene Bundle:**
   - Open `.\run_designer.cmd` and use **File → New Scene... (`Ctrl+N`)** with `Zone` + `Scene ID`, or scaffold `assets/scenes/<zone>/<scene_id>/scene.yaml` directly from `scene_brief.md` via `scene-assembler`.
   - On save, `pacdesigner` writes `assets/scenes/<zone>/<scene_id>/scene.yaml` and creates `backgrounds/` and `objects/`.
2. **Assign Scene-Local & Shared Assets:**
   - `ScopedAssetPicker` opens directly in `<scene_bundle_dir>/backgrounds`, `objects`, or `sprites` with one-click switching to `assets/shared/`.
   - Assets inside the bundle serialize cleanly as scene-local paths (`backgrounds/l1_sky.png`, `objects/props.yaml`); shared assets serialize as `shared/...`.
3. **Visual Authoring on the 3-Pane Canvas:**
   - Sculpt `Walkbox` polygons (`DR-001`, `DR-007` integer `PixelPolygon`), `Hotspot` polygons + `walk_to` points, `drawbox` bounds, perspective scaling (`y_near`/`y_far`), positional audio emitters, and **Cutscene Sequencer** `ActionList` timelines.
4. **Immediate Live Testing (`Scene Debug View`):**
   - Launch **Preview** inside `pacdesigner` (or `poetry run pac preview --project . --scene <scene_id>`) with injected Ink flags and inventory items to verify walkability, parallax depth, and cutscenes before touching other Scenes.

---

## 2. Phase 6 — Distributed Ink Narrative (`story.ink` → `main_story.json`)

1. **Global State (`assets/shared/story/common.ink`):**
   - Declares all `VAR has_item_<id>` (`DR-006`) and global story flags from `doc/02_puzzles/state_flags.md`, plus shared fallback knots (`fallback_look`, `fallback_use_item`).
2. **Scene-Local Knots (`assets/scenes/<zone>/<scene_id>/story.ink`):**
   - Contains every `=== <scene_id>_<hotspot>_<verb> ===` knot referenced by `scene.yaml` Hotspots and cutscenes, voiced according to `doc/01_story/characters/*.md`.
3. **Root Entrypoint (`assets/shared/story/main.ink`):**
   - Includes `common.ink` and each Scene's `story.ink` via standard Ink `INCLUDE` directives, then compiles to `assets/shared/story/main_story.json` via `inklecate` (planned `pac story compile`).

---

## 3. Phase 7 — Distributed Localization (`i18n`), Automated QA & Playtesting

### Distributed Localization Catalogs
- **Global strings** (UI labels, verbs, inventory item names): `assets/shared/i18n/<lang>/common.yaml` + `assets/shared/i18n/i18n_manifest.yaml`.
- **Scene-local strings** (Hotspot display names, scene-specific lines): `assets/scenes/[<zone>/]<scene_id>/i18n/<lang>.yaml`.
- `LocalizationManager` merges both automatically at runtime (`F-FW-PROJECT-LAYOUT-005`).

### Automated Content Validation (`pytest`)
Run the built-in PACFramework validation suite against your game root:

```powershell
poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=.
```

This automatically verifies:
- `PACGameConfig` validity and `AssetConfig` paths
- Recursive Scene Bundle discovery, `scene.id == bundle_dir.name`, global `scene_id` uniqueness, and single-format integrity
- Scene-local and `shared/` asset path existence (backgrounds, object sheets, sprites, audio)
- `DR-006` inventory ↔ Ink variable parity and Ink knot reachability
- Distributed `i18n` catalog completeness

### Production Tracking & Golden-Path Playtest (`doc/06_production/`)
- Update `doc/06_production/asset_tracker.md` per Scene (`Brief` → `Art` → `Scene YAML` → `Ink` → `Cutscenes` → `i18n` → `QA`).
- Execute `doc/06_production/playtest_walkthrough.md` end-to-end via `.\run_game.cmd` to confirm zero softlocks, clean save/load restoration, and polished pacing.

---

## 4. Phases 6–7 Exit Gate

- [ ] All Scenes in the Zone/Vertical Slice run cleanly in `Scene Debug View` and full `run_game`.
- [ ] `main_story.json` compiles with 0 errors and all Hotspot `ink:` payloads resolve.
- [ ] `poetry run pytest -p pacframework.testing.pytest_plugin --pac-game-root=.` passes with 0 failures.
- [ ] `asset_tracker.md` and `playtest_walkthrough.md` are verified and up to date.
