"""Base drawing data models for scenes and scenery."""

from pydantic import BaseModel, Field

from pacframework.core.interactions.models import EmbeddedHotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


class DrawingBaseModel(BaseModel):
    """Base class for all drawings/animations in the scenery."""

    id: str | None = Field(default=None, description="Unique identifier for the drawing / entity.")
    visible_if: str | None = Field(
        default=None, description="Optional Ink variable condition (e.g. '!has_ring') for drawing visibility."
    )
    blocks_movement: bool = Field(
        default=False, description="Whether this scenery drawing acts as a pathfinding obstacle."
    )
    obstacle_depth_y: int = Field(
        default=6, description="Vertical depth (+/- depth_y / 2) of the blocking footprint around ground pivot."
    )
    obstacle_width: int | None = Field(
        default=None, description="Optional explicit width of the blocking footprint. Defaults to drawing/entity width."
    )
    width: int | None = Field(
        default=None,
        gt=0,
        description="Optional explicit width in integer virtual pixels (> 0); None uses native asset/frame width.",
    )
    height: int | None = Field(
        default=None,
        gt=0,
        description="Optional explicit height in integer virtual pixels (> 0); None uses native asset/frame height.",
    )
    anchor_offset_y: int | None = Field(
        default=None,
        description=(
            "Optional vertical pixels from bottom of frame/image to the object's ground-contact base line; "
            "None inherits from Sprite-Sheet Manifest defaults (or 0 for static/moving images)."
        ),
    )
    elevation: int | None = Field(
        default=None,
        description=(
            "Optional height in virtual pixels above the ground plane at which the object hovers; "
            "None inherits from Sprite-Sheet Manifest defaults (or 0 for static/moving images)."
        ),
    )
    hotspot: EmbeddedHotspotModel | None = Field(
        default=None, description="Optional embedded interaction/hotspot configuration for this drawing."
    )
    model_config = {"populate_by_name": True}

    def get_ground_position(self) -> PixelPoint | None:
        """Return the static bottom-center ground anchor position when applicable.

        Returns:
            PixelPoint ground anchor for static drawings, or None for movement-driven drawings.
        """
        return None


class PerspectiveScalingModel(BaseModel):
    """Configuration for perspective/dynamic scaling of a character based on Y position."""

    y_near: int = Field(description="Y coordinate at the near plane in virtual pixels.")
    scale_near: float = Field(description="Scale factor at the near plane.")
    y_far: int = Field(description="Y coordinate at the far plane in virtual pixels.")
    scale_far: float = Field(description="Scale factor at the far plane.")


def resolve_perspective_scaling(
    *,
    entity_scaling: PerspectiveScalingModel | None,
    is_inheriting_scene_scaling: bool,
    scene_scaling: PerspectiveScalingModel | None,
) -> PerspectiveScalingModel | None:
    """Resolve effective perspective scaling for an entity using the scene fallback hierarchy.

    Args:
        entity_scaling: Entity-specific perspective scaling override, if defined.
        is_inheriting_scene_scaling: Whether the entity inherits scene-level perspective scaling when
            ``entity_scaling`` is ``None``.
        scene_scaling: Scene-level global perspective scaling default, if configured.

    Returns:
        Effective ``PerspectiveScalingModel`` to apply, or ``None`` when perspective scaling is
        disabled or unconfigured.
    """
    if entity_scaling is not None:
        return entity_scaling
    if is_inheriting_scene_scaling:
        return scene_scaling
    return None
