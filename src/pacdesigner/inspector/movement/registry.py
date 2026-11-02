"""Registry mapping movement configuration types to inspector sub-widget factories."""

from collections.abc import Callable
from typing import Protocol

from PySide6.QtWidgets import QWidget

from pacdesigner.inspector.movement.ellipse_section import EllipseMovementSection
from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
from pacdesigner.inspector.movement.stationary_section import StationaryMovementSection
from pacdesigner.state.document_context import DocumentContext


class MovementSectionWidgetProtocol(Protocol):
    """Protocol for movement inspector sub-widgets supporting refresh."""

    def refresh(self) -> None:
        """Synchronize inputs with active drawing model."""
        ...


# Factory type accepting drawing_id, context, and optional parent QWidget
InspectorSectionFactory = Callable[..., QWidget]


class MovementInspectorRegistry:
    """Registry for creating movement trajectory inspector sub-widgets."""

    def __init__(self) -> None:
        """Initialize registry with built-in handlers."""
        self._factories: dict[str, InspectorSectionFactory] = {}
        self.register_defaults()

    def register(self, *, movement_type: str, factory: InspectorSectionFactory) -> None:
        """Register a sub-widget factory for a movement type.

        Args:
            movement_type: Movement type identifier ('patrol', 'ellipse', etc.).
            factory: Callable producing a QWidget.
        """
        self._factories[movement_type] = factory

    def unregister(self, *, movement_type: str) -> None:
        """Unregister a sub-widget factory.

        Args:
            movement_type: Movement type identifier.
        """
        self._factories.pop(movement_type, None)

    def register_defaults(self) -> None:
        """Register built-in movement inspector sections."""
        self.register(movement_type="patrol", factory=PatrolMovementSection)
        self.register(movement_type="ellipse", factory=EllipseMovementSection)
        self.register(movement_type="stationary", factory=StationaryMovementSection)

    def create_section(
        self,
        *,
        movement_type: str,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> QWidget | None:
        """Create inspector sub-widget for the movement type if registered.

        Args:
            movement_type: Movement discriminator string.
            drawing_id: Identifier of target drawing.
            context: Document context.
            parent: Optional parent widget.

        Returns:
            QWidget instance if registered, otherwise None.
        """
        factory = self._factories.get(movement_type)
        if factory is not None:
            return factory(drawing_id=drawing_id, context=context, parent=parent)
        return None


# Global default instance
default_movement_inspector_registry = MovementInspectorRegistry()
