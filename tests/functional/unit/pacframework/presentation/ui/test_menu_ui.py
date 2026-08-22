from unittest.mock import patch

from pacframework.presentation.ui.menu_ui import MenuUI


class TestMenuUI:
    """Tests for top MenuUI hover bar."""

    def test_menu_ui_buttons(self):
        menu = MenuUI()
        assert menu.enabled is False
        menu.enabled = True
        menu.draw(640, 360)
        assert len(menu.buttons) == 4

    def test_menu_ui_draw_disabled(self):
        menu = MenuUI()
        menu.enabled = False
        # Calling draw when disabled should return early
        menu.draw(640, 360)

    def test_menu_ui_on_draw(self):
        menu = MenuUI()
        menu.enabled = True
        # on_draw invokes draw(width, bottom + height)
        menu.on_draw()

    def test_menu_ui_mouse_press_disabled(self):
        menu = MenuUI(screen_width=640, screen_height=360)
        menu.enabled = False
        # Clicking while disabled does nothing
        menu.on_mouse_press(25, 340, 1, 0)

    def test_menu_ui_mouse_press_hit_buttons(self):
        menu = MenuUI(screen_width=640, screen_height=360)
        menu.enabled = True

        # Button 0: Load (x=20 to 100, y=330 to 355)
        menu.on_mouse_press(30, 340, 1, 0)

        # Button 2: Quit (idx=2 -> btn_x = 20 + 2 * 95 = 210)
        with patch("arcade.exit") as mock_exit:
            menu.on_mouse_press(220, 340, 1, 0)
            mock_exit.assert_called_once()

    def test_menu_ui_mouse_press_miss(self):
        menu = MenuUI(screen_width=640, screen_height=360)
        menu.enabled = True
        # Miss coordinates
        menu.on_mouse_press(500, 100, 1, 0)
