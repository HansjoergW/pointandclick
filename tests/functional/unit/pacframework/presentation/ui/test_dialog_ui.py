import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI


class TestDialogUI:
    """Tests for the DialogUI overlay."""

    def test_show_and_hide_dialog(self):
        ui = DefaultDialogUI()
        assert ui.active is False
        assert ui.is_modal is True
        assert ui.pauses_gameplay is False
        ui.show_dialog(text="Hallo Welt!", speaker="Alter Mann")
        assert ui.active is True
        assert ui.text == "Hallo Welt!"
        assert ui.speaker == "Alter Mann"
        ui.hide()
        assert ui.active is False

    @pytest.mark.constraint("F-FW-UI-HUD-004-C-003", hash="70245")
    def test_advance_callback(self):
        ui = DefaultDialogUI()
        called = False

        def on_advance():
            nonlocal called
            called = True

        ui.show_dialog(text="Text", on_advance=on_advance)
        assert ui.advance() is True
        assert called is True
        assert ui.active is False
        assert ui.advance() is False

    def test_handle_click(self):
        ui = DefaultDialogUI()
        ui.show_dialog(text="Text")
        assert ui.handle_click(position=Point(x=100, y=50), screen_width=640) is True
        assert ui.active is False

    def test_draw_headless(self):
        ui = DefaultDialogUI()
        ui.draw(screen_width=640, screen_height=360)
        ui.show_dialog(text="Text", speaker="Test")
        ui.draw(screen_width=640, screen_height=360)
