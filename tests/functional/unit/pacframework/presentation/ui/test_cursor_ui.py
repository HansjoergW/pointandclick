"""Unit tests for DefaultCursorUI hover cursor and tooltip rendering."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from pacframework.core.engine.cursor_config import CursorAssetConfig, CursorConfig
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.ui.cursor_ui import DefaultCursorUI
from pacframework.presentation.ui.protocols import CursorUIProtocol, HoverContext


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-002", hash="8104c")
def test_default_cursor_ui_protocol_and_non_blocking_input() -> None:
    """Verify DefaultCursorUI conforms to CursorUIProtocol, has top priority, and never consumes input."""
    ui = DefaultCursorUI(screen_size=(640, 360))
    assert isinstance(ui, CursorUIProtocol)
    assert ui.priority == 1000
    assert ui.is_modal is False
    assert ui.pauses_gameplay is False
    assert ui.is_visible is False  # Pointer not yet in window

    ui.set_pointer_in_window(in_window=True)
    assert ui.is_visible is True
    assert ui.is_pointer_in_window is True

    assert ui.on_mouse_press(x=10.0, y=20.0, button=1, modifiers=0) is False
    assert ui.on_mouse_release(x=10.0, y=20.0, button=1, modifiers=0) is False
    assert ui.on_mouse_motion(x=50.0, y=60.0, dx=1.0, dy=2.0) is False
    assert ui.on_key_press(symbol=32, modifiers=0) is False
    assert ui.pointer_x == 50.0
    assert ui.pointer_y == 60.0
    ui.update(delta_time=0.016)

    disabled_ui = DefaultCursorUI(config=CursorConfig(enabled=False))
    disabled_ui.set_pointer_in_window(in_window=True)
    assert disabled_ui.is_visible is False


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-003", hash="cb8bd")
def test_default_cursor_ui_tooltip_formatting_and_viewport_clamping() -> None:
    """Verify tooltip lines for normal hover, verb hints, item use, and viewport edge clamping."""
    ui = DefaultCursorUI(
        config=CursorConfig(show_hover_tooltip=True, show_verb_hints=True),
        interaction_mode="two_button",
    )

    hover = HoverContext(hotspot_name="Tavern Door", primary_verb="use", has_look=True)
    lines = ui.format_tooltip_lines(hover=hover)
    assert lines == ["Tavern Door", "LMB: Use  |  RMB: Look"]

    # Item selected overrides label format and hides verb hints
    item_hover = HoverContext(
        hotspot_name="Tavern Door",
        selected_item_name="Rusty Key",
        selected_item_icon="items/key.png",
    )
    assert ui.format_tooltip_lines(hover=item_hover) == ["Use Rusty Key on Tavern Door"]

    # Single-click mode hides LMB/RMB hints
    single_ui = DefaultCursorUI(
        config=CursorConfig(show_hover_tooltip=True, show_verb_hints=True),
        interaction_mode="single_click",
    )
    assert single_ui.format_tooltip_lines(hover=hover) == ["Tavern Door"]

    # Verb hints disabled
    no_hints_ui = DefaultCursorUI(
        config=CursorConfig(show_hover_tooltip=True, show_verb_hints=False),
        interaction_mode="two_button",
    )
    assert no_hints_ui.format_tooltip_lines(hover=hover) == ["Tavern Door"]

    # Clamp near top-right viewport corner
    clamped = DefaultCursorUI.clamp_tooltip_rect(
        pointer=Point(x=635.0, y=355.0),
        size=Dimension(width=160.0, height=40.0),
        viewport=Dimension(width=640.0, height=360.0),
    )
    assert clamped.right <= 640.0
    assert clamped.top <= 360.0
    assert clamped.left >= 0.0
    assert clamped.bottom >= 0.0


@pytest.mark.feature("F-FW-UI-HUD-008", hash="bb29e")
@pytest.mark.constraint("F-FW-UI-HUD-008-C-002", hash="8104c")
def test_default_cursor_ui_draws_custom_texture_with_pivot_and_vector_fallbacks(tmp_path: Path) -> None:
    """Verify custom cursor textures apply pivot_offset and missing assets fall back to vector icons."""
    cursor_img = tmp_path / "cursor_look.png"
    cursor_img.write_bytes(b"fake")
    item_img = tmp_path / "key.png"
    item_img.write_bytes(b"fake")

    cfg = CursorConfig(
        enabled=True,
        show_hover_tooltip=True,
        show_verb_hints=True,
        assets={"look": CursorAssetConfig(image="cursor_look.png", pivot_offset=(6, 8))},
    )
    ui = DefaultCursorUI(config=cfg, assets_dir=tmp_path, screen_size=(640, 360))
    ui.set_pointer_position(position=Point(x=200.0, y=150.0))
    ui.set_pointer_in_window(in_window=True)

    fake_tex = MagicMock(width=32, height=32)

    with (
        patch("arcade.load_texture", return_value=fake_tex),
        patch("arcade.draw_texture_rect") as mock_tex_draw,
        patch("arcade.draw_rect_filled"),
        patch("arcade.draw_rect_outline"),
        patch("arcade.draw_circle_outline"),
        patch("arcade.draw_circle_filled"),
        patch("arcade.draw_polygon_filled"),
        patch("arcade.draw_polygon_outline"),
        patch("arcade.draw_line"),
        patch("arcade.draw_text"),
    ):
        # Custom texture with pivot_offset=(6, 8)
        ui.set_cursor_state(
            state="look",
            hover=HoverContext(hotspot_name="Sign", primary_verb="look", has_look=True),
        )
        ui.on_draw()
        mock_tex_draw.assert_called_once()
        drawn_rect = mock_tex_draw.call_args.kwargs["rect"]
        assert drawn_rect.left == pytest.approx(194.0)
        assert drawn_rect.top == pytest.approx(158.0)

        # Vector fallbacks for all other states + held item icon
        for state in ("default", "walk", "use", "talk", "exit"):
            ui.set_cursor_state(state=state, hover=None)  # type: ignore[arg-type]
            ui.on_draw()

        ui.set_cursor_state(
            state="item",
            hover=HoverContext(
                hotspot_name="Door",
                selected_item_name="Key",
                selected_item_icon="key.png",
            ),
        )
        ui.on_draw()
        assert mock_tex_draw.call_count == 2
