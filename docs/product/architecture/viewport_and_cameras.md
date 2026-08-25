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

### 2.3 Dual Cameras in `PACGameplayView` ([pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py))
- **`world_camera`**:
  Rendert Hintergründe, Scenery, Walkboxen und Entities. Der Viewport ist auf die Letterbox-Region begrenzt, die Kameraposition ist auf die Mitte der virtuellen Auflösung zentriert und `zoom = viewport_rect.scale` skaliert die Szene nahtlos hoch.
- **`gui_camera`**:
  Rendert Dialogboxen, Inventarleisten und Menüs im selben skalierten Viewport. Dadurch bleiben Schriften, Icons und UI-Overlays exakt an den Design-Grenzen ausgerichtet.

---

## 3. Render Pipeline & Event-Fluss

### 3.1 Render-Schleife (`on_draw`)
1. **Clear Framebuffer**: Schwarzer Hintergrund (füllt automatische Letterbox-Balken).
2. **World Pass**:
   - `self.world_camera.use()`
   - `self.scene_section.on_draw()` (Hintergrund -> Entities/Player mit Depth-Sortierung -> Vordergrund -> Debug Walkboxen).
3. **GUI Pass**:
   - `self.gui_camera.use()`
   - `self.inventory_ui.on_draw()`, `self.menu_ui.on_draw()`, `self.dialog_ui.on_draw()`.

```mermaid
sequenceDiagram
    autonumber
    actor User as Player / Monitor
    participant Window as GameWindow
    participant View as PACGameplayView
    participant VP as ViewportManager
    participant WCam as World Camera2D
    participant GCam as GUI Camera2D
    participant Scene as SceneSection
    participant UI as UI Overlays

    User->>Window: Resize / Fullscreen (F11)
    Window->>View: on_resize(width, height)
    View->>VP: compute_letterbox_viewport(...)
    VP-->>View: ViewportRect(x, y, w, h, scale)
    View->>WCam: update(viewport=LRBT, zoom=scale)
    View->>GCam: update(viewport=LRBT, zoom=scale)

    loop Frame Draw (on_draw)
        View->>View: clear(BLACK)
        View->>WCam: use()
        View->>Scene: on_draw()
        View->>GCam: use()
        View->>UI: on_draw() (Inventory, Dialog, Menu)
    end
```

### 3.2 Maus-Interaktions-Pipeline
Alle Eingabe-Events (`on_mouse_press`, `on_mouse_motion`, `on_mouse_release`) werden vor der Weiterverarbeitung unprojiziert:

$$\text{virtual\_x} = \frac{\text{screen\_x} - \text{viewport.x}}{\text{viewport.scale}}$$
$$\text{virtual\_y} = \frac{\text{screen\_y} - \text{viewport.y}}{\text{viewport.scale}}$$

Dadurch treffen Klicks und Hover-Zonen immer die exakten virtuellen Koordinaten, unabhängig davon, ob das Spiel im kleinen Fenster, auf einem Ultrawide-Display oder auf einem 4K-Monitor im Vollbildmodus ausgeführt wird.
