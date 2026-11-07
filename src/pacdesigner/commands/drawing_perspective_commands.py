"""Reversible commands for updating Drawing model perspective scaling."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.scene.models import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateDrawingPerspectiveScalingCommand(BaseCommand):
    """Reversible command modifying or removing a drawing's perspective scaling."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        perspective_scaling: PerspectiveScalingModel | None,
        clear_perspective_scaling: bool = False,
        text: str = "Update Drawing Perspective Scaling",
    ) -> None:
        """Initialize UpdateDrawingPerspectiveScalingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Target drawing identifier.
            perspective_scaling: New perspective scaling settings or None.
            clear_perspective_scaling: Whether perspective scaling should be explicitly cleared.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_scaling: PerspectiveScalingModel | None = (
            perspective_scaling.model_copy(deep=True) if perspective_scaling is not None else None
        )
        self._clear: bool = clear_perspective_scaling

        drawing = context.get_drawing(drawing_id=drawing_id)
        self._old_scaling: PerspectiveScalingModel | None = None
        if (
            isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel))
            and drawing.perspective_scaling is not None
        ):
            self._old_scaling = drawing.perspective_scaling.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Apply new perspective scaling to drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        if self._clear:
            drawing.perspective_scaling = None
        else:
            drawing.perspective_scaling = (
                self._new_scaling.model_copy(deep=True) if self._new_scaling is not None else None
            )
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)

    @override
    def undo(self) -> None:
        """Restore previous perspective scaling configuration on drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        drawing.perspective_scaling = self._old_scaling.model_copy(deep=True) if self._old_scaling is not None else None
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
