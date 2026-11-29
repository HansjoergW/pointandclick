from unittest.mock import patch

import pytest

from pacframework.presentation.ui.menu_ui import DefaultMenuUI


class TestMenuUI:
    """Tests for top DefaultMenuUI hover bar."""

    def test_menu_ui_buttons(self):
        menu = DefaultMenuUI()
        assert menu.enabled is False
        menu.enabled = True
        menu.draw(screen_width=640, screen_height=360)
        assert len(menu.actions) == 5

    def test_menu_ui_draw_disabled(self):
        menu = DefaultMenuUI()
        menu.enabled = False
        # Calling draw when disabled should return early
        menu.draw(screen_width=640, screen_height=360)

    def test_menu_ui_on_draw(self):
        menu = DefaultMenuUI()
        menu.enabled = True
        # on_draw invokes draw(width, bottom + height)
        menu.on_draw()

    def test_menu_ui_mouse_press_disabled(self):
        menu = DefaultMenuUI(screen_width=640, screen_height=360)
        menu.enabled = False
        # Clicking while disabled does nothing
        res = menu.on_mouse_press(x=25.0, y=340.0, button=1, modifiers=0)
        assert res is False

    @pytest.mark.constraint("F-FW-UI-HUD-004-C-002", hash="1fb97")
    def test_menu_ui_mouse_press_hit_buttons(self):
        menu = DefaultMenuUI(screen_width=640, screen_height=360)
        menu.enabled = True

        # Button 0: Load (x=20 to 100, y=330 to 355)
        menu.on_mouse_press(x=30.0, y=340.0, button=1, modifiers=0)

        # Button 3: Pause (idx=3 -> btn_x = 20 + 3 * 95 = 305)
        pause_called = False

        def _on_pause():
            nonlocal pause_called
            pause_called = True

        menu.on_pause = _on_pause
        # Re-initialize actions to bind updated on_pause callback
        menu.actions = menu._default_actions()
        menu.on_mouse_press(x=310.0, y=340.0, button=1, modifiers=0)
        assert pause_called is True

        # Button 4: Quit (idx=4 -> btn_x = 20 + 4 * 95 = 400)
        with patch("arcade.exit") as mock_exit:
            menu.on_mouse_press(x=410.0, y=340.0, button=1, modifiers=0)
            mock_exit.assert_called_once()

    def test_menu_ui_mouse_press_miss(self):
        menu = DefaultMenuUI(screen_width=640, screen_height=360)
        menu.enabled = True
        # Miss coordinates
        res = menu.on_mouse_press(x=500.0, y=100.0, button=1, modifiers=0)
        assert res is False
        menu.on_mouse_motion(x=100.0, y=100.0, dx=0.0, dy=0.0)

    def test_menu_ui_language_toggle_with_loc(self, tmp_path):
        from pacframework.core.i18n.localization_manager import LocalizationManager

        i18n_dir = tmp_path / "i18n"
        i18n_dir.mkdir()
        manifest_data = (
            '{"default_language": "en", "languages": ['
            '{"code": "en", "name": "English", "english_name": "English"}, '
            '{"code": "de", "name": "Deutsch", "english_name": "German"}'
            "]}"
        )
        (i18n_dir / "i18n_manifest.json").write_text(manifest_data, encoding="utf-8")
        en_dir = i18n_dir / "en"
        en_dir.mkdir()
        (en_dir / "ui.json").write_text('{"ui.menu.load": "Load"}', encoding="utf-8")
        de_dir = i18n_dir / "de"
        de_dir.mkdir()
        (de_dir / "ui.json").write_text('{"ui.menu.load": "Laden"}', encoding="utf-8")

        loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en")
        menu = DefaultMenuUI(loc=loc, screen_width=640, screen_height=360)
        menu.enabled = True

        assert menu.actions[2].id == "language"
        assert "EN" in menu.actions[2].label

        # Click language toggle button (idx=2 -> btn_x = 20 + 2 * 95 = 210)
        menu.on_mouse_press(x=220.0, y=340.0, button=1, modifiers=0)

        assert loc.current_language == "de"
        assert "DE" in menu.actions[2].label
        assert menu.actions[0].label == "Laden"

        # Toggle without loc
        empty_menu = DefaultMenuUI(loc=None)
        empty_menu._toggle_language()
