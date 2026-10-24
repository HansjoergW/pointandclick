---
id: ARC-SCENE-DESIGNER-CANVAS
title: Scene Designer Canvas 3-Pane Architecture
type: architecture
status: approved
description: Architectural specification for the 3-pane canvas layer model, decoupling passive game rendering, neutral reference guides, and selection-exclusive interactive editing.
tags: [architecture, subsystem, designer, canvas, graphics_scene, layers, gizmos]
---

# Subsystem: Scene Designer Canvas 3-Pane Architecture (`pacdesigner.canvas`)

## 1. Overview & Motivation

The `pacdesigner` canvas viewport provides visual scene authoring, geometry verification, and direct object manipulation.
Previous iterations mixed item hit-testing, visual guide toggles, and direct editing within monolithic `QGraphicsItem` implementations. This led to event interception conflicts (e.g. background drawings stealing clicks, or editing handles becoming unclickable unless global guide lines were toggled).

To ensure complete stability and clean separation of concerns, the Canvas architecture is strictly separated into **three independent, autonomous Canvas Panes** managed by a coordinator (`CanvasPaneManager`):
1. **`GamePane` (Passive Game World)**
2. **`GuidePane` (Neutral Reference Guides)**
3. **`EditorPane` (Selection-Exclusive Interactive Workspace)**

---

## 2. CanvasPane Protocol & Architecture

Instead of defining an error-prone global Z-index stacking scheme across disparate item classes, every pane is an autonomous rendering and interaction layer that implements a common `CanvasPane` protocol. The canvas coordinator simply invokes each pane in deterministic order from back to front:

$$\text{Render Order:} \quad \text{GamePane} \longrightarrow \text{GuidePane} \longrightarrow \text{EditorPane}$$

### 2.1. The `CanvasPane` Protocol

```python
from typing import Protocol
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QGraphicsSceneMouseEvent

class CanvasPane(Protocol):
    """Protocol defining the lifecycle, rendering, and interaction contract of a canvas pane."""

    @property
    def is_active(self) -> bool:
        """Indicates whether this pane is active and should be rendered."""
        ...

    def set_active(self, active: bool) -> None:
        """Activates or deactivates rendering and event dispatch for this pane."""
        ...

    def draw(self, painter: QPainter) -> None:
        """Renders the pane content using the provided QPainter.
        
        Each pane is internally self-contained and solely responsible for managing
        its internal drawing order, brushes, pens, and local depth sorting.
        """
        ...

    def on_mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handles mouse press events. Returns True if consumed, False to propagate."""
        ...

    def on_mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handles mouse move/drag events. Returns True if consumed, False to propagate."""
        ...

    def on_mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handles mouse release events. Returns True if consumed, False to propagate."""
        ...
```

### 2.2. Pane Capabilities & Comparison

| Pane | Responsibility | `is_active` Default | Internal Z-Sorting | Mouse Event Handling |
| :--- | :--- | :--- | :--- | :--- |
| **`GamePane`** | Passive visual scene representation (Background, Drawables, Foreground). | `True` (FG sub-layer: `False`) | Background $\to$ Drawables (sorted by `ground_y`/`z_index`) $\to$ Foreground | **Ignored** (all methods return `False`). 0% interactive. |
| **`GuidePane`** | Neutral reference guides, walkbox bounds, hotspot outlines, trajectories. | `True` (toggled via Toolbar "Show Guides") | Polygons $\to$ Obstacles $\to$ Trajectories $\to$ Labels | **Ignored** (all methods return `False`). 100% passive overlay. |
| **`EditorPane`** | Interactive handles, vertex points, gizmos for the single selected entity. | `True` (only renders when an entity is selected) | Base outline $\to$ Pivot/Target $\to$ Draggable Vertex Handles | **Active** (consumes press, drag, and release for handles). |

---

## 3. Data Model: `CanvasSceneModel` & `CanvasElement`

All three panes share a single, unified data projection: the **`CanvasSceneModel`**. This model observes `DocumentContext` changes, maintains a topologically and depth-sorted list of **`CanvasElement`** representations, and tracks the current tree selection.

### 3.1. Class Diagram

