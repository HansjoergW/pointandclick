"""Reversible commands for drawing visual properties (position, size, speed)."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateDrawingPositionCommand(BaseCommand):
    """Reversible command updating the bottom-center ground anchor position on a static image drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        new_position: PixelPoint,
        old_position: PixelPoint | None = None,
        text: str = "Update Drawing Position",
    ) -> None:
        """Initialize UpdateDrawingPositionCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_position: New bottom-center ground anchor PixelPoint.
            old_position: Optional pre-preview PixelPoint; captured from live model if omitted.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_position: PixelPoint = new_position.model_copy(deep=True)
        if old_position is not None:
            self._old_position: PixelPoint = old_position.model_copy(deep=True)
        else:
            drawing = self._context.get_drawing(drawing_id=drawing_id)
            if isinstance(drawing, StaticImageDrawingModel):
                self._old_position = drawing.position.model_copy(deep=True)
            else:
                self._old_position = PixelPoint(x=0, y=0)

    def _apply_position(self, *, position: PixelPoint) -> None:
        """Apply position to the target static drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, StaticImageDrawingModel):
            drawing.position = position.model_copy(deep=True)
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new ground anchor position."""
        self._apply_position(position=self._new_position)

    @override
    def undo(self) -> None:
        """Restore the previous ground anchor position."""
        self._apply_position(position=self._old_position)


class UpdateDrawingSizeCommand(BaseCommand):
    """Reversible command updating integer virtual-pixel width and height on any scene drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        new_width: int | None,
        new_height: int | None,
        old_width: int | None = None,
        old_height: int | None = None,
        use_explicit_old: bool = False,
        text: str = "Update Drawing Size",
    ) -> None:
        """Initialize UpdateDrawingSizeCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_width: New integer width (> 0) or None for native 1:1 width.
            new_height: New integer height (> 0) or None for native 1:1 height.
            old_width: Optional pre-preview width; captured from live model unless ``use_explicit_old=True``.
            old_height: Optional pre-preview height; captured from live model unless ``use_explicit_old=True``.
            use_explicit_old: When True, use ``old_width`` and ``old_height`` verbatim even when None.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_width: int | None = int(new_width) if new_width is not None else None
        self._new_height: int | None = int(new_height) if new_height is not None else None

        if use_explicit_old:
            self._old_width: int | None = int(old_width) if old_width is not None else None
            self._old_height: int | None = int(old_height) if old_height is not None else None
        else:
            drawing = self._context.get_drawing(drawing_id=drawing_id)
            if drawing is not None:
                self._old_width = drawing.width
                self._old_height = drawing.height
            else:
                self._old_width = int(old_width) if old_width is not None else None
                self._old_height = int(old_height) if old_height is not None else None

    def _apply_size(self, *, width: int | None, height: int | None) -> None:
        """Apply width and height to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is not None:
            drawing.width = width
            drawing.height = height
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new drawing size."""
        self._apply_size(width=self._new_width, height=self._new_height)

    @override
    def undo(self) -> None:
        """Restore the previous drawing size."""
        self._apply_size(width=self._old_width, height=self._old_height)


class UpdateDrawingSpeedCommand(BaseCommand):
    """Reversible command updating the movement speed on a moving or animated drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        new_speed: float,
        old_speed: float | None = None,
        text: str = "Update Drawing Speed",
    ) -> None:
        """Initialize UpdateDrawingSpeedCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_speed: New movement speed in pixels per second.
            old_speed: Optional pre-preview movement speed; captured from live model if omitted.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_speed: float = float(new_speed)
        self._old_speed: float = float(old_speed) if old_speed is not None else 100.0

        if old_speed is None:
            drawing = self._context.get_drawing(drawing_id=drawing_id)
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                self._old_speed = float(drawing.speed)

    def _apply_speed(self, *, speed: float) -> None:
        """Apply movement speed to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            drawing.speed = speed
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new movement speed."""
        self._apply_speed(speed=self._new_speed)

    @override
    def undo(self) -> None:
        """Restore the previous movement speed."""
        self._apply_speed(speed=self._old_speed)
