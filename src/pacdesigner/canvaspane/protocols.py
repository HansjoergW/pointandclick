"""Protocols defining the contracts of the autonomous 3-pane canvas architecture."""

from typing import Protocol, runtime_checkable

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter, QPixmap

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


@runtime_checkable
class Drawing(Protocol):
    """Protocol for visual drawing strategies capable of supplying a rendered QPixmap."""

    @property
    def draw_shadow(self) -> bool:
        """Whether a ground drop shadow should be rendered below this drawing."""
        ...

    @property
    def anchor_offset_y(self) -> float:
        """Vertical pixels from bottom of sprite/drawbox to the object's ground-contact base line."""
        ...

    @property
    def elevation(self) -> float:
        """Hover height in unscaled virtual pixels above the ground plane."""
        ...

    @property
    def width(self) -> int | None:
        """Optional explicit width in integer virtual pixels (None = native)."""
        ...

    @property
    def height(self) -> int | None:
        """Optional explicit height in integer virtual pixels (None = native)."""
        ...

    def get_pixmap(self) -> "QPixmap | None":
        """Returns the resolved visual pixmap for presentation, or None if unavailable."""
        ...


@runtime_checkable
class PainterLike(Protocol):
    """Protocol matching painter capabilities required for canvas pane rendering."""

    def save(self) -> None:
        """Saves the current painter state."""
        ...

    def restore(self) -> None:
        """Restores the previously saved painter state."""
        ...


@runtime_checkable
class MovementGizmo(Protocol):
    """Protocol for movement guide trajectory rendering and handle interactions."""

    def draw_guide(self, *, painter: QPainter) -> None:
        """Renders passive trajectory reference lines or shapes."""
        ...

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        """Renders interactive manipulation handles on the edit pane."""
        ...

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press on movement gizmo handles. Returns True if consumed."""
        ...

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse drag on movement gizmo handles. Returns True if consumed."""
        ...

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release on movement gizmo handles. Returns True if consumed."""
        ...

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges movement gizmo handles or trajectory. Returns True if consumed."""
        ...

    def set_zoom(self, *, zoom: float) -> None:
        """Update active viewport zoom for zoom-invariant handle rendering."""
        ...


@runtime_checkable
class BoundedElement(Protocol):
    """Protocol for elements exposing a bounding rectangle in canvas coordinates."""

    def get_bounding_rect(self) -> "QRectF | None":
        """Returns the element's bounding rectangle in canvas coordinates."""
        ...


@runtime_checkable
class CanvasElement(Protocol):
    """Protocol for any scene entity visually projected on the canvas panes."""

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        ...

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this element is drawn on the passive GamePane."""
        ...

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility on the GamePane."""
        ...

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Whether this element contributes reference guides when GuidePane is active."""
        ...

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """Sets visibility on the GuidePane."""
        ...

    @property
    def is_editable(self) -> bool:
        """Whether this element can receive interactive editing handles when selected."""
        ...

    @property
    def ground_y(self) -> float:
        """Ground anchor Y coordinate for depth sorting (default: 0.0)."""
        ...

    @property
    def z_index(self) -> int:
        """Secondary sorting tie-breaker (default: 0)."""
        ...

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Renders passive in-game representation (sprite, background, foreground)."""
        ...

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """Renders neutral reference outlines, walkboxes, and trajectories."""
        ...

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """Renders active manipulation handles, vertex points, or gizmos."""
        ...

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press on interactive handles. Returns True if consumed."""
        ...

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse drag on interactive handles. Returns True if consumed."""
        ...

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release on interactive handles. Returns True if consumed."""
        ...

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Nudges active interactive handles by delta (dx, dy). Returns True if consumed."""
        ...


@runtime_checkable
class ZoomAwareElement(Protocol):
    """Protocol for canvas elements capable of receiving viewport zoom updates for zoom-invariance."""

    def set_zoom(self, *, zoom: float) -> None:
        """Propagate active viewport zoom to element manipulation handles for zoom-invariance."""
        ...


@runtime_checkable
class VertexSelectableElement(Protocol):
    """Protocol for canvas elements supporting vertex handle selection preservation."""

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Returns the set of currently selected vertex indices."""
        ...

    def restore_selected_vertex_indices(self, *, indices: set[int]) -> None:
        """Restores selected vertex indices on the element manipulator."""
        ...


@runtime_checkable
class CanvasPane(Protocol):
    """Protocol defining the lifecycle, rendering, and interaction contract of a canvas pane."""

    @property
    def name(self) -> str:
        """Descriptive identifier of the pane."""
        ...

    @property
    def z_index(self) -> int:
        """Stacking depth order of the pane (1 = GamePane, 2 = GuidePane, 3 = EditorPane)."""
        ...

    @property
    def is_active(self) -> bool:
        """Indicates whether this pane is active and rendered."""
        ...

    def set_active(self, *, active: bool) -> None:
        """Activates or deactivates rendering and event dispatch for this pane."""
        ...

    def draw(self, *, painter: QPainter) -> None:
        """Renders the pane content using the provided QPainter."""
        ...

    def on_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse press events. Returns True if consumed, False to propagate."""
        ...

    def on_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse move/drag events. Returns True if consumed, False to propagate."""
        ...

    def on_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Handles mouse release events. Returns True if consumed, False to propagate."""
        ...


@runtime_checkable
class EditModeElement(Protocol):
    """Protocol for elements supporting explicit edit mode switching (e.g. anchor vs movement)."""

    @property
    def edit_mode(self) -> str:
        """Return active editing mode."""
        ...

    @property
    def selected_vertex_indices(self) -> set[int]:
        """Return selected vertex/handle indices."""
        ...

    def set_edit_mode(self, *, mode: str) -> None:
        """Set active editing mode."""
        ...


@runtime_checkable
class LayeredRenderElement(Protocol):
    """Protocol for elements declaring a fixed render layer ('background' or 'foreground')."""

    @property
    def render_layer(self) -> str:
        """Return target render layer ('background' or 'foreground')."""
        ...


@runtime_checkable
class ParallaxElement(Protocol):
    """Protocol for parallax layer elements supporting camera offset and z-index sorting."""

    @property
    def z_index(self) -> int:
        """Return parallax z-index (< 0 for background, >= 0 for foreground)."""
        ...

    def set_camera_offset(self, *, offset: Point) -> None:
        """Update camera offset for parallax scrolling."""
        ...

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Render parallax layer in GamePane."""
        ...