```mermaid
classDiagram
    direction TB

    class CanvasPane {
        <<Protocol>>
        +is_active: bool
        +set_active(active: bool) void
        +draw(painter: QPainter) void
        +on_mouse_press(event) bool
        +on_mouse_move(event) bool
        +on_mouse_release(event) bool
    }

    class GamePane {
        -model: CanvasSceneModel
        +is_active: bool
        +draw(painter: QPainter) void
    }

    class GuidePane {
        -model: CanvasSceneModel
        +is_active: bool
        +draw(painter: QPainter) void
    }

    class EditorPane {
        -model: CanvasSceneModel
        +is_active: bool
        +draw(painter: QPainter) void
        +on_mouse_press(event) bool
        +on_mouse_move(event) bool
        +on_mouse_release(event) bool
    }

    CanvasPane <|.. GamePane
    CanvasPane <|.. GuidePane
    CanvasPane <|.. EditorPane

    class CanvasPaneManager {
        -panes: list~CanvasPane~
        -model: CanvasSceneModel
        +paint(painter: QPainter) void
        +dispatch_mouse_press(event) bool
        +dispatch_mouse_move(event) bool
        +dispatch_mouse_release(event) bool
    }

    CanvasPaneManager o-- CanvasPane
    CanvasPaneManager o-- CanvasSceneModel
    GamePane --> CanvasSceneModel
    GuidePane --> CanvasSceneModel
    EditorPane --> CanvasSceneModel

    class CanvasSceneModel {
        -elements: list~CanvasElement~
        -selected_id: str | None
        +visible_elements: list~CanvasElement~
        +selected_element: CanvasElement | None
        +load_scene(scene_model) void
        +set_selection(entity_id: str | None) void
        +set_element_visibility(entity_id: str, visible: bool) void
        -sort_z_order() void
    }

    CanvasSceneModel o-- CanvasElement

    class CanvasElement {
        <<Protocol>>
        +id: str
        +is_visible_in_game_pane: bool
        +is_visible_in_guide_pane: bool
        +is_editable: bool
        +draw_game_pane(painter: QPainter) void
        +draw_guide_pane(painter: QPainter) void
        +draw_edit_pane(painter: QPainter) void
        +on_edit_mouse_press(event) bool
        +on_edit_mouse_move(event) bool
        +on_edit_mouse_release(event) bool
    }

    class BackgroundElement {
        +id: str = "background"
        +pixmap: QPixmap
        +draw_game_pane(painter: QPainter) void
    }

    class ForegroundElement {
        +id: str = "foreground"
        +pixmap: QPixmap
        +draw_game_pane(painter: QPainter) void
    }

    class Drawing {
        <<Protocol>>
        +get_pixmap() QPixmap
    }

    class StaticDrawing {
        -pixmap: QPixmap
        +get_pixmap() QPixmap
    }

    class AnimatedDrawing {
        -spritesheet_id: str
        -current_frame: int
        +get_pixmap() QPixmap
    }

    Drawing <|.. StaticDrawing
    Drawing <|.. AnimatedDrawing

    class MovementGizmo {
        <<Protocol>>
        +draw_guide(painter: QPainter, pivot: QPointF) void
        +draw_edit_handles(painter: QPainter, pivot: QPointF) void
        +on_mouse_press(event, pivot: QPointF) bool
        +on_mouse_move(event, pivot: QPointF) bool
        +on_mouse_release(event, pivot: QPointF) bool
    }

    class StationaryMovement {
        +obstacle_footprint: QPolygonF | None
        +draw_guide(painter: QPainter, pivot: QPointF) void
        +draw_edit_handles(painter: QPainter, pivot: QPointF) void
    }

    class PatrolMovement {
        +waypoints: list~QPointF~
        +draw_guide(painter: QPainter, pivot: QPointF) void
        +draw_edit_handles(painter: QPainter, pivot: QPointF) void
        +on_mouse_press(event, pivot: QPointF) bool
    }

    class EllipseMovement {
        +center: QPointF
        +radius_x: float
        +radius_y: float
        +altitude: float
        +draw_guide(painter: QPainter, pivot: QPointF) void
        +draw_edit_handles(painter: QPainter, pivot: QPointF) void
        +on_mouse_press(event, pivot: QPointF) bool
    }

    MovementGizmo <|.. StationaryMovement
    MovementGizmo <|.. PatrolMovement
    MovementGizmo <|.. EllipseMovement

    class DrawableElement {
        +id: str
        +ground_y: float
        +z_index: int
        +pivot: QPointF
        +drawing: Drawing
        +movement: MovementGizmo
        +draw_game_pane(painter: QPainter) void
        +draw_guide_pane(painter: QPainter) void
        +draw_edit_pane(painter: QPainter) void
        +on_edit_mouse_press(event) bool
        +on_edit_mouse_move(event) bool
        +on_edit_mouse_release(event) bool
    }

    DrawableElement o-- Drawing
    DrawableElement o-- MovementGizmo

    class WalkboxElement {
        +id: str
        +polygon: QPolygonF
        +draw_guide_pane(painter: QPainter) void
        +draw_edit_pane(painter: QPainter) void
        +on_edit_mouse_press(event) bool
    }

    class HotspotElement {
        +id: str
        +polygon: QPolygonF
        +walk_to: QPointF | None
        +draw_guide_pane(painter: QPainter) void
        +draw_edit_pane(painter: QPainter) void
        +on_edit_mouse_press(event) bool
    }

    class NavigationPointElement {
        +id: str
        +position: QPointF
        +draw_guide_pane(painter: QPainter) void
        +draw_edit_pane(painter: QPainter) void
        +on_edit_mouse_press(event) bool
    }

    CanvasElement <|.. BackgroundElement
    CanvasElement <|.. ForegroundElement
    CanvasElement <|.. DrawableElement
    CanvasElement <|.. WalkboxElement
    CanvasElement <|.. HotspotElement
    CanvasElement <|.. NavigationPointElement
```

