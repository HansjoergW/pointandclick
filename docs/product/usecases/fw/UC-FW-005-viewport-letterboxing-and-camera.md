---
id: UC-FW-005
title: Virtual Viewport Letterboxing, Window Resize & 2D Camera Controls
type: usecase
status: approved
description: "Player resizes the window to non-16:9 aspect ratios, clicks through letterboxed/pillarboxed coordinates, and observes 2D camera follow, zoom, and scene-boundary clamping."
subsystem: pacframework
category: SCENE_RENDERING_AND_CAMERA
actor: Player
tags: [usecase, pacframework, e2e, player, viewport, camera, resize]
traceability:
  test_file: tests/functional/e2e/pacframework/test_e2e_fw_viewport_and_camera.py
  test_marker: UC-FW-005
---

# UC-FW-005: Virtual Viewport Letterboxing, Window Resize & 2D Camera Controls

## Metadata
- **Category:** `SCENE_RENDERING_AND_CAMERA`
- **Subsystem:** `pacframework`
- **Actor:** `Player`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/fw/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Isolated synthetic sandbox loaded into `PACGameplayView` with virtual resolution `640x360` (16:9).
- **Active Runtime Mode:** Headless `arcade.Window(visible=False)` with `HeadlessAudioDriver`.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Letterboxing & Pillarboxing on Window Resize

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `resize_window` | `width=640, height=480` (4:3) | `ViewportRect` computes vertical letterboxing (`y > 0`, preserving 16:9 aspect ratio). |
| 2 | `click_world` | `x=300, y=55` | Screen-to-world unprojection maps the letterboxed screen click accurately to `(300, 55)`; player walks to `(300, 55)`. |
| 3 | `resize_window` | `width=960, height=360` (ultrawide) | `ViewportRect` computes horizontal pillarboxing (`x > 0`, preserving 16:9 aspect ratio). |

### Scenario B: Camera Zoom, Follow & Clamping

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `request_camera_zoom` | `zoom=1.5` | `CameraController` zooms in while clamping camera center strictly within scene bounds. |
| 2 | `request_camera_reset` | default | Camera resets cleanly to `zoom=1.0` and default scene framing. |

---

## 3. Boundary & Error Scenarios
- Clicking inside black letterbox bars outside the active viewport clamps coordinates cleanly without crashing.
- Camera never pans outside the scene background boundaries regardless of player proximity to edges.
