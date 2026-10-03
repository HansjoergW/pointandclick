"""UI layout and widget construction helper for ScenePickerDialog."""

from collections.abc import Callable
from pathlib import Path

import arcade.gui
from arcade.types.color import Color

from pacframework.editor.ui.dialogs.scene_picker_dialog_styles import (
    STYLE_ACTION_BUTTON,
    STYLE_ITEM_DEFAULT,
    STYLE_ITEM_SELECTED,
    STYLE_SEARCH_INPUT,
)


def _create_dialog_layout(
    *,
    dialog_width: int,
    on_search_changed: Callable[[arcade.gui.UIOnChangeEvent], None],
    on_confirm: Callable[[], None],
    on_cancel: Callable[[], None],
) -> tuple[
    arcade.gui.UIAnchorLayout,
    arcade.gui.UIBoxLayout,
    arcade.gui.UIInputText,
    arcade.gui.UIBoxLayout,
    arcade.gui.UIBoxLayout,
]:
    """Construct and configure the UI widget tree for ScenePickerDialog."""
    root_layout = arcade.gui.UIAnchorLayout(size_hint=(1, 1))
    dialog_box = (
        arcade.gui.UIBoxLayout(vertical=True, space_between=8, width=dialog_width)
        .with_background(color=Color(24, 28, 36, 245))
        .with_border(width=2, color=Color(70, 130, 220, 255))
        .with_padding(all=16)
    )
    root_layout.add(child=dialog_box, anchor_x="center_x", anchor_y="center_y")

    title_label = arcade.gui.UILabel(
        text="Select Scene (Type to filter, Up/Down to navigate, Enter to load, Esc to cancel)",
        font_size=11,
        bold=True,
        text_color=Color(220, 225, 235, 255),
        width=dialog_width - 32,
    )
    dialog_box.add(title_label)

    search_input = arcade.gui.UIInputText(
        text="",
        width=dialog_width - 32,
        height=28,
        font_size=11,
        text_color=Color(100, 200, 255, 255),
        style=STYLE_SEARCH_INPUT,
    )
    search_input.set_handler("on_change", on_search_changed)
    dialog_box.add(search_input)

    items_box = arcade.gui.UIBoxLayout(vertical=True, space_between=4, width=dialog_width - 32)
    dialog_box.add(items_box)

    footer_layout = arcade.gui.UIBoxLayout(vertical=False, space_between=12)
    open_button = arcade.gui.UIFlatButton(
        text="Open",
        width=100,
        height=28,
        style=STYLE_ACTION_BUTTON,
    )
    open_button.set_handler("on_click", lambda _event: on_confirm())
    cancel_button = arcade.gui.UIFlatButton(
        text="Cancel",
        width=100,
        height=28,
        style=STYLE_ACTION_BUTTON,
    )
    cancel_button.set_handler("on_click", lambda _event: on_cancel())
    footer_layout.add(open_button)
    footer_layout.add(cancel_button)
    dialog_box.add(footer_layout)

    return root_layout, dialog_box, search_input, items_box, footer_layout


def _populate_scene_items(
    *,
    items_box: arcade.gui.UIBoxLayout,
    filtered_scenes: list[tuple[str, Path]],
    selected_index: int,
    dialog_width: int,
    item_height: float,
    on_select_item: Callable[..., None],
    on_confirm_item: Callable[..., None],
) -> None:
    """Populate items_box with visible scene option buttons."""
    items_box.clear()
    if not filtered_scenes:
        items_box.add(
            arcade.gui.UILabel(
                text="No matching scenes found.",
                font_size=11,
                italic=True,
                text_color=Color(150, 160, 175, 255),
                width=dialog_width - 48,
            )
        )
        return

    max_visible_items = 8
    start_idx = 0
    if selected_index >= max_visible_items:
        start_idx = selected_index - max_visible_items + 1

    for i in range(min(max_visible_items, len(filtered_scenes) - start_idx)):
        curr_idx = start_idx + i
        sid, path = filtered_scenes[curr_idx]
        is_selected = curr_idx == selected_index
        prefix = "▶ " if is_selected else "   "
        btn_text = f"{prefix}{sid:<32} {path.name}"

        style = STYLE_ITEM_SELECTED if is_selected else STYLE_ITEM_DEFAULT
        btn = arcade.gui.UIFlatButton(
            text=btn_text,
            width=dialog_width - 40,
            height=item_height,
            style=style,
        )

        def make_handler(idx: int) -> Callable[[arcade.gui.UIOnClickEvent], None]:  # ruff: ignore[too-many-positional-arguments]
            def on_item_click(_ev: arcade.gui.UIOnClickEvent) -> None:
                if selected_index == idx:
                    on_confirm_item(idx=idx)
                else:
                    on_select_item(idx=idx)

            return on_item_click

        btn.set_handler("on_click", make_handler(idx=curr_idx))
        items_box.add(btn)


def _find_clicked_item_index(
    *,
    x: float,
    y: float,
    center_x: float,
    center_y: float,
    half_w: float,
    half_h: float,
    filtered_count: int,
    selected_index: int,
    item_height: float,
) -> int | None:
    """Find index of scene item under screen coordinates (x, y) if any."""
    if filtered_count <= 0:
        return None
    if not ((center_x - half_w + 16.0) <= x <= (center_x + half_w - 16.0)):
        return None

    max_visible_items = 8
    start_idx = 0
    if selected_index >= max_visible_items:
        start_idx = selected_index - max_visible_items + 1

    num_displayed = min(max_visible_items, filtered_count - start_idx)
    list_top_y = center_y + half_h - 110.0

    for i in range(num_displayed):
        curr_idx = start_idx + i
        item_y = list_top_y - (i * (item_height + 4.0))
        item_bottom = item_y - item_height / 2.0
        item_top = item_y + item_height / 2.0
        if item_bottom <= y <= item_top:
            return curr_idx
    return None
