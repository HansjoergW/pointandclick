"""Mutators for updating drawing attributes and embedded hotspots."""

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.models import SceneModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class DrawingMutator:
    """Encapsulates mutation operations on scene drawing entities and their hotspots."""

    @classmethod
    def update_drawing_properties(
        cls,
        *,
        scene: SceneModel,
        drawing_id: str,
        image: str | None = None,
        drawbox: PixelBoundingBox | None = None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
        scale: float | None = None,
        speed: float | None = None,
        draw_shadow: bool | None = None,
        blocks_movement: bool | None = None,
        obstacle_depth_y: int | None = None,
        obstacle_width: int | None = None,
    ) -> bool:
        """Update configurable properties of a drawing.

        Args:
            scene: Target SceneModel.
            drawing_id: Target drawing identifier.
            image: Optional relative asset image path.
            drawbox: Optional BoundingBox bounds.
            anchor_offset_y: Optional vertical anchor offset in pixels.
            elevation: Optional hover elevation above the ground plane in pixels.
            scale: Optional visual scale factor.
            speed: Optional movement speed in pixels per second.
            draw_shadow: Optional shadow rendering flag.
            blocks_movement: Optional blocking pathfinding flag.
            obstacle_depth_y: Optional vertical obstacle thickness.
            obstacle_width: Optional explicit horizontal obstacle width.

        Returns:
            True if drawing was found and updated, False otherwise.
        """
        drawing = SceneIO.find_drawing(scene=scene, drawing_id=drawing_id)
        if drawing is None:
            return False
        if image is not None and isinstance(
            drawing, (StaticImageDrawingModel, MovingImageDrawingModel, AnimatedSpriteDrawingModel)
        ):
            drawing.image = image
        if drawbox is not None:
            drawing.drawbox = drawbox
        if anchor_offset_y is not None:
            drawing.anchor_offset_y = anchor_offset_y
        if elevation is not None:
            drawing.elevation = elevation
        if scale is not None and isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            drawing.scale = scale
        if speed is not None and isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            drawing.speed = speed
        if draw_shadow is not None and isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
            drawing.draw_shadow = draw_shadow
        if blocks_movement is not None:
            drawing.blocks_movement = blocks_movement
        if obstacle_depth_y is not None:
            drawing.obstacle_depth_y = obstacle_depth_y
        if obstacle_width is not None:
            drawing.obstacle_width = obstacle_width if obstacle_width > 0 else None
        return True

    @classmethod
    def update_drawing_hotspot(
        cls,
        *,
        scene: SceneModel,
        drawing_id: str,
        name: str | None = None,
        walk_to: PixelPoint | None = None,
        actions: dict[str, str] | None = None,
    ) -> str | None:
        """Update embedded hotspot attributes on a drawing.

        Args:
            scene: Target SceneModel.
            drawing_id: Target drawing identifier.
            name: Optional new display name.
            walk_to: Optional new walk-to point.
            actions: Optional verb-action map.

        Returns:
            The hotspot ID if found and updated, None otherwise.
        """
        drawing = SceneIO.find_drawing(scene=scene, drawing_id=drawing_id)
        if drawing is None or drawing.hotspot is None:
            return None
        if name is not None:
            drawing.hotspot.name = name
        if walk_to is not None:
            drawing.hotspot.walk_to = walk_to
        if actions is not None:
            drawing.hotspot.actions = actions
        return drawing.hotspot.id or drawing_id
