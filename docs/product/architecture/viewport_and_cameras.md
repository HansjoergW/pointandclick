---
id: ARC-VIEWPORT-AND-CAMERAS
title: Viewport And Cameras
type: architecture
status: approved
description: Architecture specification for Viewport And Cameras.
tags: [architecture, subsystem, viewport, and, cameras]
---

# Viewport, Resolution & Camera Architecture

This document describes the design, architecture, and operational mechanics of the viewport scaling, letterboxing/pillarboxing system, and dual-camera pipeline introduced in the PAC Framework.

---

## 1. Architectural Overview & Separation of Concerns

The PAC Framework separates physical window space, virtual base design resolution, and world coordinate space into three clearly defined tiers:

```mermaid
graph TD
    subgraph PhysicalSpace ["1. Physical Window & Framebuffer Space"]
        Display["Display / Window (e.g. 1920x1080, 2560x1440, 4K)"]
        ScreenEvents["Mouse / Keyboard Hardware Events"]
    end

    subgraph ViewportLayer ["2. Viewport & Letterboxing Layer (src/pacframework/presentation/viewport.py)"]
        ViewportMgr["ViewportManager"]
        VPRect["ViewportRect (x, y, width, height, scale)"]
    end

    subgraph Cameras ["3. Dual Camera Rendering Layer (Arcade 3.x Camera2D)"]
        WorldCam["world_camera (Viewport LRBT + Zoom Scale)"]
        GuiCam["gui_camera (Viewport LRBT + Zoom Scale)"]
    end

    subgraph VirtualSpaces ["4. Virtual Game Coordinate Spaces (1280x720 Base)"]
        WorldSpace["World Space (SceneSection, Entities, Pathfinding, Hotspots)"]
        GuiSpace["GUI Space (DialogUI, InventoryUI, MenuUI)"]
    end

    Display --> ViewportMgr
    ViewportMgr --> VPRect
    VPRect --> WorldCam
    VPRect --> GuiCam
    WorldCam --> WorldSpace
    GuiCam --> GuiSpace
    ScreenEvents --> ViewportMgr
    ViewportMgr --> WorldSpace
    ViewportMgr --> GuiSpace
```

---

## 2. Core Classes & Data Models

### 2.1 `PACGameConfig` ([config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/config.py))
Configures base resolutions, window defaults, and scaling flags:
- `virtual_width` / `virtual_height`: Fixed logical design resolution (default: `1280x720`). All hotspots, walkboxes, sprite positions, and UI elements operate within this fixed coordinate space.
- `window_width` / `window_height`: Initial physical window size on launch.
- `fullscreen`: Boolean flag for fullscreen mode.
- `pixel_perfect_filter`: Toggles texture filtering for pixel art (nearest neighbor) on/off.

### 2.2 `ViewportRect` & `ViewportManager` ([viewport.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/viewport.py))
Pure, headless-testable mathematical utility class:
- **`compute_letterbox_viewport(window_w, window_h, virtual_w, virtual_h) -> ViewportRect`**:
  Calculates the largest centered 16:9 rectangular area within the window. Pillarboxes (black bars left/right) appear on 21:9 ultrawide screens, while letterboxes (black bars top/bottom) appear on 4:3 or 16:10 displays.
- **`screen_to_virtual(screen_x, screen_y, viewport, virtual_w, virtual_h, clamp=True) -> (vx, vy)`**:
  Unprojects physical window coordinates from mouse events into the virtual 1280x720 space.
- **`virtual_to_screen(virt_x, virt_y, viewport) -> (sx, sy)`**:
  Projects virtual coordinates back into screen pixels.

### 2.3 `CameraController` ([camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py))
Decoupled presentation component for smooth camera guidance in multi-screen/scrolling scenes:
- **Tracking & Damping**: Follows a target object (e.g. player with `x, y`) or static target coordinates using framerate-independent exponential smoothing (`lerp_speed`).
- **Deadzone**: Optional deadzone box centered around the screen (`deadzone_width`, `deadzone_height`) to prevent micro-jitter during small steps.
- **World Bounds Clamping**: Strictly clamps the visible camera window within `[0, 0, world_width, world_height]` so empty margins are never drawn.
- **Pixel Snapping**: Optionally rounds camera positions to integer pixels to prevent subpixel jitter in 2D pixel art.
- **Instant Snap**: `snap_to(x, y)` instantly repositions the camera during scene changes without lerp delay.

### 2.4 Dual Cameras in `PACGameplayView` ([pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py))
- **`world_camera`**:
  Renders backgrounds, scenery, walkboxes, and entities. The viewport is restricted to the letterbox region, the camera position is synchronized every frame with `camera_controller.get_position()`, and `zoom = viewport_rect.scale` scales the scene seamlessly.
- **`gui_camera`**:
  Renders dialog boxes, inventory bars, and menus statically in the virtual design viewport (`1280x720`). Fonts, icons, and UI overlays remain screen-locked and do not scroll with the game world.

---

## 3. Render Pipeline & Event Flow

### 3.1 Render Loop (`on_draw`)
1. **Clear Framebuffer**: Black background (fills automatic letterbox bars).
2. **World Pass**:
   - `self.world_camera.use()`
   - `self.scene_section.on_draw()` (parallax backgrounds `z_index < 0` with parallax offset -> entities/player with depth sorting `z_index == 0` -> parallax foregrounds `z_index > 0` -> debug walkboxes).
3. **GUI Pass**:
   - `self.gui_camera.use()`
   - `self.inventory_ui.on_draw()`, `self.menu_ui.on_draw()`, `self.dialog_ui.on_draw()`.

```mermaid
sequenceDiagram
    autonumber
    actor User as Player / Monitor
    participant Window as GameWindow
    participant View as PACGameplayView
    participant CamCtrl as CameraController
    participant WCam as World Camera2D
    participant GCam as GUI Camera2D
    participant Scene as SceneSection
    participant UI as UI Overlays

    User->>Window: Mouse Motion / Game Loop
    View->>CamCtrl: update(dt)
    CamCtrl-->>View: (cam_x, cam_y) clamped within world_bounds
    View->>WCam: position = (cam_x, cam_y)

    loop Frame Draw (on_draw)
        View->>View: clear(BLACK)
        View->>WCam: use()
        View->>Scene: on_draw() [World Space]
        View->>GCam: use()
        View->>UI: on_draw() [GUI Space]
    end
```

### 3.2 Mouse Interaction Pipeline & Scrolling Offset
Input events (`on_mouse_press`, `on_mouse_motion`, `on_mouse_release`) are unprojected:

1. **GUI Space (`screen_to_gui`)**:
   $$\text{gui\_x} = \frac{\text{screen\_x} - \text{viewport.x}}{\text{viewport.scale}}$$
   $$\text{gui\_y} = \frac{\text{screen\_y} - \text{viewport.y}}{\text{viewport.scale}}$$

2. **World Space (`screen_to_world`)**:
   $$\text{world\_x} = \text{cam\_x} + \frac{\text{gui\_x} - \frac{\text{virtual\_width}}{2}}{\text{zoom}}$$
   $$\text{world\_y} = \text{cam\_y} + \frac{\text{gui\_y} - \frac{\text{virtual\_height}}{2}}{\text{zoom}}$$

Consequently, hotspot clicks and pathfinding target clicks hit the exact world coordinates even across multi-screen scrolling scenes and dynamic camera zoom levels, while menus and inventory remain sharp and stationary.
