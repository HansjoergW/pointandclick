"""Protocols and typing definitions for canvas scene projection registries."""

from typing import Any, Protocol

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.protocols import MovementGizmo
from pacdesigner.state.document_context import DocumentContext


class DrawingProjectorCallable(Protocol):
    """Protocol for callables projecting a DrawingBaseModel into a DrawableElement."""

    def __call__(
        self,
        *,
        config: Any,
        context: DocumentContext,
        drawing_id: str,
        scene_height: float,
        layer_visible: bool,
    ) -> DrawableElement | None:
        """Projects a drawing model into a canvas element."""
        ...


class MovementTrajectoryProjectorCallable(Protocol):
    """Protocol for callables projecting a BaseMovementConfig into a MovementGizmo."""

    def __call__(
        self,
        *,
        config: Any,
        scene_height: float,
        render_y_offset: float = ...,
    ) -> MovementGizmo | None:
        """Projects a movement configuration into a movement trajectory gizmo."""
        ...