---

### 3.2. The `CanvasElement` Protocol

Every scene element (whether background art, character sprite, polygon walkbox, or trigger hotspot) implements the `CanvasElement` protocol:

```python
from typing import Protocol
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QGraphicsSceneMouseEvent

class CanvasElement(Protocol):
    """Protocol for any scene entity represented on the canvas."""

    @property
    def id(self) -> str:
        """Unique entity identifier (matches scene data ID)."""
        ...

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this element is drawn on the GamePane (e.g. checkbox in tree, FG default off)."""
        ...

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        ...

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        ...

    def draw_game_pane(self, painter: QPainter) -> None:
        """Render passive game visual (Sprite, Background, Foreground). Default: no-op."""
        ...

    def draw_guide_pane(self, painter: QPainter) -> None:
        """Render neutral reference outlines and gizmos (Walkbox, Hotspot, Trajectory, Nullpunkt). Default: no-op."""
        ...

    def draw_edit_pane(self, painter: QPainter) -> None:
        """Render active manipulation handles (Vertex handles, pivot crosshair, etc.). Default: no-op."""
        ...

    def on_edit_mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handle mouse press on interactive handles. Returns True if consumed."""
        ...

    def on_edit_mouse_move(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handle mouse drag on interactive handles. Returns True if consumed."""
        ...

    def on_edit_mouse_release(self, event: QGraphicsSceneMouseEvent) -> bool:
        """Handle mouse release on interactive handles. Returns True if consumed."""
        ...
```

### 3.3. Element Implementations & Capabilities

| Element Type | `draw_game_pane()` | `draw_guide_pane()` | `draw_edit_pane()` / `on_edit_...` |
| :--- | :--- | :--- | :--- |
| **`BackgroundElement`** | Renders scene background pixmap. | *(no-op)* | *(no-op)* |
| **`ForegroundElement`** | Renders scene foreground pixmap (if active). | *(no-op)* | *(no-op)* |
| **`DrawableElement`** | Renders composed `Drawing` at `ground_y`. | Neutral pivot crosshair ("Nullpunkt") & delegates trajectory/obstacle rendering to composed `MovementGizmo`. | Interactive pivot drag handle & delegates trajectory waypoint / radius handles to `MovementGizmo`. |
| **`WalkboxElement`** | *(no-op — invisible in game)* | Neutral walkbox polygon boundary. | Draggable vertex handles, edge-split insert handle. |
| **`HotspotElement`** | *(no-op — invisible in game)* | Neutral hotspot polygon outline & ID label. | Draggable vertex handles, target walk-to crosshair. |
| **`NavigationPointElement`** | *(no-op — invisible in game)* | Neutral player start / entrance marker. | Draggable position handle. |

#### Composed Strategy Protocols for `DrawableElement`:
- **`Drawing` Protocol (`get_pixmap() -> QPixmap`):**
  - `StaticDrawing`: Renders static image pixmap.
  - `AnimatedDrawing`: Renders spritesheet animation frame.
