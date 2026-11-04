"""Perspective scaling utility functions for canvas elements."""

from pacframework.core.scene.drawings import PerspectiveScalingModel


def calculate_perspective_scale(
    *, ground_y: float, base_scale: float, perspective: PerspectiveScalingModel | None
) -> float:
    """Calculates effective scale factor with runtime framework parity.

    Args:
        ground_y: The entity's ground anchor Y coordinate.
        base_scale: Base scaling multiplier.
        perspective: Perspective scaling model configuration.

    Returns:
        Effective float scaling factor.
    """
    if perspective is None:
        return base_scale

    if perspective.y_far == perspective.y_near:
        return base_scale * perspective.scale_near

    y_min = min(perspective.y_near, perspective.y_far)
    y_max = max(perspective.y_near, perspective.y_far)
    clamped_y = max(y_min, min(y_max, ground_y))

    t = (clamped_y - perspective.y_near) / (perspective.y_far - perspective.y_near)
    factor = perspective.scale_near + t * (perspective.scale_far - perspective.scale_near)
    return base_scale * factor
