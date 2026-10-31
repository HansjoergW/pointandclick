"""Protocol and section registry for extensible entity inspector cards."""

from typing import Any, Protocol, TypeVar

from PySide6.QtWidgets import QWidget

from pacdesigner.state.document_context import DocumentContext

T = TypeVar("T")


class EntityComponentInspectorProtocol(Protocol):
    """Protocol for component inspector sub-widgets in the entity inspector."""

    def refresh(self, *, entity_model: Any) -> None:
        """Synchronize inputs with active entity model state.

        Args:
            entity_model: Active DrawingModel or entity instance.
        """
        ...

    def get_aspect_name(self) -> str:
        """Return the unique aspect name (e.g. 'identity', 'visual', 'movement', 'hotspot', 'obstacle')."""
        ...

    def is_applicable(self, *, entity_model: Any) -> bool:
        """Determine whether this section is valid for the given entity model.

        Args:
            entity_model: Active DrawingModel or entity instance.
        """
        ...


class EntitySectionFactoryProtocol(Protocol):
    """Protocol for factory creating a component inspector card widget."""

    def __call__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> QWidget:
        """Create a section widget instance."""
        ...


class EntityInspectorSectionRegistry:
    """Registry managing available component inspector sections for composite drawings."""

    def __init__(self) -> None:
        """Initialize empty registry."""
        self._entries: list[tuple[str, int, EntitySectionFactoryProtocol]] = []

    def register_section(
        self,
        *,
        aspect_name: str,
        priority: int,
        factory: EntitySectionFactoryProtocol,
    ) -> None:
        """Register a component section factory.

        Args:
            aspect_name: Unique aspect identifier ('visual', 'movement', etc.).
            priority: Mount order priority (lower numbers mounted first).
            factory: Callable producing the section widget.
        """
        self._entries = [e for e in self._entries if e[0] != aspect_name]
        self._entries.append((aspect_name, priority, factory))
        self._entries.sort(key=lambda item: item[1])

    def get_sections(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> list[tuple[str, QWidget]]:
        """Instantiate all registered section widgets.

        Args:
            drawing_id: Drawing identifier.
            context: DocumentContext reference.
            parent: Parent widget.

        Returns:
            List of (aspect_name, widget) pairs sorted by priority.
        """
        result: list[tuple[str, QWidget]] = []
        for aspect_name, _, factory in self._entries:
            widget = factory(drawing_id=drawing_id, context=context, parent=parent)
            result.append((aspect_name, widget))
        return result
