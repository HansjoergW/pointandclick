"""Pixel Assertion and Mathematical Frame Color Verifiers for Visual Tests.

Provides utilities for:
- Reading exact RGBA pixel colors from Pillow Images, byte buffers, or Arcade Textures/Surfaces.
- Deterministic color comparison and assertion.
- Mathematical color calculation for LPC / synthetic spritesheets given (row, col).
- Visual debug export of actual vs expected buffers on test failure.
"""

from pathlib import Path

from PIL import Image
from tests.functional.support.resources.test_constants import (
    CHARACTER_BLUE_PLAYER,
    COLOR_GROUND_PIVOT_ANCHOR,
    LPC_COL_STEP_MULTIPLIER,
    LPC_FRAME_HEIGHT,
    LPC_FRAME_WIDTH,
    LPC_ROW_STEP_MULTIPLIER,
)


def get_pixel_color(image: Image.Image | Path | str, x: int, y: int) -> tuple[int, int, int, int]:
    """Get the exact RGBA color tuple at pixel coordinates (x, y).

    Args:
        image: Pillow Image or path to image.
        x: X-coordinate (0-indexed, left to right).
        y: Y-coordinate (0-indexed, top to bottom).

    Returns:
        Tuple of (Red, Green, Blue, Alpha).
    """
    if isinstance(image, (str, Path)):
        img = Image.open(image).convert("RGBA")
    else:
        img = image.convert("RGBA") if image.mode != "RGBA" else image

    return img.getpixel((x, y))  # type: ignore[return-value]


def assert_pixel_color(
    image: Image.Image | Path | str,
    point: tuple[int, int],
    expected_color: tuple[int, int, int, int],
    *,
    tolerance: int = 0,
    debug_export_path: Path | None = None,
) -> None:
    """Assert that the pixel at (x, y) matches the expected RGBA color within optional tolerance.

    Args:
        image: Pillow Image or path.
        x: X-coordinate.
        y: Y-coordinate.
        expected_color: Expected (R, G, B, A).
        tolerance: Allowed channel difference (default 0 for exact match).
        debug_export_path: Optional path to save the image if assertion fails.

    Raises:
        AssertionError: If pixel color deviates beyond tolerance.
    """
    x, y = point
    actual = get_pixel_color(image, x, y)

    diff = [abs(a - b) for a, b in zip(actual, expected_color, strict=False)]
    if any(d > tolerance for d in diff):
        if debug_export_path:
            debug_export_path.parent.mkdir(parents=True, exist_ok=True)
            img = Image.open(image) if isinstance(image, (str, Path)) else image
            img.save(debug_export_path)

        raise AssertionError(
            f"Pixel color mismatch at ({x}, {y}): expected {expected_color}, but got {actual} (diff: {diff})"
        )


def calculate_lpc_expected_color(
    grid_pos: tuple[int, int],
    cell_pos: tuple[int, int],
    *,
    frame_width: int = LPC_FRAME_WIDTH,
    frame_height: int = LPC_FRAME_HEIGHT,
    base_blue: int = CHARACTER_BLUE_PLAYER,
) -> tuple[int, int, int, int]:
    """Calculate the mathematically expected RGBA color for an LPC synthetic sprite frame.

    Args:
        row: LPC action/direction row index (0..20).
        col: Animation frame column index (0..12).
        cell_x: Relative X inside the 64x64 frame cell (0..63).
        cell_y: Relative Y inside the 64x64 frame cell (0..63).
        frame_width: Frame cell width (default 64).
        frame_height: Frame cell height (default 64).
        base_blue: Blue channel tint for character identification.

    Returns:
        Expected (R, G, B, A) color tuple.
    """
    # Check bottom-center anchor
    row, col = grid_pos
    cell_x, cell_y = cell_pos
    if cell_x == frame_width // 2 and cell_y == frame_height - 1:
        return COLOR_GROUND_PIVOT_ANCHOR

    if cell_x < frame_width // 2:
        r_val = min(255, (row + 1) * LPC_ROW_STEP_MULTIPLIER)
        return (r_val, 0, base_blue, 255)

    g_val = min(255, (col + 1) * LPC_COL_STEP_MULTIPLIER)
    return (0, g_val, base_blue, 255)
