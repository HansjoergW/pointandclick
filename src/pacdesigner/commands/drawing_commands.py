"""Reversible commands for scene drawing manipulations and dynamic component lifecycle."""

from typing import TYPE_CHECKING, Any, override

from pydantic import BaseModel

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import SceneAudioConfig
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class MoveDrawingCommand(BaseCommand):
    """Reversible command translating a static drawing's ground anchor position."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        delta_x: int,
        delta_y: int,
        text: str = "Move Drawing",
    ) -> None:
        """Initialize MoveDrawingCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            delta_x: Horizontal shift in virtual pixels.
            delta_y: Vertical shift in virtual pixels.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._delta_x: int = delta_x
        self._delta_y: int = delta_y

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
        self._saved_emitters: list[AudioEmitterModel] = []
        if context.scene.audio is not None:
            self._saved_emitters = [
                em.model_copy(deep=True) for em in context.scene.audio.emitters if em.target_entity_id == drawing_id
            ]

    @override
    def redo(self) -> None:
        """Remove drawing and any bound audio emitters from scene and notify listeners."""
        if not self._saved_drawing:
            return
        self._context.scene.scenery.drawings = [
            d for d in self._context.scene.scenery.drawings if d.id != self._drawing_id
        ]
        if self._context.scene.audio is not None and self._saved_emitters:
            self._context.scene.audio.emitters = [
                em for em in self._context.scene.audio.emitters if em.target_entity_id != self._drawing_id
            ]
        if self._context.selected_item_id == self._drawing_id:
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if self._saved_emitters:
            self._context.environment_changed.emit()
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore previously removed drawing and its bound audio emitters back into scene."""
        if self._saved_drawing and not any(d.id == self._drawing_id for d in self._context.scene.scenery.drawings):
            self._context.scene.scenery.drawings.append(self._saved_drawing)
            if self._saved_emitters:
                if self._context.scene.audio is None:
                    self._context.scene.audio = SceneAudioConfig()
                existing_ids = {em.id for em in self._context.scene.audio.emitters}
                for em in self._saved_emitters:
                    if em.id not in existing_ids:
                        self._context.scene.audio.emitters.append(em.model_copy(deep=True))
            self._context.set_selection(item_id=self._drawing_id)
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)
            if self._saved_emitters:
                self._context.environment_changed.emit()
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
            elif component_type == "audio":
                existing = context.get_drawing_audio_emitter(drawing_id=drawing_id)
                self._old_data = existing.model_copy(deep=True) if existing is not None else None
        self._attached_emitter_id: str | None = None

    def _build_default_audio_emitter(self) -> AudioEmitterModel:
        """Create a default AudioEmitterModel with a unique ID bound to this drawing."""
        existing_ids = {em.id for em in self._context.scene.audio.emitters} if self._context.scene.audio else set()
        base_id = f"{self._drawing_id}_audio"
        emitter_id = base_id
        suffix = 2
        while emitter_id in existing_ids:
            emitter_id = f"{base_id}_{suffix}"
            suffix += 1
        return AudioEmitterModel(
            id=emitter_id,
            file="",
            bus=AudioBus.SFX,
            target_entity_id=self._drawing_id,
        )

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
                drawing.movement = self._component_data or StationaryMovementConfig(position=PixelPoint(x=100, y=100))
        elif self._component_type == "obstacle":
            drawing.blocks_movement = True
            drawing.obstacle_depth_y = 20
        elif self._component_type == "audio":
            if self._context.scene.audio is None:
                self._context.scene.audio = SceneAudioConfig()
            emitter = (
                self._component_data.model_copy(deep=True)
                if isinstance(self._component_data, AudioEmitterModel)
                else self._build_default_audio_emitter()
            )
            self._attached_emitter_id = emitter.id
            self._context.scene.audio.emitters = [
                em for em in self._context.scene.audio.emitters if em.target_entity_id != self._drawing_id
            ]
            self._context.scene.audio.emitters.append(emitter)

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if self._component_type == "audio":
            self._context.environment_changed.emit()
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
        elif self._component_type == "audio" and self._context.scene.audio is not None:
            self._context.scene.audio.emitters = [
                em
                for em in self._context.scene.audio.emitters
                if em.id != self._attached_emitter_id and em.target_entity_id != self._drawing_id
            ]
            if isinstance(self._old_data, AudioEmitterModel):
                self._context.scene.audio.emitters.append(self._old_data.model_copy(deep=True))

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if self._component_type == "audio":
            self._context.environment_changed.emit()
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
            elif component_type == "audio":
                existing = context.get_drawing_audio_emitter(drawing_id=drawing_id)
                self._saved_data = existing.model_copy(deep=True) if existing is not None else None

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
        elif self._component_type == "audio" and self._context.scene.audio is not None:
            self._context.scene.audio.emitters = [
                em for em in self._context.scene.audio.emitters if em.target_entity_id != self._drawing_id
            ]

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if self._component_type == "audio":
            self._context.environment_changed.emit()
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
        elif self._component_type == "audio":
            if self._context.scene.audio is None:
                self._context.scene.audio = SceneAudioConfig()
            if isinstance(self._saved_data, AudioEmitterModel):
                self._context.scene.audio.emitters.append(self._saved_data.model_copy(deep=True))

        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if self._component_type == "audio":
            self._context.environment_changed.emit()
        self._context.scene_structure_changed.emit()


class UpdateDrawingAssetCommand(BaseCommand):
    """Reversible command atomically updating a drawing's image and optional object_id."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        new_image: str,
        new_object_id: str | None = None,
        text: str = "Update Drawing Asset",
    ) -> None:
        """Initialize UpdateDrawingAssetCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_image: New relative asset path (standalone image or Object-Sheet Manifest).
            new_object_id: New optional Object-Sheet object_id (None for standalone images).
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_image: str = new_image
        self._new_object_id: str | None = new_object_id
        self._old_image: str = ""
        self._old_object_id: str | None = None

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)):
            self._old_image = drawing.image
            self._old_object_id = drawing.object_id
        elif isinstance(drawing, AnimatedSpriteDrawingModel):
            self._old_image = drawing.image

    def _apply_asset(self, *, image: str, object_id: str | None) -> None:
        """Atomically validate and update the target drawing's (image, object_id) pair."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)):
            payload = drawing.model_dump(by_alias=True)
            payload["image"] = image
            payload["object_id"] = object_id
            validated = type(drawing).model_validate(payload)
            drawing.image = validated.image
            drawing.object_id = validated.object_id
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)
        elif isinstance(drawing, AnimatedSpriteDrawingModel):
            drawing.image = image
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new (image, object_id) pair atomically."""
        self._apply_asset(image=self._new_image, object_id=self._new_object_id)

    @override
    def undo(self) -> None:
        """Restore the previous (image, object_id) pair atomically."""
        self._apply_asset(image=self._old_image, object_id=self._old_object_id)


class UpdateDrawingFlipCommand(BaseCommand):
    """Reversible command updating load-time horizontal/vertical flip flags on a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        new_flip_x: bool,
        new_flip_y: bool,
        text: str = "Update Drawing Flip",
    ) -> None:
        """Initialize UpdateDrawingFlipCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            new_flip_x: New horizontal flip flag.
            new_flip_y: New vertical flip flag.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_flip_x: bool = bool(new_flip_x)
        self._new_flip_y: bool = bool(new_flip_y)
        self._old_flip_x: bool = False
        self._old_flip_y: bool = False

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)):
            self._old_flip_x = drawing.is_flipped_x
            self._old_flip_y = drawing.is_flipped_y

    def _apply_flip(self, *, flip_x: bool, flip_y: bool) -> None:
        """Apply flip flags to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel)):
            drawing.is_flipped_x = flip_x
            drawing.is_flipped_y = flip_y
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new flip_x and flip_y flags."""
        self._apply_flip(flip_x=self._new_flip_x, flip_y=self._new_flip_y)

    @override
    def undo(self) -> None:
        """Restore the previous flip_x and flip_y flags."""
        self._apply_flip(flip_x=self._old_flip_x, flip_y=self._old_flip_y)


class UpdateDrawingShadowCommand(BaseCommand):
    """Reversible command updating ground drop-shadow rendering on a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        draw_shadow: bool | None,
        text: str = "Toggle Drawing Drop Shadow",
    ) -> None:
        """Initialize UpdateDrawingShadowCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            draw_shadow: New drop-shadow rendering flag, or ``None`` to inherit from manifest defaults.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_draw_shadow: bool | None = bool(draw_shadow) if draw_shadow is not None else None
        self._old_draw_shadow: bool | None = None

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        if isinstance(drawing, (AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
            self._old_draw_shadow = drawing.draw_shadow

    def _apply_shadow(self, *, draw_shadow: bool | None) -> None:
        """Apply draw_shadow flag to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if isinstance(drawing, AnimatedSpriteDrawingModel):
            drawing.draw_shadow = draw_shadow
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)
        elif isinstance(drawing, MovingImageDrawingModel):
            drawing.draw_shadow = bool(draw_shadow) if draw_shadow is not None else False
            self._context._set_dirty(is_dirty=True)
            self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new draw_shadow flag."""
        self._apply_shadow(draw_shadow=self._new_draw_shadow)

    @override
    def undo(self) -> None:
        """Restore the previous draw_shadow flag."""
        self._apply_shadow(draw_shadow=self._old_draw_shadow)


class UpdateDrawingVerticalOffsetsCommand(BaseCommand):
    """Reversible command updating anchor_offset_y and/or elevation on a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        anchor_offset_y: int | None = None,
        clear_anchor_offset_y: bool = False,
        elevation: int | None = None,
        clear_elevation: bool = False,
        old_anchor_offset_y: int | None = None,
        has_old_anchor_offset_y: bool = False,
        old_elevation: int | None = None,
        has_old_elevation: bool = False,
        text: str = "Update Drawing Vertical Offsets",
    ) -> None:
        """Initialize UpdateDrawingVerticalOffsetsCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            anchor_offset_y: Optional new vertical anchor offset override in pixels.
            clear_anchor_offset_y: When True, clears anchor_offset_y override back to None (inherit).
            elevation: Optional new hover elevation override in virtual pixels.
            clear_elevation: When True, clears elevation override back to None (inherit).
            old_anchor_offset_y: Optional explicit baseline anchor_offset_y (for two-tier preview commits).
            has_old_anchor_offset_y: When True, uses ``old_anchor_offset_y`` even when it is ``None``.
            old_elevation: Optional explicit baseline elevation (for two-tier preview commits).
            has_old_elevation: When True, uses ``old_elevation`` even when it is ``None``.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_anchor_offset_y: int | None = anchor_offset_y
        self._clear_anchor_offset_y: bool = clear_anchor_offset_y
        self._update_anchor_offset_y: bool = anchor_offset_y is not None or clear_anchor_offset_y

        self._new_elevation: int | None = elevation
        self._clear_elevation: bool = clear_elevation
        self._update_elevation: bool = elevation is not None or clear_elevation

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        current_anchor: int | None = drawing.anchor_offset_y if drawing is not None else None
        current_elevation: int | None = drawing.elevation if drawing is not None else None
        self._old_anchor_offset_y: int | None = (
            old_anchor_offset_y if (has_old_anchor_offset_y or old_anchor_offset_y is not None) else current_anchor
        )
        self._old_elevation: int | None = (
            old_elevation if (has_old_elevation or old_elevation is not None) else current_elevation
        )

    def _apply_offsets(self, *, anchor_offset_y: int | None, elevation: int | None) -> None:
        """Apply vertical offsets to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if self._update_anchor_offset_y:
            drawing.anchor_offset_y = anchor_offset_y
        if self._update_elevation:
            drawing.elevation = elevation
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new vertical offsets."""
        target_anchor = None if self._clear_anchor_offset_y else self._new_anchor_offset_y
        target_elevation = None if self._clear_elevation else self._new_elevation
        self._apply_offsets(anchor_offset_y=target_anchor, elevation=target_elevation)

    @override
    def undo(self) -> None:
        """Restore the previous vertical offsets."""
        self._apply_offsets(
            anchor_offset_y=self._old_anchor_offset_y,
            elevation=self._old_elevation,
        )


class UpdateDrawingObstacleCommand(BaseCommand):
    """Reversible command updating obstacle blocking and footprint dimensions on a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        blocks_movement: bool | None = None,
        obstacle_depth_y: int | None = None,
        obstacle_width: int | None = None,
        clear_obstacle_width: bool = False,
        old_blocks_movement: bool | None = None,
        old_obstacle_depth_y: int | None = None,
        old_obstacle_width: int | None = None,
        has_old_obstacle_width: bool = False,
        text: str = "Update Drawing Obstacle",
    ) -> None:
        """Initialize UpdateDrawingObstacleCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the target drawing.
            blocks_movement: Optional new obstacle movement-blocking flag.
            obstacle_depth_y: Optional new obstacle Y-depth in pixels.
            obstacle_width: Optional new explicit obstacle width in pixels.
            clear_obstacle_width: When True, resets obstacle_width back to None (Auto).
            old_blocks_movement: Optional explicit baseline blocks_movement value.
            old_obstacle_depth_y: Optional explicit baseline obstacle_depth_y (for two-tier preview commits).
            old_obstacle_width: Optional explicit baseline obstacle_width (for two-tier preview commits).
            has_old_obstacle_width: When True, uses ``old_obstacle_width`` even when it is ``None``.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._new_blocks_movement: bool | None = blocks_movement
        self._update_blocks_movement: bool = blocks_movement is not None

        self._new_obstacle_depth_y: int | None = obstacle_depth_y
        self._update_obstacle_depth_y: bool = obstacle_depth_y is not None

        self._new_obstacle_width: int | None = obstacle_width
        self._clear_obstacle_width: bool = clear_obstacle_width
        self._update_obstacle_width: bool = obstacle_width is not None or clear_obstacle_width

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        current_blocks: bool = drawing.blocks_movement if drawing is not None else False
        current_depth: int = drawing.obstacle_depth_y if drawing is not None else 6
        current_width: int | None = drawing.obstacle_width if drawing is not None else None

        self._old_blocks_movement: bool = old_blocks_movement if old_blocks_movement is not None else current_blocks
        self._old_obstacle_depth_y: int = old_obstacle_depth_y if old_obstacle_depth_y is not None else current_depth
        self._old_obstacle_width: int | None = (
            old_obstacle_width if (has_old_obstacle_width or old_obstacle_width is not None) else current_width
        )

    def _apply_obstacle(
        self,
        *,
        blocks_movement: bool | None,
        obstacle_depth_y: int | None,
        obstacle_width: int | None,
    ) -> None:
        """Apply obstacle properties to the target drawing and emit drawing_changed."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if self._update_blocks_movement and blocks_movement is not None:
            drawing.blocks_movement = blocks_movement
        if self._update_obstacle_depth_y and obstacle_depth_y is not None:
            drawing.obstacle_depth_y = obstacle_depth_y
        if self._update_obstacle_width:
            drawing.obstacle_width = obstacle_width
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)

    @override
    def redo(self) -> None:
        """Apply the new obstacle properties."""
        target_width = None if self._clear_obstacle_width else self._new_obstacle_width
        self._apply_obstacle(
            blocks_movement=self._new_blocks_movement,
            obstacle_depth_y=self._new_obstacle_depth_y,
            obstacle_width=target_width,
        )

    @override
    def undo(self) -> None:
        """Restore the previous obstacle properties."""
        self._apply_obstacle(
            blocks_movement=self._old_blocks_movement,
            obstacle_depth_y=self._old_obstacle_depth_y,
            obstacle_width=self._old_obstacle_width,
        )
