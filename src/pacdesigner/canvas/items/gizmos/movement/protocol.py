"""Protocol defining the interface for canvas movement trajectory gizmos.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from typing import Protocol, runtime_checkable

from PySide6.QtWidgets import QGraphicsItem


@runtime_checkable
class MovementGizmoProtocol(Protocol):
    """Protocol for movement trajectory gizmo items rendered on the scene canvas."""

    def update_geometry(self) -> None:
        """Recalculate and redraw the visual trajectory and handle positions."""
        ...

    def set_selected(self, *, selected: bool) -> None:
        """Set whether the gizmo is currently selected and interactive.

        Args:
            selected: True if selected and interactive handles should be visible.
        """
        ...

    def set_ghost_visible(self, *, visible: bool) -> None:
        """Toggle background faint non-interactive ghost path visibility.

        Args:
            visible: True if ghost path should be rendered when not selected.
        """
        ...

    def translate_trajectory(self, *, delta_x: float, delta_y: float) -> None:
        """Translate the trajectory coordinates rigidly by delta in scene space.

        Args:
            delta_x: Delta translation along X in scene coordinates.
            delta_y: Delta translation along Y in scene coordinates.
        """
        ...

    def as_graphics_item(self) -> QGraphicsItem:
        """Return the underlying QGraphicsItem for scene attachment."""
        ...
