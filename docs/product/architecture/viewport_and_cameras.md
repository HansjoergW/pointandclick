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
- `virtual_width` / `virtual_height`: Feste logische Design-Auflösung (Standard: `1280x720`). Alle Hotspots, Walkboxen, Sprite-Positionen und UI-Elemente arbeiten in diesem festen Koordinatenraum.
- `window_width` / `window_height`: Anfängliche physische Fenstergröße beim Starten.
- `fullscreen`: Boolean Flag für den Vollbildmodus.
- `pixel_perfect_filter`: Schaltet Texturfilterung für Pixel-Art (Nearest Neighbor) ein/aus.

### 2.2 `ViewportRect` & `ViewportManager` ([viewport.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/viewport.py))
Reine, headless-testbare mathematische Utility-Klasse:
- **`compute_letterbox_viewport(window_w, window_h, virtual_w, virtual_h) -> ViewportRect`**:
  Berechnet die größte zentrierte 16:9-Rechteckfläche im Fenster. Bei 21:9 Ultrawide entstehen Pillarboxes (schwarze Balken links/rechts), bei 4:3 oder 16:10 entstehen Letterboxes (schwarze Balken oben/unten).
- **`screen_to_virtual(screen_x, screen_y, viewport, virtual_w, virtual_h, clamp=True) -> (vx, vy)`**:
  Unprojiziert physische Fensterkoordinaten von Maus-Events in den virtuellen 1280x720-Raum.
- **`virtual_to_screen(virt_x, virt_y, viewport) -> (sx, sy)`**:
  Projiziert virtuelle Koordinaten zurück in Screen-Pixel.

### 2.3 `CameraController` ([camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py))
Entkoppelte Presentation-Komponente für sanfte Kameraführung in Multi-Screen-/Scrolling-Szenen:
- **Tracking & Damping**: Folgt einem Zielobjekt (z. B. Spieler mit `x, y`) oder statischen Zielkoordinaten mittels frame-rate-unabhängigem Exponential-Smoothing (`lerp_speed`).
- **Deadzone**: Optionale Deadzone-Box um die Bildschirmmitte (`deadzone_width`, `deadzone_height`), um Mikro-Ruckeln bei kleinen Schritten zu vermeiden.
- **World Bounds Clamping**: Klemmt das sichtbare Kamerafenster strikt innerhalb `[0, 0, world_width, world_height]` ein, sodass niemals leere Ränder gezeichnet werden.
- **Pixel Snapping**: Rundet Kamerapositionen optional auf ganze Integer-Pixel, um Subpixel-Jitter bei 2D Pixel-Art zu unterbinden.
- **Instant Snap**: `snap_to(x, y)` positioniert die Kamera beim Szenenwechsel sofort ohne Lerp-Verzögerung.

### 2.4 Dual Cameras in `PACGameplayView` ([pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py))
- **`world_camera`**:
  Rendert Hintergründe, Scenery, Walkboxen und Entities. Der Viewport ist auf die Letterbox-Region begrenzt, die Kameraposition wird in jedem Frame mit `camera_controller.get_position()` synchronisiert und `zoom = viewport_rect.scale` skaliert die Szene nahtlos hoch.
- **`gui_camera`**:
  Rendert Dialogboxen, Inventarleisten und Menüs statisch im virtuellen Design-Viewport (`1280x720`). Dadurch bleiben Schriften, Icons und UI-Overlays screen-locked und scrollen nicht mit der Spielwelt mit.

---

## 3. Render Pipeline & Event-Fluss

### 3.1 Render-Schleife (`on_draw`)
1. **Clear Framebuffer**: Schwarzer Hintergrund (füllt automatische Letterbox-Balken).
2. **World Pass**:
   - `self.world_camera.use()`
   - `self.scene_section.on_draw()` (Parallax-Hintergründe `z_index < 0` mit Parallax-Offset -> Entities/Player mit Depth-Sortierung `z_index == 0` -> Parallax-Vordergründe `z_index > 0` -> Debug Walkboxen).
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

### 3.2 Maus-Interaktions-Pipeline & Scrolling-Offset
Eingabe-Events (`on_mouse_press`, `on_mouse_motion`, `on_mouse_release`) werden unprojiziert:

1. **GUI Space (`screen_to_gui`)**:
   $$\text{gui\_x} = \frac{\text{screen\_x} - \text{viewport.x}}{\text{viewport.scale}}$$
   $$\text{gui\_y} = \frac{\text{screen\_y} - \text{viewport.y}}{\text{viewport.scale}}$$

2. **World Space (`screen_to_world`)**:
   $$\text{world\_x} = \text{cam\_x} + \frac{\text{gui\_x} - \frac{\text{virtual\_width}}{2}}{\text{zoom}}$$
   $$\text{world\_y} = \text{cam\_y} + \frac{\text{gui\_y} - \frac{\text{virtual\_height}}{2}}{\text{zoom}}$$

Dadurch treffen Hotspot-Klicks und Pathfinding-Klickziele auch in mehrfach breiten Scrolling-Szenen und bei dynamischen Kamera-Zoomstufen immer die exakte Weltposition, während Menüs und Inventar unabhängig vom Kamera-Zoom scharf und positionsstabil bleiben.
