---
id: SPEC-FW-VIEWPORT-CAMERA
context_id: FW-VIEWPORT-CAMERA
title: "Framework Virtual Viewport, Letterboxing & 2D Camera System"
type: specification
status: ACTIVE
description: "Defines fixed virtual canvas resolution, responsive letterbox/pillarbox scaling, 2D camera follow/deadzone/world clamping, dynamic zoom, and three-tier screen-to-world coordinate projection."
last_updated: 2026-11-29
tags: [specification, framework, viewport, camera, resolution, projection, letterboxing]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-NAVIGATION-MOVEMENT
---

# SPEC-FW-VIEWPORT-CAMERA: Framework Virtual Viewport, Letterboxing & 2D Camera System

## Context

### Scope & Boundaries
- **In Scope:** Virtual design resolution (`ResolutionConfig`), responsive letterbox/pillarbox `ViewportRect` computation (`ViewportManager`), dual-camera separation (world camera vs. screen-locked UI camera via `GameplayViewportCoordinator`), smooth camera follow with deadzone, world-bounds clamping, pixel snapping, dynamic zoom/reset (`CameraController`), and three-tier coordinate projection (physical window <-> virtual canvas <-> scene world space).
- **Out of Scope:** Configuration file loading (`SPEC-FW-ENGINE-BOOTSTRAP`), parallax layer definitions and sprite drawing (`SPEC-FW-SCENE-RENDERING`), and pathfinding or movement execution (`SPEC-FW-NAVIGATION-MOVEMENT`).

### Narrative Story
> **As a** player or game developer running an adventure across different display resolutions and aspect ratios,
> **I want** the game to preserve its exact virtual aspect ratio via letterboxing, smoothly track the player within scene bounds, support cinematic zoom, and accurately map pointer clicks to UI and world coordinates,
> **So that** pixel art remains crisp without distortion and point-and-click interactions stay pixel-accurate on any monitor.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Supplies `ResolutionConfig`, `WindowConfig`, and camera zoom/reset events on the `EventBus`.
- [SPEC-FW-SCENE-RENDERING](./FW-SCENE-RENDERING.md) — Supplies scene `WorldBoundsModel` dimensions and parallax layers scrolled by the camera.
- [SPEC-FW-NAVIGATION-MOVEMENT](./FW-NAVIGATION-MOVEMENT.md) — Consumes unprojected world coordinates from mouse clicks to dispatch player pathfinding.

---

## Features

### F-FW-VIEWPORT-CAMERA-001: Virtual Canvas Resolution & Responsive Letterboxing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e5526`

The engine renders all gameplay and UI onto a fixed logical virtual canvas and scales it uniformly inside any physical window aspect ratio using centered letterboxing or pillarboxing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-VIEWPORT-CAMERA-001-C-001` | `ViewportManager.compute_letterbox_viewport` computes a centered `ViewportRect` (`x`, `y`, `width`, `height`, `scale`) using uniform scale `min(window_width / virtual_width, window_height / virtual_height)` to preserve aspect ratio without stretching. | `IMPLEMENTED` | `true` | `59707` |
| `F-FW-VIEWPORT-CAMERA-001-C-002` | Window resize events and fullscreen toggles recalculate the active `ViewportRect` dynamically so UI and gameplay remain properly centered and scaled. | `IMPLEMENTED` | `true` | `6caa2` |
| `F-FW-VIEWPORT-CAMERA-001-C-003` | Non-positive window or virtual dimensions are handled defensively without division-by-zero errors, returning a safe fallback `ViewportRect`. | `IMPLEMENTED` | `true` | `f5c6a` |

---

### F-FW-VIEWPORT-CAMERA-002: Three-Tier Coordinate Projection Pipeline
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `90961`

Pointer input and visual overlays transform deterministically across Physical Window Space, Virtual Screen Space (GUI), and Scene World Space.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-VIEWPORT-CAMERA-002-C-001` | `ViewportManager.screen_to_virtual` transforms physical window coordinates into virtual canvas coordinates relative to the active `ViewportRect`, with optional clamping to `[0, virtual_width]` and `[0, virtual_height]`. | `IMPLEMENTED` | `true` | `2b825` |
| `F-FW-VIEWPORT-CAMERA-002-C-002` | `ViewportManager.virtual_to_screen` maps virtual canvas coordinates back to physical window pixel positions consistently with `screen_to_virtual`. | `IMPLEMENTED` | `true` | `bc29d` |
| `F-FW-VIEWPORT-CAMERA-002-C-003` | `GameplayViewportCoordinator` separates a screen-locked GUI camera from a scrollable/zoomable world camera and unprojects virtual screen clicks into scene world coordinates accounting for camera center and zoom. | `IMPLEMENTED` | `true` | `f421f` |

---

### F-FW-VIEWPORT-CAMERA-003: Smooth Camera Tracking, Deadzone & World-Bounds Clamping
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `43633`

`CameraController` smoothly tracks target entities in scrolling scenes while respecting deadzones, world boundaries, and optional integer pixel snapping.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-VIEWPORT-CAMERA-003-C-001` | `CameraController` smoothly interpolates camera center toward the tracked `PositionalTarget` according to `lerp_speed`, remaining stationary while the target stays inside the configured `deadzone` (`Dimension`). | `IMPLEMENTED` | `true` | `7eafc` |
| `F-FW-VIEWPORT-CAMERA-003-C-002` | Camera center coordinates are strictly clamped within scene `world_size` boundaries (accounting for active viewport size and zoom) so black voids beyond scene bounds are never exposed. | `IMPLEMENTED` | `true` | `2b984` |
| `F-FW-VIEWPORT-CAMERA-003-C-003` | When `pixel_snap` is enabled, returned camera coordinates snap to whole integers to prevent subpixel shimmering on pixel-art textures. | `IMPLEMENTED` | `true` | `c33c2` |

---

### F-FW-VIEWPORT-CAMERA-004: Dynamic Camera Zoom & Narrative Camera Control
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `21bfb`

The camera supports smooth dynamic zooming toward targets or world coordinates and resetting back to default framing via runtime APIs and EventBus requests.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-VIEWPORT-CAMERA-004-C-001` | `CameraController` interpolates zoom levels over a requested duration and automatically recalculates world-bounds clamping limits for the zoomed viewport extent. | `IMPLEMENTED` | `true` | `ee1b1` |
| `F-FW-VIEWPORT-CAMERA-004-C-002` | `CameraZoomRequestedEvent` and `CameraResetRequestedEvent` published on the `EventBus` (for example by Ink narrative tags or cutscenes) trigger smooth zoom-in and zoom-reset transitions on the active world camera. | `IMPLEMENTED` | `true` | `08d64` |
| `F-FW-VIEWPORT-CAMERA-004-C-003` | Coordinate unprojection from virtual screen space to world space remains accurate across all active zoom levels. | `IMPLEMENTED` | `true` | `b36e1` |

---

## References

### Ref: Subsystem Architecture
- [Viewport & Cameras Subsystem](../../architecture/subsystems/viewport_and_cameras.md)
