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
        is_inheriting_perspective: bool | None = None,
        text: str = "Update Drawing Perspective Scaling",
    ) -> None:
        """Initialize UpdateDrawingPerspectiveScalingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Target drawing identifier.
            perspective_scaling: New perspective scaling settings or None.
            clear_perspective_scaling: Whether perspective scaling should be explicitly cleared.
            is_inheriting_perspective: Optional new scene perspective inheritance flag.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_scaling: PerspectiveScalingModel | None = (
            perspective_scaling.model_copy(deep=True) if perspective_scaling is not None else None
        )
        self._clear: bool = clear_perspective_scaling
        self._new_inherit: bool | None = is_inheriting_perspective

        drawing = context.get_drawing(drawing_id=drawing_id)
        self._old_scaling: PerspectiveScalingModel | None = None
        self._old_inherit: bool = True
        if isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            if drawing.perspective_scaling is not None:
                self._old_scaling = drawing.perspective_scaling.model_copy(deep=True)
            self._old_inherit = drawing.is_inheriting_perspective

    @override
    def redo(self) -> None:
        """Apply new perspective scaling and inheritance flag to drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        if self._clear:
            drawing.perspective_scaling = None
        else:
            drawing.perspective_scaling = (
                self._new_scaling.model_copy(deep=True) if self._new_scaling is not None else None
            )
        if self._new_inherit is not None:
            drawing.is_inheriting_perspective = self._new_inherit
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)

    @override
    def undo(self) -> None:
        """Restore previous perspective scaling and inheritance flag on drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            return
        drawing.perspective_scaling = self._old_scaling.model_copy(deep=True) if self._old_scaling is not None else None
        if self._new_inherit is not None:
            drawing.is_inheriting_perspective = self._old_inherit
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