- **`MovementGizmo` Protocol (`draw_guide`, `draw_edit_handles`, `on_mouse_...`):**
  - `StationaryMovement`: Renders stationary ground pivot crosshair and optional collision obstacle footprint.
  - `PatrolMovement`: Renders directional line path with numbered waypoints; provides waypoint drag handles.
  - `EllipseMovement`: Renders ground orbital ring, elevated orbit, and altitude drift stems; provides radius and center drag handles.
  - *Extensibility:* New movement patterns integrate cleanly via `MovementGizmoRegistry` without modifying `DrawableElement`.

---

## 4. Detailed Pane Responsibilities & Execution

Each pane has a trivial, deterministic implementation that queries the shared `CanvasSceneModel`:

### 4.1. `GamePane` (Passive Game World)
- **Role:** Recreates the in-game scene view as rendered by the runtime engine (`F-DSN-CANVAS-008`).
- **Execution Pipeline (Back-to-Front Sub-Layers):**
  $$\text{Sub-Layer Order:} \quad \text{BackgroundElement} \longrightarrow \text{Depth-Sorted DrawableElements} \longrightarrow \text{ForegroundElement (if active)}$$
  - Background bitmap rendered at $(0, 0)$ defining scene bounds.
  - Drawables sorted by `ground_y` descending (larger Y = closer to foreground), applying base `scale` and dynamic `perspective_scaling`.
  - Player character preview sprite rendered at `player.start_point` or selected entrance.
  - Foreground layer **disabled by default** on scene load (`F-DSN-CANVAS-008-C-002`). Can be toggled on/off in the Hierarchy tree.
- **Strict Logic Exclusion:** Walkboxes, hotspots, entrance pins, and motion trajectory lines are never drawn on `GamePane`.
- **Interactivity:**
  - All mouse handlers (`on_mouse_press`, `on_mouse_move`, `on_mouse_release`) immediately return `False`.
  - GamePane never intercepts clicks, never mutates selection, and cannot steal events.

### 4.2. `GuidePane` (Neutral Reference Guides)
- **Role:** Displays spatial geometry and wireframes so the designer can visualize layout boundaries, walkboxes, and trajectories.
- **Execution:**
  ```python
  def draw(self, painter: QPainter) -> None:
      for element in self._model.elements:
          if element.is_visible_in_guide_pane:
              element.draw_guide_pane(painter)
  ```
- **Aesthetic:** Subtle, muted, non-intrusive (thin dashed lines, muted neutral colors, non-distracting opacity).
- **Visibility:** Toggled globally via the "Show Guides" toolbar button (`F-DSN-CANVAS-007-C-001`). When toggled off, `is_active` becomes `False`.
- **Interactivity:**
  - All mouse handlers immediately return `False`.
  - Zero hit-testing overhead; purely a visual overlay (`F-DSN-CANVAS-007-C-002`).

### 4.3. `EditorPane` (Selection-Exclusive Interactive Workspace)
- **Role:** Dedicated interactive layer where vertex dragging, pivot repositioning, and trajectory adjustments occur.
- **Execution:**
  ```python
  def draw(self, painter: QPainter) -> None:
      selected = self._model.selected_element
      if selected is not None and selected.is_editable:
          selected.draw_edit_pane(painter)

  def on_mouse_press(self, event: QGraphicsSceneMouseEvent) -> bool:
      selected = self._model.selected_element
      if selected is not None and selected.is_editable:
          return selected.on_edit_mouse_press(event)
      return False
  ```
- **Selection Source:** **Strictly Tree-Only Selection** (`F-DSN-HIERARCHY-001-C-003`, `F-DSN-CANVAS-007-C-004`).
  - Clicking on the canvas does not pick or select entities.
  - Selection is set exclusively via the Scene Hierarchy tree view.
- **Single-Entity Focus:**
  - The `EditorPane` mounts handles and gizmos **exclusively for the single entity currently selected in the tree**.
  - If no entity is selected, `draw()` renders nothing.
- **Decoupled from Guide Lines Toggle:**
  - The handles and gizmos on the `EditorPane` are rendered and fully interactive regardless of whether `GuidePane.is_active` is `True` or `False` (`F-DSN-CANVAS-007-C-005`).
