---
id: REQ-REQ-072-CAMERA-EFFECTS-AND-ZOOMING
title: Req-072-Camera-Effects-And-Zooming
type: requirement
status: approved
description: Requirements specification for Req-072-Camera-Effects-And-Zooming.
tags: [requirements, product, req-072-camera-effects-and-zooming]
---

# REQ-072: Dynamic Camera Effects, Zooming & Narrative Control

## metadata
- **Status:** APPROVED
- **Category:** FUNCTIONAL
- **Reference PRD:** [docs/mvpgame/mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)

---

## 1. Description
The 2D Point & Click Adventure engine requires dynamic camera zooming capabilities (close-ups for dialogue, wide shots for scenic reveals) and screen shake effects. These effects must be controllable both declaratively via cutscene sequences (`CutsceneRunner`) and dynamically from Ink narrative scripts (`InkRunner` events). The GUI (dialogue box, menu bar, inventory) must remain screen-locked and unaffected by world camera zoom.

## 2. Acceptance Criteria
- [ ] **AC-1 (CameraController Zoom Interpolation):** `CameraController` supports smooth zoom transitions towards a target zoom factor (`zoom_to(target_zoom, duration)` or `lerp_zoom(target_zoom, speed)`).
- [ ] **AC-2 (Dynamic Visible Bounds & Clamping):** World bounds clamping accounts for the current zoom factor:
  $$\text{visible\_width} = \frac{\text{viewport\_width}}{\text{zoom}}, \quad \text{visible\_height} = \frac{\text{viewport\_height}}{\text{zoom}}$$
- [ ] **AC-3 (Accurate Input Projection):** Screen-to-world coordinate transformations accurately project mouse clicks into world space under arbitrary zoom levels:
  $$\text{world\_x} = \text{cam\_x} + \frac{\text{gui\_x} - \text{virtual\_width}/2}{\text{zoom}}$$
  $$\text{world\_y} = \text{cam\_y} + \frac{\text{gui\_y} - \text{virtual\_height}/2}{\text{zoom}}$$
- [ ] **AC-4 (Cutscene Actions):** `CutsceneStepModel` supports `camera_zoom` (with `zoom`, `duration`, `target_entity_id`) and `camera_reset` (with `duration`).
- [ ] **AC-5 (Ink Story Events):** Ink scripts can trigger narrative camera zoom events (`// EVENT: CAMERA_ZOOM(zoom, duration, target)` and `// EVENT: CAMERA_RESET(duration)`).
- [ ] **AC-6 (GUI Camera Decoupling):** `gui_camera` remains unaffected by world zoom, ensuring UI elements maintain native sharpness and screen positioning.

## 3. Boundary & Non-Functional Constraints
- **Frame-rate Independence:** Zoom interpolation must use delta time (`dt`).
- **Headless Compatibility:** All camera mathematics and cutscene step parsing must be testable without an active GPU window context.
