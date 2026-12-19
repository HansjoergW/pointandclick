---
id: UG-FW-DEV-CAMERA
title: Virtual Viewport, Letterboxing & 2D Camera
type: userguide
status: active
description: Python developer guide for fixed virtual canvas letterboxing, 3-tier coordinate projection, smooth camera tracking, deadzones, clamping, and dynamic zoom.
tags: [userguide, framework, game-developer, viewport, camera, projection, letterboxing]
---

# Virtual Viewport, Letterboxing & 2D Camera

PACFramework renders all gameplay and UI on a fixed logical virtual canvas (e.g., `1920x1080`) so artwork, walkboxes, and HUD coordinates remain pixel-accurate across any display resolution or aspect ratio.

---

## 1. Virtual Canvas Resolution & Responsive Letterboxing

`ViewportManager.compute_letterbox_viewport` computes a centered `ViewportRect` (`x`, `y`, `width`, `height`, `scale`) using uniform scaling:

```text
scale = min(window_width / virtual_width, window_height / virtual_height)
```

- Window resizes and fullscreen toggles dynamically recompute the active `ViewportRect` without stretching pixel art.
- Non-positive window or virtual dimensions are handled defensively without division-by-zero errors, returning a safe fallback `ViewportRect`.

---

## 2. Three-Tier Coordinate Projection Pipeline

Pointer input and overlays transform deterministically across three spaces:

1. **Physical Window Space:** OS pixel coordinates from Arcade mouse events.
2. **Virtual Screen Space (GUI):** Screen-locked logical canvas coordinates (`[0, virtual_width]` × `[0, virtual_height]`) used for HUD hit-testing via `ViewportManager.screen_to_virtual` (with optional clamping) and inverse `ViewportManager.virtual_to_screen`.
3. **Scene World Space:** Scrollable, zoomable world coordinates managed by `GameplayViewportCoordinator`, which maintains separate GUI and world cameras and unprojects virtual screen clicks into scene world coordinates accounting for camera center and active zoom.

---

## 3. Smooth Camera Tracking, Deadzone & World-Bounds Clamping

In scenes whose `world_bounds` exceed the virtual canvas, `CameraController` tracks the player (or any `PositionalTarget`):

- **Smooth Follow & Deadzone:** Interpolates camera center toward the target at `lerp_speed` while remaining stationary as long as the target stays inside the configured `deadzone` (`Dimension`).
- **World-Bounds Clamping:** Strictly clamps camera center coordinates within `world_size` (accounting for viewport extent and zoom) so black voids outside the scene never appear.
- **Pixel Snapping:** Enabling `pixel_snap` snaps returned camera coordinates to whole integers to eliminate subpixel shimmering on pixel art.

---

## 4. Dynamic Camera Zoom & Narrative Camera Control

`CameraController` smoothly interpolates zoom over a requested duration and automatically recalculates world-bounds clamping limits for the zoomed viewport. Screen-to-world unprojection remains exact at every zoom level.

Trigger zoom transitions programmatically or from Ink scripts / Cutscene `ActionList`s via the `EventBus`:

```python
from pacframework.core.events import CameraResetRequestedEvent, CameraZoomRequestedEvent

context.event_bus.publish(
    event=CameraZoomRequestedEvent(zoom=1.5, duration=0.8)
)
context.event_bus.publish(
    event=CameraResetRequestedEvent(duration=0.6)
)
```

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-VIEWPORT-CAMERA-001` | [FW-VIEWPORT-CAMERA](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md) | `ViewportManager.compute_letterbox_viewport`, resize handling, and defensive fallback. |
| `F-FW-VIEWPORT-CAMERA-002` | [FW-VIEWPORT-CAMERA](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md) | `screen_to_virtual`, `virtual_to_screen`, and `GameplayViewportCoordinator` dual-camera unprojection. |
| `F-FW-VIEWPORT-CAMERA-003` | [FW-VIEWPORT-CAMERA](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md) | `CameraController` lerp tracking, deadzone, world-bounds clamping, and `pixel_snap`. |
| `F-FW-VIEWPORT-CAMERA-004` | [FW-VIEWPORT-CAMERA](../../../product/specs/fw/FW-VIEWPORT-CAMERA.md) | Dynamic camera zoom interpolation, `CameraZoomRequestedEvent`/`CameraResetRequestedEvent`, zoom-aware unprojection. |
