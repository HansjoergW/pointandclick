"""Reversible commands for drawing visual properties (drawbox, scale, speed)."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateDrawingDrawboxCommand(BaseCommand):
    """Reversible command updating the drawbox bounds on a static image drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        new_drawbox: PixelBoundingBox,
        old_drawbox: PixelBoundingBox | None = None,
        has_old_drawbox: bool = False,
        text: str = "Update Drawing Drawbox",
    ) -> None:
        """Initialize UpdateDrawingDrawboxCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_drawbox: New PixelBoundingBox drawbox bounds.
            old_drawbox: Optional pre-preview drawbox bounds; captured from live model if omitted.
            has_old_drawbox: When True, use old_drawbox verbatim even when None.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_drawbox: PixelBoundingBox = new_drawbox.model_copy(deep=True)
        self._old_drawbox: PixelBoundingBox | None = (
            old_drawbox.model_copy(deep=True) if old_drawbox is not None else None
        )

        if not has_old_drawbox and self._old_drawbox is None:
            drawing = self._context.get_drawing(drawing_id=drawing_id)
            if isinstance(drawing, StaticImageDrawingModel) and drawing.drawbox is not None:
                self._old_drawbox = drawing.drawbox.model_copy(deep=True)

    def _apply_drawbox(self, *, drawbox: PixelBoundingBox | None) -> None:
        """Apply drawbox bounds to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, StaticImageDrawingModel):
            drawing.drawbox = drawbox.model_copy(deep=True) if drawbox is not None else None
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new drawbox bounds."""
        self._apply_drawbox(drawbox=self._new_drawbox)

    @override
    def undo(self) -> None:
        """Restore the previous drawbox bounds."""
        self._apply_drawbox(drawbox=self._old_drawbox)


class UpdateDrawingScaleCommand(BaseCommand):
    """Reversible command updating the render scale on a moving or animated drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        new_scale: float,
        old_scale: float | None = None,
        text: str = "Update Drawing Scale",
    ) -> None:
        """Initialize UpdateDrawingScaleCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_scale: New scale factor.
            old_scale: Optional pre-preview scale factor; captured from live model if omitted.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_scale: float = float(new_scale)
        self._old_scale: float = float(old_scale) if old_scale is not None else 1.0

        if old_scale is None:
            drawing = self._context.get_drawing(drawing_id=drawing_id)
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                self._old_scale = float(drawing.scale)

    def _apply_scale(self, *, scale: float) -> None:
        """Apply scale factor to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            drawing.scale = scale
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new scale factor."""
        self._apply_scale(scale=self._new_scale)

    @override
    def undo(self) -> None:
        """Restore the previous scale factor."""
        self._apply_scale(scale=self._old_scale)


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
