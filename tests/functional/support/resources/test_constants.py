"""Standardized Color Palette, Dimensions & Identifiers for Synthetic Test Assets.

This module defines the single source of truth for all synthetic test resources:
- RGBA color constants for backgrounds, foregrounds, static objects, items, and character hues.
- Multipliers for LPC and manifest spritesheet grid color encoding.
- Dimension specifications (LPC standard 64x64, screen resolution 640x360).
"""

# ---------------------------------------------------------------------------
# 1. Screen & Sprite Dimensions
# ---------------------------------------------------------------------------
TEST_SCREEN_WIDTH = 640
TEST_SCREEN_HEIGHT = 360

LPC_FRAME_WIDTH = 64
LPC_FRAME_HEIGHT = 64
LPC_MAX_ROWS = 21
LPC_MAX_COLS = 13

# ---------------------------------------------------------------------------
# 2. Scene Layer RGBA Colors
# ---------------------------------------------------------------------------
# Background Layer 0
COLOR_BG_PRIMARY = (40, 60, 90, 255)  # Dark Slate Blue (Primary Scene)
COLOR_BG_SECONDARY = (50, 40, 60, 255)  # Dark Purple (Secondary Scene)

# Foreground Layer 2 with transparent cutouts
COLOR_FG_PRIMARY = (30, 30, 30, 255)  # Charcoal Dark Grey
COLOR_TRANSPARENT = (0, 0, 0, 0)  # Transparent Cutout

# ---------------------------------------------------------------------------
# 3. Static Scenery Objects & Inventory Item Icons
# ---------------------------------------------------------------------------
COLOR_OBJECT_STATIC_BOX = (255, 200, 0, 255)  # Gold / Yellow static obstacle
COLOR_ITEM_KEY_PRIMARY = (180, 100, 40, 255)  # Bronze / Brown key item
COLOR_ITEM_KEY_SECONDARY = (120, 180, 220, 255)  # Cyan / Silver item
COLOR_ITEM_COLLECTIBLE = (0, 220, 100, 255)  # Emerald Green pickup item

# ---------------------------------------------------------------------------
# 4. Character Base Blue-Channel Identification Hues
# ---------------------------------------------------------------------------
CHARACTER_BLUE_PLAYER = 180  # Player Character base blue tint
CHARACTER_BLUE_NPC = 50  # NPC Character base blue tint

# ---------------------------------------------------------------------------
# 5. Grid Encoding Multipliers & Special Anchors
# ---------------------------------------------------------------------------
# LPC Grid Matrix Encoding:
# - Left half (x < frame_width / 2): Red channel encodes action/direction Row
LPC_ROW_STEP_MULTIPLIER = 10  # R = min(255, (row + 1) * 10)

# - Right half (x >= frame_width / 2): Green channel encodes animation Frame / Column
LPC_COL_STEP_MULTIPLIER = 15  # G = min(255, (col + 1) * 15)

# Ground Pivot Anchor (Bottom-Center pixel of each frame cell: cell_x=32, cell_y=63)
COLOR_GROUND_PIVOT_ANCHOR = (255, 255, 255, 255)

# Manifest spritesheet outer 1-pixel border color
COLOR_MANIFEST_FRAME_BORDER = (255, 255, 255, 255)
