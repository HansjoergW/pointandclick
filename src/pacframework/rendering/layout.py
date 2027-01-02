"""Canonical layout and geometry calculation functions for runtime rendering and editor tooling parity."""

from __future__ import annotations


def calculate_entity_sprite_rect(
    *,
    x: float,
    y: float,
    frame_width: float,
    frame_height: float,
    scale: float = 1.0,
    scale_x: float | None = None,
    scale_y: float | None = None,
    anchor_offset_y: float = 0.0,
    elevation: float = 0.0,
    render_y_offset: float = 0.0,
) -> tuple[float, float, float, float]:
    """Computes the bottom-left bounding rectangle for any bottom-center anchored drawable or entity.

    Args:
        x: Entity/drawable bottom-center ground anchor X coordinate.
        y: Entity/drawable bottom-center ground pivot Y coordinate.
        frame_width: Base unscaled frame or native image width in pixels.
        frame_height: Base unscaled frame or native image height in pixels.
        scale: Uniform effective scale factor used when ``scale_x`` / ``scale_y`` are not specified.
        scale_x: Optional explicit horizontal scale factor (overrides ``scale`` on X axis).
        scale_y: Optional explicit vertical scale factor (overrides ``scale`` on Y axis).
        anchor_offset_y: Vertical distance in unscaled native pixels from the bottom of the frame/image
            to the ground-contact base line (scaled by effective vertical scale ``scale_y``).
        elevation: Hover height above the ground plane in unscaled virtual pixels.
        render_y_offset: Runtime dynamic vertical drift delta in unscaled virtual pixels.

    Returns:
        tuple (min_x, min_y, width, height) in bottom-left coordinate space.
    """
    eff_sx = float(scale_x) if scale_x is not None else float(scale)
    eff_sy = float(scale_y) if scale_y is not None else float(scale)
    draw_width = float(frame_width) * eff_sx
    draw_height = float(frame_height) * eff_sy
    draw_x = float(x) - (draw_width / 2.0)
    draw_y = float(y) + float(elevation) + float(render_y_offset) - (float(anchor_offset_y) * eff_sy)
    return draw_x, draw_y, draw_width, draw_height


def calculate_entity_shadow_rect(
    *,
    x: float,
    y: float,
    radius: float,
    scale_factor: float = 1.0,
) -> tuple[float, float, float, float]:
    """Computes the bottom-left bounding rectangle for an entity drop shadow ellipse.

    Args:
        x: Entity pivot X coordinate.
        y: Entity ground pivot Y coordinate.
        radius: Base collision/shadow radius.
        scale_factor: Perspective scale ratio (current_scale / base_scale).

    Returns:
        tuple (min_x, min_y, width, height) in bottom-left coordinate space.
    """
    shadow_width = float(radius) * 2.2 * float(scale_factor)
    shadow_height = float(radius) * 0.7 * float(scale_factor)
    shadow_x = float(x) - (shadow_width / 2.0)
    shadow_y = float(y) - (shadow_height / 2.0)
    return shadow_x, shadow_y, shadow_width, shadow_height


def project_bottom_left_to_top_left(
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    scene_height: float,
) -> tuple[float, float, float, float]:
    """Deterministically projects bottom-left game space coordinates into top-left canvas coordinates.

    Args:
        x: Bottom-left X coordinate.
        y: Bottom-left Y coordinate.
        width: Bounding box width.
        height: Bounding box height.
        scene_height: Total scene canvas height.

    Returns:
        tuple (canvas_x, canvas_y, width, height) in top-left canvas space.
    """
    canvas_x = float(x)
    canvas_y = float(scene_height) - (float(y) + float(height))
    return canvas_x, canvas_y, float(width), float(height)


def calculate_parallax_layer_size(
    *,
    texture_width: float,
    texture_height: float,
    target_height: float,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
) -> tuple[float, float]:
    """Compute canonical world-space draw dimensions (width, height) for a parallax scenery layer.

    Fits the texture proportionally to ``target_height`` first, then applies independent
    ``scale_x`` and ``scale_y`` multipliers. Safely falls back to un-fitted scaled texture
    dimensions when ``texture_height <= 0`` or ``target_height <= 0``.

    Args:
        texture_width: Intrinsic texture width in pixels.
        texture_height: Intrinsic texture height in pixels.
        target_height: Scene world height (or viewport height fallback) in virtual pixels.
        scale_x: Horizontal scale multiplier (default 1.0).
        scale_y: Vertical scale multiplier (default 1.0).

    Returns:
        tuple (scaled_width, scaled_height) in virtual world pixels.
    """
    tw = float(texture_width)
    th = float(texture_height)
    sx = float(scale_x)
    sy = float(scale_y)
    if th <= 0.0 or float(target_height) <= 0.0:
        return (tw * sx, th * sy)
    base_scale = float(target_height) / th
    return (tw * base_scale * sx, float(target_height) * sy)