- **Exclusive Event Processing:**
  - Intercepts mouse events only when interacting with a handle or vertex of the selected item.
  - Dispatches completed manipulations to `QUndoStack` (e.g. `MoveVertexCommand`).

---

## 5. Event & Paint Dispatch Flow

```mermaid
sequenceDiagram
    autonumber
    actor Designer as User (Designer)
    participant View as SceneCanvasView
    participant Mgr as CanvasPaneManager
    participant Edit as EditorPane
    participant Guide as GuidePane
    participant Game as GamePane

    Note over View,Mgr: Rendering Phase (Back to Front)
    View->>Mgr: paint(painter)
    opt GamePane.is_active
        Mgr->>Game: draw(painter)
    end
    opt GuidePane.is_active
        Mgr->>Guide: draw(painter)
    end
    opt EditorPane.is_active
        Mgr->>Edit: draw(painter)
    end

    Note over Designer,Edit: Mouse Interaction Phase (Top to Bottom)
    Designer->>View: Mouse Press (x, y)
    View->>Mgr: dispatch_mouse_press(event)
    Mgr->>Edit: on_mouse_press(event)
    alt Handle Hit on Selected Entity
        Edit-->>Mgr: return True (Consumed)
        Mgr-->>View: Event Handled (Start Drag)
    else No Handle Hit
        Edit-->>Mgr: return False
        Mgr->>Guide: on_mouse_press(event)
        Guide-->>Mgr: return False (Passive)
        Mgr->>Game: on_mouse_press(event)
        Game-->>Mgr: return False (Passive)
        Mgr-->>View: Unhandled (Allow Viewport Pan)
    end
```

---

## 6. Specification Alignment & Traceability

This architecture realizes and satisfies the existing contract specifications under `docs/product/specs/dsn/`:

- **`SPEC-DSN-CANVAS`**:
  - `F-DSN-CANVAS-001-C-002`: Autonomous 3-pane rendering pipeline (`GamePane`, `GuidePane`, `EditorPane`).
  - `F-DSN-CANVAS-008`: Dedicated passive game world presentation on `GamePane` (Background $\to$ Depth-Sorted Drawables $\to$ Foreground).
  - `F-DSN-CANVAS-008-C-002`: Foreground layer disabled by default on scene load.
  - `F-DSN-CANVAS-008-C-007`: Universal base scaling and dynamic perspective scaling.
  - `F-DSN-CANVAS-008-C-009`: **Framework Layout Calculation Reuse (Single Source of Truth):** All canvas visual elements (`DrawableElement`, `PlayerCharacterElement`, `BackgroundElement`, `ForegroundElement`, and `ProjectionBuilder`) delegate bounding boxes, ground pivots, and canvas projections directly to `pacframework.rendering.layout` across all visual placement categories:
    1. Sprites with ground pivot and elevation (`calculate_entity_sprite_rect`),
    2. Static images and drawbox objects (`calculate_drawbox_rect`),
    3. Full-frame background/foreground canvas layers (`0, 0, scene_width, scene_height`),
    projected deterministically via `project_bottom_left_to_top_left`. In accordance with `F-DSN-CANVAS-008-C-011`, entity drop shadows are strictly omitted on `GamePane` to maintain a clean authoring preview (no shadow math needed in designer). Ad-hoc spatial positioning arithmetic in `pacdesigner` is strictly prohibited.
  - `F-DSN-CANVAS-007-C-002`: Passive guide lines layer with zero mouse hit-testing.
  - `F-DSN-CANVAS-007-C-003`: Interactive manipulation handles hosted exclusively on `EditorPane` strictly for the single entity currently selected in the hierarchy tree.
  - `F-DSN-CANVAS-007-C-004`: Direct canvas selection disabled; entity selection occurs strictly through the Scene Tree Hierarchy view.
  - `F-DSN-CANVAS-007-C-005`: Turning off the global guide lines toggle preserves interactive handles on the `EditorPane`.
- **`SPEC-DSN-HIERARCHY`**:
  - `F-DSN-HIERARCHY-001-C-003`: Entity selection occurs strictly via tree view; canvas clicks never steal selection.
  - `F-DSN-HIERARCHY-001-C-005`: Entity selection cleared strictly via tree view clicks on empty space.
  - `F-DSN-HIERARCHY-003-C-003`: Visibility checkboxes restricted to concrete leaf entities; category headers non-checkable.

