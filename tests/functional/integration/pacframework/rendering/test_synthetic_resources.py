"""Unit tests for synthetic test resource generation and pixel assertion helpers."""

from pathlib import Path

from tests.functional.support.helpers.pixel_assert import (
    assert_pixel_color,
    calculate_lpc_expected_color,
    get_pixel_color,
)
from tests.functional.support.resources.generator import (
    create_lpc_spritesheet,
    create_manifest_spritesheet,
    create_solid_image,
    generate_all_synthetic_test_resources,
)
from tests.functional.support.resources.test_constants import (
    CHARACTER_BLUE_PLAYER,
    COLOR_FG_PRIMARY,
    COLOR_GROUND_PIVOT_ANCHOR,
    COLOR_MANIFEST_FRAME_BORDER,
    COLOR_TRANSPARENT,
    LPC_FRAME_HEIGHT,
    LPC_FRAME_WIDTH,
    LPC_MAX_COLS,
    LPC_MAX_ROWS,
)
from tests.support.paths import SUPPORT_RESOURCES_DIR


def test_generator_creates_all_expected_assets(tmp_path: Path):
    """
    Scenario: Verify synthetic resource batch generation.
    Components: tests.resources.generator
    Given: Clean or existing test resources directory.
    When: generate_all_synthetic_test_resources() is invoked.
    Then: All expected background, foreground, spritesheet, and item assets are created on disk.
    """
    generate_all_synthetic_test_resources()

    assert (SUPPORT_RESOURCES_DIR / "backgrounds" / "bg_scene_primary.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "backgrounds" / "bg_scene_secondary.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "backgrounds" / "fg_scene_primary.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "player" / "player_sheet.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "characters" / "npc_sheet.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "ellipse_sprite.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "patrol_sprite.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "stationary_sprite.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "pickup_sprite.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "objects" / "static_box.png").exists()
    assert (SUPPORT_RESOURCES_DIR / "data" / "inventory" / "item_key_primary.png").exists()


def test_solid_image_and_cutouts(tmp_path: Path):
    """
    Scenario: Verify solid image generation with alpha cutouts.
    Components: tests.resources.generator
    Given: A target path and foreground dimensions.
    When: create_solid_image is called with rectangular cutouts.
    Then: Pixels inside cutout region have Alpha 0, while border pixels are opaque.
    """
    test_img = tmp_path / "test_fg.png"
    create_solid_image(test_img, 100, 100, color=COLOR_FG_PRIMARY, cutouts=[(20, 20, 80, 80)])

    # Corner pixel should be opaque foreground color
    assert_pixel_color(test_img, (0, 0), COLOR_FG_PRIMARY)

    # Center cutout should be fully transparent (Alpha = 0)
    assert_pixel_color(test_img, (50, 50), COLOR_TRANSPARENT)


def test_lpc_color_encoding_and_math_prediction(tmp_path: Path):
    """
    Scenario: Verify LPC spritesheet row/col color encoding matches the math verifier.
    Components: tests.resources.generator, tests.helpers.pixel_assert
    Given: A generated LPC spritesheet with 64x64 grid cells.
    When: calculate_lpc_expected_color is compared with actual pixel colors on disk.
    Then: Exact RGB match is confirmed for row channel, column channel, and ground pivot anchor.
    """
    test_sheet = tmp_path / "test_lpc.png"
    create_lpc_spritesheet(
        test_sheet,
        rows=LPC_MAX_ROWS,
        cols=LPC_MAX_COLS,
        frame_size=(LPC_FRAME_WIDTH, LPC_FRAME_HEIGHT),
        base_blue=CHARACTER_BLUE_PLAYER,
    )

    # Test Row 8 (Walk North, index 8), Col 2 (Frame 2)
    row = 8
    col = 2
    x_offset = col * LPC_FRAME_WIDTH
    y_offset = row * LPC_FRAME_HEIGHT

    # Left half: R = (8+1)*10 = 90, G = 0, B = 180, A = 255
    expected_left = calculate_lpc_expected_color((row, col), (10, 10), base_blue=CHARACTER_BLUE_PLAYER)
    assert expected_left == (90, 0, CHARACTER_BLUE_PLAYER, 255)
    assert_pixel_color(test_sheet, (x_offset + 10, y_offset + 10), expected_left)

    # Right half: R = 0, G = (2+1)*15 = 45, B = 180, A = 255
    expected_right = calculate_lpc_expected_color((row, col), (45, 10), base_blue=CHARACTER_BLUE_PLAYER)
    assert expected_right == (0, 45, CHARACTER_BLUE_PLAYER, 255)
    assert_pixel_color(test_sheet, (x_offset + 45, y_offset + 10), expected_right)

    # Pivot anchor at bottom-center (cell_x=32, cell_y=63) -> COLOR_GROUND_PIVOT_ANCHOR
    expected_pivot = calculate_lpc_expected_color((row, col), (32, 63), base_blue=CHARACTER_BLUE_PLAYER)
    assert expected_pivot == COLOR_GROUND_PIVOT_ANCHOR
    assert_pixel_color(test_sheet, (x_offset + 32, y_offset + 63), expected_pivot)


def test_manifest_spritesheet_generation(tmp_path: Path):
    """
    Scenario: Verify custom manifest spritesheet generation and pixel borders.
    Components: tests.resources.generator, tests.helpers.pixel_assert
    Given: A target path and custom grid dimensions.
    When: create_manifest_spritesheet is called.
    Then: Outer border pixels are white and interior cell pixels are tinted.
    """
    test_manifest_sheet = tmp_path / "test_manifest.png"
    create_manifest_spritesheet(test_manifest_sheet, (2, 2), frame_width=16, frame_height=16)

    # Outer border of cell (0,0) is white COLOR_MANIFEST_FRAME_BORDER
    assert_pixel_color(test_manifest_sheet, (0, 0), COLOR_MANIFEST_FRAME_BORDER)
    # Inner content pixel is tinted
    inner_color = get_pixel_color(test_manifest_sheet, 5, 5)
    assert inner_color[3] == 255
    assert inner_color != COLOR_MANIFEST_FRAME_BORDER
