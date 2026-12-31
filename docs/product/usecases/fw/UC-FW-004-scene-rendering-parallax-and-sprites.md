---
id: UC-FW-004
title: Multi-Layer Scene Rendering, Parallax, Perspective Scaling & Sprites
type: usecase
status: approved
description: "Player traverses a scene with background, foreground, parallax layers, perspective scaling, and animated sprite manifests, verifying depth sorting, scale interpolation, and animation state transitions."
subsystem: pacframework
category: SCENE_RENDERING_AND_CAMERA
actor: Player
tags: [usecase, pacframework, e2e, player, rendering, parallax, sprites]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py
  test_marker: UC-FW-004
---

# UC-FW-004: Multi-Layer Scene Rendering, Parallax, Perspective Scaling & Sprites

## Metadata
- **Category:** `SCENE_RENDERING_AND_CAMERA`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox patched via `patch_scene_in_sandbox` to include a parallax layer alongside `scene_primary`'s background, foreground, perspective scaling (`y_near=80`, `y_far=110`), static/animated drawables, and `player.yaml` manifest.
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Perspective Scaling & Sprite Animation Transitions

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `query_player_state` | Initial spawn at `(540, 50)` + scaled parallax layer (`scale_x=1.5, scale_y=0.5, repeat_x=True, repeat_y=True`) | Headless `render_frame()` renders scaled/tiled parallax layers cleanly; player renders with near-horizon perspective scale (`scale_near`) and initial `wait`/`idle` action. |
| 2 | `click_world` | `x=190, y=108` (far alcove in walkbox) | Player switches to `walk_*` animation facing travel direction. |
| 3 | `advance_until` | `not is_player_moving` | Upon arrival near `y_far`, player perspective scale decreases smoothly toward `scale_far` and animation returns to `idle_*`/`wait_*`. |
| 4 | `advance_frames` | `count=30` | Stationary/looping scenery drawables (`stationary_entity_1`, `ellipse_entity`) advance animation frames cleanly without draw errors. |

---

## 3. Boundary & Error Scenarios
- Scene layers and drawables render in deterministic Z-order (background → parallax → Y-sorted entities/drawables → foreground) without mutating simulation state during `on_draw`.
- Entities with `visible_if` evaluating to `False` are excluded from active rendering.
- Player and animated/moving drawables default to `draw_shadow: false` and apply explicit per-scene `draw_shadow: true` (`F-FW-SCENE-RENDERING-004-C-006`).
