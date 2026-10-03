"""UI styles and color definitions for ScenePickerDialog widgets."""

from typing import Final

from arcade.gui.widgets.buttons import UIFlatButtonStyle
from arcade.gui.widgets.text import UIInputTextStyle
from arcade.types.color import Color

STYLE_ITEM_DEFAULT: Final[dict[str, UIFlatButtonStyle]] = {
    "normal": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(200, 210, 225, 255),
        bg=Color(30, 36, 48, 255),
        border=None,
        border_width=0,
    ),
    "hover": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(45, 60, 85, 255),
        border=Color(70, 130, 220, 255),
        border_width=1,
    ),
    "press": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(60, 100, 180, 255),
        border=Color(120, 180, 255, 255),
        border_width=1,
    ),
    "disabled": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(100, 110, 120, 255),
        bg=Color(20, 24, 32, 255),
        border=None,
        border_width=0,
    ),
}

STYLE_ITEM_SELECTED: Final[dict[str, UIFlatButtonStyle]] = {
    "normal": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(50, 90, 160, 255),
        border=Color(100, 170, 255, 255),
        border_width=1,
    ),
    "hover": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(60, 110, 190, 255),
        border=Color(140, 200, 255, 255),
        border_width=1,
    ),
    "press": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(40, 75, 140, 255),
        border=Color(100, 170, 255, 255),
        border_width=1,
    ),
    "disabled": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(100, 110, 120, 255),
        bg=Color(20, 24, 32, 255),
        border=None,
        border_width=0,
    ),
}

STYLE_ACTION_BUTTON: Final[dict[str, UIFlatButtonStyle]] = {
    "normal": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(240, 245, 255, 255),
        bg=Color(40, 50, 68, 255),
        border=Color(70, 100, 140, 255),
        border_width=1,
    ),
    "hover": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(55, 75, 110, 255),
        border=Color(100, 150, 220, 255),
        border_width=1,
    ),
    "press": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(255, 255, 255, 255),
        bg=Color(30, 40, 55, 255),
        border=Color(50, 80, 120, 255),
        border_width=1,
    ),
    "disabled": UIFlatButtonStyle(
        font_size=11,
        font_name=("calibri", "arial"),
        font_color=Color(100, 110, 120, 255),
        bg=Color(25, 30, 40, 255),
        border=None,
        border_width=0,
    ),
}

STYLE_SEARCH_INPUT: Final[dict[str, UIInputTextStyle]] = {
    "normal": UIInputTextStyle(
        bg=Color(15, 18, 24, 255),
        border=Color(90, 100, 120, 255),
        border_width=1,
    ),
    "hover": UIInputTextStyle(
        bg=Color(20, 25, 35, 255),
        border=Color(120, 150, 200, 255),
        border_width=1,
    ),
    "press": UIInputTextStyle(
        bg=Color(25, 30, 42, 255),
        border=Color(150, 180, 240, 255),
        border_width=1,
    ),
    "disabled": UIInputTextStyle(
        bg=Color(10, 12, 16, 255),
        border=None,
        border_width=0,
    ),
}
