"""Perspective scaling utility functions for canvas elements."""

from pacframework.core.scene.drawings import PerspectiveScalingModel


def calculate_perspective_scale(
    *, ground_y: float, base_scale: float, perspective: PerspectiveScalingModel | None
) -> float:
    """Calculates effective scale factor with runtime framework parity.

    In the pacframework runtime (MovingEntity.current_scale), if perspective scaling is configured,
    the interpolated perspective scale directly defines the entity scale (i.e. scale_near and
    scale_far are absolute scales, not multipliers on base_scale). If perspective is None,
    the entity's base_scale is used.

    Args:
        ground_y: The entity's ground anchor Y coordinate.
        base_scale: Base scaling multiplier used when perspective scaling is None.
        perspective: Perspective scaling model configuration.

    Returns:
        Effective float scaling factor.
    """
    if perspective is None:
        return base_scale

    if perspective.y_far == perspective.y_near:
        return perspective.scale_near

    y_min = min(perspective.y_near, perspective.y_far)
    y_max = max(perspective.y_near, perspective.y_far)
    clamped_y = max(y_min, min(y_max, ground_y))

    t = (clamped_y - perspective.y_near) / (perspective.y_far - perspective.y_near)
    return perspective.scale_near + t * (perspective.scale_far - perspective.scale_near)
