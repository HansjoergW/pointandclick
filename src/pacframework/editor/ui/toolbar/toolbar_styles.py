"""UI styles and color tokens for Editor UI Shell and Toolbar widgets."""

from typing import Final

from arcade.gui.widgets.buttons import UIFlatButtonStyle
from arcade.types.color import Color

# Core Editor UI Theme Colors
COLOR_UI_BG_DARK: Final[Color] = Color(18, 22, 28, 250)
COLOR_PANEL_BG: Final[Color] = Color(24, 28, 36, 245)
COLOR_PANEL_BORDER: Final[Color] = Color(45, 55, 72, 255)
COLOR_CARD_BG: Final[Color] = Color(30, 36, 48, 255)
COLOR_ROW_HOVER: Final[Color] = Color(38, 46, 62, 255)
COLOR_ROW_SELECTED: Final[Color] = Color(45, 75, 125, 255)
COLOR_BADGE_BG: Final[Color] = Color(45, 55, 75, 255)

COLOR_TEXT_PRIMARY: Final[Color] = Color(220, 225, 235, 255)
COLOR_TEXT_MUTED: Final[Color] = Color(140, 150, 165, 255)
COLOR_TEXT_ACCENT: Final[Color] = Color(100, 200, 255, 255)
COLOR_ACCENT_PRIMARY: Final[Color] = Color(70, 130, 220, 255)
COLOR_ACCENT_SUCCESS: Final[Color] = Color(76, 175, 80, 255)

# Toolbar Button Style
STYLE_TOOLBAR_BUTTON: Final[dict[str, UIFlatButtonStyle]] = {
    "normal": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(215, 225, 240, 255),
        bg=Color(34, 40, 52, 255),
        border=Color(50, 60, 80, 255),
        border_width=1,
    ),
    "hover": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(48, 58, 76, 255),
        border=Color(70, 130, 220, 255),
        border_width=1,
    ),
    "press": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(60, 100, 180, 255),
        border=Color(120, 180, 255, 255),
        border_width=1,
    ),
    "disabled": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(100, 110, 120, 255),
        bg=Color(22, 26, 34, 255),
        border=None,
        border_width=0,
    ),
}

# Toggle Button Active Style
STYLE_TOOLBAR_TOGGLE_ACTIVE: Final[dict[str, UIFlatButtonStyle]] = {
    "normal": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(45, 85, 145, 255),
        border=Color(90, 160, 255, 255),
        border_width=1,
    ),
    "hover": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(55, 105, 175, 255),
        border=Color(120, 185, 255, 255),
        border_width=1,
    ),
    "press": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(70, 125, 205, 255),
        border=Color(140, 205, 255, 255),
        border_width=1,
    ),
    "disabled": UIFlatButtonStyle(
        font_size=10,
        font_name=("calibri", "arial"),
        font_color=Color(100, 110, 120, 255),
        bg=Color(22, 26, 34, 255),
        border=None,
        border_width=0,
    ),
}
