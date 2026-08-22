from pacframework.presentation.ui.menu_ui import MenuUI


class TestMenuUI:
    """Tests for top MenuUI hover bar."""

    def test_menu_ui_buttons(self):
        menu = MenuUI()
        assert menu.enabled is False
        menu.enabled = True
        menu.draw(640, 360)
        assert len(menu.buttons) == 4
