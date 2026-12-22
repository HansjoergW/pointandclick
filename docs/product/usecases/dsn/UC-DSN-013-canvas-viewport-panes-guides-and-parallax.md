---
id: UC-DSN-013
title: "Canvas Viewport, 3-Pane Rendering, Guides, Clipping, and Parallax"
type: usecase
context: dsn
status: ACTIVE
specs:
  - SPEC-DSN-CANVAS
---

# UC-DSN-013: Canvas Viewport, 3-Pane Rendering, Guides, Clipping, and Parallax

## 1. Context & Preconditions
- A Scene Designer project is open in `MainWindow` with an active scene containing background/foreground layers, walkbox, hotspots (with `walk_to`), static and animated drawables (with obstacles, patrol/ellipse movement, audio emitter), player spawn, and entrances.
- `CanvasPaneWidget` hosts `CanvasPaneManager` with `GamePane` (Z=1), `GuidePane` (Z=2), and `EditorPane` (Z=3).

## 2. Main Scenarios

### Scenario A: Viewport Navigation, Y-Axis Parity, and 3-Pane Autonomy
- **ACTION**: Zoom the canvas via mouse wheel around a cursor point, pan via middle/right drag, toggle `GamePane`/`GuidePane`/`EditorPane` visibility independently, click empty canvas space, and inspect `CanvasSceneModel` registries and Y-axis projection.
- **STATE**: Cursor-centered zoom preserves the scene point under the cursor without handle drift, 3 panes render in Z=1..3 order with independent visibility, `DrawingProjectorRegistry`/`MovementTrajectoryRegistry` project elements polymorphically, Y-axis matches bottom-left Arcade parity, and empty canvas clicks retain hierarchy selection.

### Scenario B: Passive GamePane Presentation, Scaling, Altitude, and Zero Interception
- **ACTION**: Render `GamePane` to an image/painter, inspect animated sprites, moving drawables, player spawn preview, `visible_if` drawables, aerial altitude offsets, and dispatch mouse events to `GamePane`.
- **STATE**: `GamePane` renders Frame 0 at rest, moving entities at spawn coordinates, player at `start_point` with base scale `1.5` and perspective scaling, zero walkboxes/hotspots/entrances/shadows, `visible_if` items visible by default, and all `on_mouse_*` calls return `False`.

### Scenario C: Passive GuidePane, Trajectories, Audio Circles, and Selection-Exclusive EditorPane
- **ACTION**: Render `GuidePane` across walkboxes, hotspots, obstacles, patrol/ellipse/fallback gizmos, entrances, player pin, `walk_to` dashed lines, and audio attenuation circles; then toggle `GuidePane` off while a hotspot or walkbox is selected.
- **STATE**: `GuidePane` defaults to active, returns `False` on all mouse events, renders zero text labels and zero bg/fg guides, draws color-coded polygons, hatched obstacles, trajectory rings, and audio circles; disabling `GuidePane` preserves `EditorPane` handles and selected hotspot wireframes.

### Scenario D: 3-Pane Viewport Clipping, Parallax Scrollbars, Layer Scaling, and Pin GamePane
- **ACTION**: Configure `world_bounds` larger than the viewport via `Environment` (`SceneEnvironmentInspector`), add a parallax layer with independent `scale_x`/`scale_y`, scrub horizontal/vertical parallax scrollbars with `Pin GamePane` ON and OFF, and zoom/pan past `GamePane` bounds.
- **STATE**: `GamePane` clips to `game_config.json` viewport dimensions while `GuidePane`/`EditorPane` remain unclipped across `world_bounds`, `ParallaxLayerElement` projects `scale_x`/`scale_y` via `calculate_parallax_layer_size` with immediate scrollbar sync on `environment_changed`, `Pin GamePane` persists in `QSettings` and compensates `pan_offset` when ON, and wheel zoom/pan operate past `GamePane` bounds.

## 3. Boundary & Error Scenarios
- Unrecognized movement configurations render a safe fallback spawn gizmo without raising canvas errors.
- Clicking empty canvas space never clears the active hierarchy selection.
