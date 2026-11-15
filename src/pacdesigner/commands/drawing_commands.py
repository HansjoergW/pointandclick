"""Reversible commands for scene drawing manipulations and dynamic component lifecycle."""

from typing import TYPE_CHECKING, Any, override

from pydantic import BaseModel

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class MoveDrawingCommand(BaseCommand):
    """Reversible command translating a drawing's drawbox coordinates."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        delta_x: float,
        delta_y: float,
        text: str = "Move Drawing",
    ) -> None:
        """Initialize MoveDrawingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            delta_x: Horizontal shift in game units.
            delta_y: Vertical shift in game units.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._delta_x: float = float(delta_x)
        self._delta_y: float = float(delta_y)

    @override
    def redo(self) -> None:
        """Apply the translation delta to the target drawing."""
        self._context.move_drawing(
            drawing_id=self._drawing_id,
            delta_x=self._delta_x,
            delta_y=self._delta_y,
        )

    @override
    def undo(self) -> None:
        """Revert the translation delta on the target drawing."""
        self._context.move_drawing(
            drawing_id=self._drawing_id,
            delta_x=-self._delta_x,
            delta_y=-self._delta_y,
        )


class AddDrawingCommand(BaseCommand):
    """Reversible command adding a new drawing entity to scene."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing: DrawingBaseModel,
        text: str = "Add Drawing",
    ) -> None:
        """Initialize AddDrawingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing: DrawingBaseModel instance.
            text: Human-readable description.
        """
        super().__init__(context=context, text=text)
        self._drawing: DrawingBaseModel = drawing

    @override
    def redo(self) -> None:
        """Add drawing to scene."""
        if not any(d.id == self._drawing.id for d in self._context.scene.scenery.drawings):
            self._context.scene.scenery.drawings.append(self._drawing)
        self._context.set_selection(item_id=self._drawing.id)
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing.id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Remove drawing from scene."""
        self._context.scene.scenery.drawings = [
            d for d in self._context.scene.scenery.drawings if d.id != self._drawing.id
        ]
        if self._context.selected_item_id == self._drawing.id:
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing.id)
        self._context.scene_structure_changed.emit()


class DeleteDrawingCommand(BaseCommand):
    """Reversible command deleting a drawing entity from scene."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        text: str = "Delete Drawing",
    ) -> None:
        """Initialize DeleteDrawingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of drawing to remove.
            text: Human-readable description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        target = context.get_drawing(drawing_id=drawing_id)
        self._saved_drawing: DrawingBaseModel | None = target.model_copy(deep=True) if target else None

    @override
    def redo(self) -> None:
        """Remove drawing from scenery model and notify document context listeners."""
        if not self._saved_drawing:
            return
        self._context.scene.scenery.drawings = [
            d for d in self._context.scene.scenery.drawings if d.id != self._drawing_id
        ]
        if self._context.selected_item_id == self._drawing_id:
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore previously removed drawing back into scenery collection."""
        if self._saved_drawing and not any(d.id == self._drawing_id for d in self._context.scene.scenery.drawings):
            self._context.scene.scenery.drawings.append(self._saved_drawing)
            self._context.set_selection(item_id=self._drawing_id)
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)
            self._context.scene_structure_changed.emit()


class AttachEntityComponentCommand(BaseCommand):
    """Reversible command attaching a component (hotspot, movement, obstacle) to a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        component_type: str,
        component_data: Any = None,
        text: str = "Attach Drawing Component",
    ) -> None:
        """Initialize AttachEntityComponentCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Target drawing identifier.
            component_type: 'hotspot', 'movement', or 'obstacle'.
            component_data: Default component data.
            text: Human-readable description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._component_type: str = component_type
        self._component_data: Any = component_data

        drawing = context.get_drawing(drawing_id=drawing_id)
        self._old_data: Any = None
        if drawing:
            if component_type == "hotspot":
                self._old_data = drawing.hotspot.model_copy(deep=True) if drawing.hotspot else None
            elif component_type == "movement":
                if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                    self._old_data = (
                        drawing.movement.model_copy(deep=True)
                        if isinstance(drawing.movement, BaseModel)
                        else drawing.movement
                    )
            elif component_type == "obstacle":
                self._old_data = (drawing.blocks_movement, drawing.obstacle_depth_y, drawing.obstacle_width)

    @override
    def redo(self) -> None:
        """Attach component to drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        if self._component_type == "hotspot":
            drawing.hotspot = self._component_data or EmbeddedHotspotModel(name="New Hotspot", actions={})
        elif self._component_type == "movement":
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                drawing.movement = self._component_data or StationaryMovementConfig(position=Point(x=100.0, y=100.0))
        elif self._component_type == "obstacle":
            drawing.blocks_movement = True
            drawing.obstacle_depth_y = 20.0

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore component state on drawing."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        if self._component_type == "hotspot":
            drawing.hotspot = self._old_data
        elif self._component_type == "movement":
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                drawing.movement = self._old_data
        elif self._component_type == "obstacle":
            if self._old_data:
                drawing.blocks_movement, drawing.obstacle_depth_y, drawing.obstacle_width = self._old_data
            else:
                drawing.blocks_movement = False

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        self._context.scene_structure_changed.emit()


class DetachEntityComponentCommand(BaseCommand):
    """Reversible command removing a component from a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        component_type: str,
        text: str = "Detach Drawing Component",
    ) -> None:
        """Initialize DetachEntityComponentCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Target drawing identifier.
            component_type: 'hotspot', 'movement', or 'obstacle'.
            text: Human-readable description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._component_type: str = component_type

        drawing = context.get_drawing(drawing_id=drawing_id)
        self._saved_data: Any = None
        if drawing:
            if component_type == "hotspot":
                self._saved_data = drawing.hotspot.model_copy(deep=True) if drawing.hotspot else None
            elif component_type == "movement":
                if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                    self._saved_data = (
                        drawing.movement.model_copy(deep=True)
                        if isinstance(drawing.movement, BaseModel)
                        else drawing.movement
                    )
            elif component_type == "obstacle":
                self._saved_data = (drawing.blocks_movement, drawing.obstacle_depth_y, drawing.obstacle_width)

    @override
    def redo(self) -> None:
        """Detach target component from drawing model and trigger refresh."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing:
            return

        if self._component_type == "hotspot":
            drawing.hotspot = None
        elif self._component_type == "movement":
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                drawing.movement = None
        elif self._component_type == "obstacle":
            drawing.blocks_movement = False

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore detached component configuration to drawing model."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not drawing or self._saved_data is None:
            return

        if self._component_type == "hotspot":
            drawing.hotspot = self._saved_data
        elif self._component_type == "movement":
            if isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
                drawing.movement = self._saved_data
        elif self._component_type == "obstacle":
            drawing.blocks_movement, drawing.obstacle_depth_y, drawing.obstacle_width = self._saved_data

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        self._context.scene_structure_changed.emit()
