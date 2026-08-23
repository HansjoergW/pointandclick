"""Synthetic Test Asset Generator.

Generates deterministic, lossless PNG images for testing:
- Solid background layers with coordinate markers.
- Solid foreground layers with transparent cutouts.
- Grid-encoded LPC (64x64) and custom-size character/animal spritesheets (row/col encoded in RGB channels).
- Solid-color static objects and UI icons.
"""

from pathlib import Path

from PIL import Image, ImageDraw
from tests.resources.test_constants import (
    CHARACTER_BLUE_NPC,
    CHARACTER_BLUE_PLAYER,
    COLOR_BG_PRIMARY,
    COLOR_BG_SECONDARY,
    COLOR_FG_PRIMARY,
    COLOR_GROUND_PIVOT_ANCHOR,
    COLOR_ITEM_COLLECTIBLE,
    COLOR_ITEM_KEY_PRIMARY,
    COLOR_ITEM_KEY_SECONDARY,
    COLOR_MANIFEST_FRAME_BORDER,
    COLOR_OBJECT_STATIC_BOX,
    COLOR_TRANSPARENT,
    LPC_COL_STEP_MULTIPLIER,
    LPC_FRAME_HEIGHT,
    LPC_FRAME_WIDTH,
    LPC_MAX_COLS,
    LPC_MAX_ROWS,
    LPC_ROW_STEP_MULTIPLIER,
    TEST_SCREEN_HEIGHT,
    TEST_SCREEN_WIDTH,
)

RESOURCES_DIR = Path(__file__).resolve().parent


