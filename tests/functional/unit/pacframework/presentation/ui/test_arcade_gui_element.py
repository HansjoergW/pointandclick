"""Unit tests for ArcadeGUIElement in pacframework.presentation.ui."""

import arcade
import arcade.gui
import pytest

from pacframework.presentation.ui.arcade_gui_element import ArcadeGUIElement


class TestArcadeGUIElement:
    """Unit tests for ArcadeGUIElement adapter wrapping arcade.gui.UIManager."""

    @pytest.fixture(autouse=True)
    def setup_window(self):
        """Ensure a headless arcade window is available for Arcade GUI."""
        win = arcade.Window(width=640, height=360, visible=False)
        yield win
        win.close()

    def test_init_and_properties(self) -> None:
        """Verify priority, visibility, modal, and pauses_gameplay properties."""
        adapter = ArcadeGUIElement(priority=750, is_modal=True, is_visible=True, pauses_gameplay=True)
        assert adapter.priority == 750
        assert adapter.is_modal is True
        assert adapter.is_visible is True
        assert adapter.pauses_gameplay is True

        adapter.priority = 800
        adapter.is_modal = False
        adapter.is_visible = False
        adapter.pauses_gameplay = False

        assert adapter.priority == 800
        assert adapter.is_modal is False
        assert adapter.is_visible is False
        assert adapter.pauses_gameplay is False

    def test_widget_addition_and_clear(self) -> None:
        """Verify adding and clearing widgets."""
        adapter = ArcadeGUIElement(priority=100)
        btn = arcade.gui.UIFlatButton(text="Click Me", width=100, height=30)
        adapter.add_widget(widget=btn)

        assert any(len(widgets) > 0 for widgets in adapter.ui_manager.children.values())

        adapter.clear()
        assert all(len(widgets) == 0 for widgets in adapter.ui_manager.children.values())

    def test_draw_when_visible_and_hidden(self) -> None:
        """Verify draw behavior based on is_visible."""
        adapter = ArcadeGUIElement(priority=100, is_visible=False)
        adapter.on_draw()

        adapter.is_visible = True
        adapter.on_draw()

    def test_update_and_custom_ui_manager(self) -> None:
        """Verify update method and custom UIManager injection."""
        custom_mgr = arcade.gui.UIManager()
        adapter = ArcadeGUIElement(ui_manager=custom_mgr, priority=200, is_visible=True)
        assert adapter.ui_manager is custom_mgr
        # update should execute safely
        adapter.update(delta_time=0.016)

    def test_event_dispatch_when_hidden(self) -> None:
        """Verify hidden element returns False without dispatching."""
        adapter = ArcadeGUIElement(priority=100, is_visible=False)
        assert adapter.on_mouse_press(x=10.0, y=10.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0) is False
        assert adapter.on_mouse_release(x=10.0, y=10.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0) is False
        assert adapter.on_mouse_motion(x=10.0, y=10.0, dx=1.0, dy=1.0) is False
        assert adapter.on_key_press(symbol=arcade.key.ENTER, modifiers=0) is False

    @pytest.mark.feature("F-FW-UI-HUD-005", hash="1d369")
    @pytest.mark.constraint("F-FW-UI-HUD-005-C-001", hash="bc1b3")
    def test_event_dispatch_when_visible(self) -> None:
        """Verify event dispatch forwarding when visible."""
        adapter = ArcadeGUIElement(priority=100, is_visible=True)
        # Without registered event handlers or clickable areas, returns False / unhandled
        res_press = adapter.on_mouse_press(x=50.0, y=50.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert res_press is False

        res_release = adapter.on_mouse_release(x=50.0, y=50.0, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)
        assert res_release is False

        res_motion = adapter.on_mouse_motion(x=50.0, y=50.0, dx=2.0, dy=2.0)
        assert res_motion is False

        res_key = adapter.on_key_press(symbol=arcade.key.SPACE, modifiers=0)
        assert res_key is False
