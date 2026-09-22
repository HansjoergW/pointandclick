---
id: ARC-VIEWPORT-AND-CAMERAS
title: Viewport And Cameras
type: architecture
status: approved
description: Architecture specification for Viewport And Cameras.
tags: [architecture, subsystem, viewport, and, cameras]
---

# Subsystem: Viewport, Virtual Resolution & Camera System

## 1. Overview & Motivation

In modern 2D Point & Click adventures, developers must handle **differing screen resolutions**, **aspect ratios**, and **scene dimensions**. To guarantee pixel-perfect rendering, consistent UI scaling, and reliable mouse interaction, `pacframework` implements a **three-tier coordinate and projection pipeline**:

```mermaid
graph LR
    subgraph Physical ["1. Physical Window Space"]
        Win["Hardware Screen / Window<br/>e.g. 1920x1080, 2560x1440"]
    end
    
    subgraph Virtual ["2. Virtual Screen Space (GUI)"]
        UI["Fixed Virtual Canvas<br/>e.g. 640x360 or 1280x720<br/>Letterbox / Pillarbox"]
    end
    
    subgraph World ["3. World Coordinate Space (Scene)"]
        Scene["Scene World Coordinates<br/>Camera Viewport, Scrolling, Parallax<br/>e.g. 2400x360 Scene Bounds"]
    end

    Win -->|ViewportManager.window_to_virtual| UI
    UI -->|CameraController.screen_to_world| Scene
```

---

## 2. The Three-Tier Coordinate System

### 1. Physical Window Space
* **Definition:** The actual pixel resolution of the operating system window (e.g. 1920×1080 in fullscreen or 800×600 in a scaled window).
* **Problem:** Varying display aspect ratios (16:9, 16:10, 21:9) distort graphics if rendered directly.
* **Solution:** `ViewportManager` computes a centered letterbox/pillarbox rectangle (`ViewportRect`) preserving the exact design aspect ratio (black borders absorb aspect discrepancies).

### 2. Virtual Screen Space (GUI Layer)
* **Definition:** The fixed logical coordinate system for rendering UI overlays (e.g. $1280 \times 720$).
* **Usage:**
  - Menu bars, inventory bars, dialogue boxes, and mouse cursors.
  - Elements remain screen-locked regardless of camera scrolling.
  - The camera for this space is static: origin $(0,0)$ is bottom-left, $(W, H)$ is top-right.

### 3. Scene World Space (Gameplay Layer)
* **Definition:** The extended world bounded by `WorldBoundsModel`.
* **Usage:**
  - Player position, NPC patrols, hotspots, walkbox polygons, and background art.
  - A scene can be much wider or taller than the display (e.g. $2400 \times 720$ for horizontally scrolling rooms).
  - The `CameraController` determines which rectangle of the game world is projected onto the virtual display.

---

## 3. Coordinate Transformation Pipeline

When a user clicks the display, input coordinates are unprojected through the following pipeline:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Mouse Click
    participant Win as Arcade Window (Physical: 1920x1080)
    participant VM as ViewportManager
    participant UI as Virtual Screen (1280x720)
    participant Cam as CameraController
    participant World as World Space (2400x720)

    Player->>Win: on_mouse_press(px, py)
    Win->>VM: window_to_virtual(px, py, viewport_rect)
    VM-->>UI: vx, vy (Virtual GUI Coordinates)
    Note over UI: UI click check (e.g. inventory slot hit?)
    alt Click not consumed by UI
        UI->>Cam: unproject / screen_to_world(vx, vy)
        Cam-->>World: wx, wy (World Coordinates for Pathfinding & Hotspots)
        Note over World: Hotspot hit test & walk-to dispatch
    end
```

### Formulas:
1. **Window to Virtual:**
   $$vx = \frac{px - \text{offset\_x}}{\text{scale}}, \quad vy = \frac{py - \text{offset\_y}}{\text{scale}}$$
2. **Virtual to World:**
   $$wx = vx + (\text{cam\_center\_x} - \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}), \quad wy = vy + (\text{cam\_center\_y} - \frac{\text{viewport\_h}}{2 \cdot \text{zoom}})$$

---

## 4. Camera Tracking, Zoom & Clamping (`CameraController`)

The `CameraController` updates camera placement each frame (`update(dt)`):

```text
┌────────────────────────────────────────────────────────────────────────┐
│ World Bounds (e.g. 2400 x 720)                                         │
│                                                                        │
│                    ┌──────────────────────┐                            │
│                    │ Camera Viewport      │                            │
│                    │ (1280 x 720)         │                            │
│                    │       ┌──────────┐   │                            │
│                    │       │ Deadzone │   │                            │
│                    │       │    ★     │   │                            │
│                    │       │ (Player) │   │                            │
│                    │       └──────────┘   │                            │
│                    │                      │                            │
│                    └──────────────────────┘                            │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Capabilities:
1. **Smooth Lerp Tracking:**
   - The camera interpolates smoothly toward target coordinates:
     $$\text{pos} = \text{pos} + (\text{target} - \text{pos}) \cdot (1 - e^{-\text{speed} \cdot dt})$$
2. **Deadzone Handling:**
   - Small movements inside the deadzone box do not shift the camera. Tracking activates only once the player exits the deadzone.
3. **World Clamping:**
   - The camera never pans past scene boundaries (preventing black voids):
     $$\text{cam\_min\_x} = \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}, \quad \text{cam\_max\_x} = \text{world\_w} - \frac{\text{viewport\_w}}{2 \cdot \text{zoom}}$$
4. **Dynamic Zooming:**
   - Smooth zooming via `set_zoom_target(zoom, duration)` automatically adjusts clamping boundaries.
5. **Pixel Snapping:**
   - For pixel art titles, coordinates round to nearest integers to prevent subpixel texture shimmering.

---

## 5. Parallax Scrolling & Depth

In multi-layered scenes (`SceneryLayerModel`), the camera offset scales by a `parallax_factor`:

```mermaid
graph TD
    CamPos["CameraController: Cam X = 500"] --> BG["Background / Mountains: parallax = 0.2<br/>Layer Scroll = 100px"]
    CamPos --> Mid["Midground / Room: parallax = 1.0<br/>Layer Scroll = 500px (1:1)"]
    CamPos --> FG["Foreground / Pillars: parallax = 1.4<br/>Layer Scroll = 700px (Faster)"]
```

* **Factor $< 1.0$ (Background):** Scrolls slower than the camera, creating depth and distance.
* **Factor $= 1.0$ (Main Playfield):** 1:1 movement with the game world.
* **Factor $> 1.0$ (Foreground):** Scrolls faster than the camera, simulating elements close to the lens.

---

## 6. Component Layer Mapping

| Layer | Module | Class | Responsibility |
| :--- | :--- | :--- | :--- |
| **Core** | `core/config/resolution.py` | `ResolutionConfig` | Pydantic configuration for standard resolutions and scaling modes. |
| **Presentation** | `presentation/camera_controller.py` | `CameraController` | Calculates camera center, zoom, smoothing, deadzones, and world bounds. |
| **Presentation** | `presentation/viewport.py` | `ViewportManager`, `ViewportRect` | Mathematical letterbox/pillarbox calculation and screen projection. |
| **Presentation** | `presentation/views/gameplay_view.py` | `PACGameplayView` | Orchestrates 2D Arcade cameras (world camera vs. UI camera) and event dispatching. |