def create_solid_image(
    path: Path,
    width: int,
    height: int,
    color: tuple[int, int, int, int] = COLOR_BG_PRIMARY,
    cutouts: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """Create a solid PNG image, optionally with transparent rectangular cutouts.

    Args:
        path: File destination.
        width: Image width.
        height: Image height.
        color: Base RGBA color.
        cutouts: List of (x1, y1, x2, y2) boxes to make transparent (RGBA=(0, 0, 0, 0)).
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (width, height), color)

    if cutouts:
        draw = ImageDraw.Draw(img)
        for box in cutouts:
            draw.rectangle(box, fill=COLOR_TRANSPARENT)

    img.save(path, format="PNG")


def create_lpc_spritesheet(
    path: Path,
    rows: int = LPC_MAX_ROWS,
    cols: int = LPC_MAX_COLS,
    frame_width: int = LPC_FRAME_WIDTH,
    frame_height: int = LPC_FRAME_HEIGHT,
    base_blue: int = CHARACTER_BLUE_PLAYER,
) -> None:
    """Generate a standard LPC grid-encoded spritesheet.

    Encoding per frame cell:
    - Left half: R = min(255, (row + 1) * LPC_ROW_STEP_MULTIPLIER) (Action/direction row)
    - Right half: G = min(255, (col + 1) * LPC_COL_STEP_MULTIPLIER) (Animation frame column)
    - Blue channel = base_blue (Character entity discriminator)
    - Bottom-center pixel (x=frame_width//2, y=frame_height-1): COLOR_GROUND_PIVOT_ANCHOR

    Args:
        path: Target PNG file path.
        rows: Number of rows (default 21 for LPC).
        cols: Max number of columns (default 13 for LPC shoot).
        frame_width: Width of single cell (default 64).
        frame_height: Height of single cell (default 64).
        base_blue: Blue channel tint for character identification.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet_w = cols * frame_width
    sheet_h = rows * frame_height
    img = Image.new("RGBA", (sheet_w, sheet_h), COLOR_TRANSPARENT)

    for row in range(rows):
        r_val = min(255, (row + 1) * LPC_ROW_STEP_MULTIPLIER)
        for col in range(cols):
            g_val = min(255, (col + 1) * LPC_COL_STEP_MULTIPLIER)
            x_start = col * frame_width
            y_start = row * frame_height

            # Fill left half with Row encoding
            for x in range(x_start, x_start + frame_width // 2):
                for y in range(y_start, y_start + frame_height):
                    img.putpixel((x, y), (r_val, 0, base_blue, 255))

            # Fill right half with Col encoding
            for x in range(x_start + frame_width // 2, x_start + frame_width):
                for y in range(y_start, y_start + frame_height):
                    img.putpixel((x, y), (0, g_val, base_blue, 255))

            # Pivot anchor marker (bottom center)
            pivot_x = x_start + frame_width // 2
            pivot_y = y_start + frame_height - 1
            img.putpixel((pivot_x, pivot_y), COLOR_GROUND_PIVOT_ANCHOR)

    img.save(path, format="PNG")


def create_manifest_spritesheet(
    path: Path,
    rows: int,
    cols: int,
    frame_width: int,
    frame_height: int,
    base_color: tuple[int, int, int] = (200, 100, 50),
) -> None:
    """Generate a custom grid spritesheet for manifest-driven animations.

    Args:
        path: Target PNG path.
        rows: Number of rows.
        cols: Number of columns.
        frame_width: Cell width.
        frame_height: Cell height.
        base_color: (R, G, B) base identifier tint.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet_w = cols * frame_width
    sheet_h = rows * frame_height
    img = Image.new("RGBA", (sheet_w, sheet_h), COLOR_TRANSPARENT)

    for row in range(rows):
        for col in range(cols):
            x_start = col * frame_width
            y_start = row * frame_height

            r_val = min(255, (base_color[0] + (row + 1) * 12) % 256)
            g_val = min(255, (base_color[1] + (col + 1) * 20) % 256)
            b_val = base_color[2]

            for x in range(x_start, x_start + frame_width):
                for y in range(y_start, y_start + frame_height):
                    # Inner 1-pixel border distinction
                    if (
                        x == x_start
                        or x == x_start + frame_width - 1
                        or y == y_start
                        or y == y_start + frame_height - 1
                    ):
                        img.putpixel((x, y), COLOR_MANIFEST_FRAME_BORDER)
                    else:
                        img.putpixel((x, y), (r_val, g_val, b_val, 255))

    img.save(path, format="PNG")


def generate_all_synthetic_test_resources() -> None:
    """Generate all synthetic PNG test assets required by tests/resources/."""
    # 1. Backgrounds & Foregrounds (Screen Resolution 640x360 standard)
    create_solid_image(
        RESOURCES_DIR / "backgrounds" / "bg_scene_primary.png",
        TEST_SCREEN_WIDTH,
        TEST_SCREEN_HEIGHT,
        COLOR_BG_PRIMARY,
    )
    create_solid_image(
        RESOURCES_DIR / "backgrounds" / "bg_scene_secondary.png",
        TEST_SCREEN_WIDTH,
        TEST_SCREEN_HEIGHT,
        COLOR_BG_SECONDARY,
    )
    create_solid_image(
        RESOURCES_DIR / "backgrounds" / "fg_scene_primary.png",
        TEST_SCREEN_WIDTH,
        TEST_SCREEN_HEIGHT,
        COLOR_FG_PRIMARY,
        cutouts=[(100, 100, 540, 300)],
    )

    # 2. Character Spritesheets (LPC)
    create_lpc_spritesheet(
        RESOURCES_DIR / "sprites" / "player" / "player_sheet.png",
        rows=LPC_MAX_ROWS,
        cols=LPC_MAX_COLS,
        base_blue=CHARACTER_BLUE_PLAYER,
    )
    create_lpc_spritesheet(
        RESOURCES_DIR / "sprites" / "characters" / "npc_sheet.png",
        rows=LPC_MAX_ROWS,
        cols=LPC_MAX_COLS,
        base_blue=CHARACTER_BLUE_NPC,
    )

    # 3. Animated Manifest Sprites (Dynamic Scenery, Ellipse, Patrol, Stationary, Pickup)
    create_manifest_spritesheet(
        RESOURCES_DIR / "sprites" / "animated" / "ellipse_sprite.png",
        rows=4,
        cols=4,
        frame_width=32,
        frame_height=32,
        base_color=(120, 60, 180),
    )
    create_manifest_spritesheet(
        RESOURCES_DIR / "sprites" / "animated" / "patrol_sprite.png",
        rows=4,
        cols=3,
        frame_width=32,
        frame_height=32,
        base_color=(150, 120, 80),
    )
    create_manifest_spritesheet(
        RESOURCES_DIR / "sprites" / "animated" / "stationary_sprite.png",
        rows=2,
        cols=4,
        frame_width=16,
        frame_height=16,
        base_color=(100, 100, 100),
    )
    create_manifest_spritesheet(
        RESOURCES_DIR / "sprites" / "animated" / "pickup_sprite.png",
        rows=1,
        cols=6,
        frame_width=24,
        frame_height=24,
        base_color=(0, 200, 150),
    )

    # 4. Static Scenery Objects & Inventory Item Icons
    create_solid_image(RESOURCES_DIR / "objects" / "static_box.png", 20, 48, COLOR_OBJECT_STATIC_BOX)
    create_solid_image(RESOURCES_DIR / "data" / "inventory" / "item_key_primary.png", 32, 32, COLOR_ITEM_KEY_PRIMARY)
    create_solid_image(
        RESOURCES_DIR / "data" / "inventory" / "item_key_secondary.png", 32, 32, COLOR_ITEM_KEY_SECONDARY
    )
    create_solid_image(RESOURCES_DIR / "data" / "inventory" / "item_collectible.png", 32, 32, COLOR_ITEM_COLLECTIBLE)


if __name__ == "__main__":
    generate_all_synthetic_test_resources()
    print("Successfully generated all synthetic test resources under tests/resources/.")
