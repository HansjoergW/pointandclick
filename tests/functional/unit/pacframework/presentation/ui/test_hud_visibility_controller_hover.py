"""Unit tests for HUDVisibilityController."""

from unittest.mock import MagicMock

import pytest

from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController


class TestHUDVisibilityController:
    """Verify pointer edge-hover calculations, bar toggles, hysteresis, and dialogue suppression."""

    @pytest.mark.feature("F-FW-UI-HUD-003", hash="55752")
    @pytest.mark.constraint("F-FW-UI-HUD-003-C-001", hash="3411a")
    def test_top_menu_bar_shows_when_pointer_at_top_edge(self) -> None:
        """Menu bar enables when pointer reaches top trigger boundary."""
        menu_ui = MagicMock()
        menu_ui.bar_height = 40
        menu_ui.enabled = False

        controller = HUDVisibilityController(
            menu_ui=menu_ui,
            inventory_ui=None,
            is_dialog_active_fn=lambda: False,
            virtual_height=600,
        )

        # top_trigger_y = 600 - (40 // 2) = 580
        controller.on_mouse_motion(virt_x=100.0, virt_y=585.0, dx=0.0, dy=5.0)
        assert menu_ui.enabled is True

    def test_top_menu_bar_hides_when_pointer_leaves_hysteresis_zone(self) -> None:
        """Menu bar disables when pointer drops below top hide threshold."""
        menu_ui = MagicMock()
        menu_ui.bar_height = 40
        menu_ui.enabled = True

        controller = HUDVisibilityController(
            menu_ui=menu_ui,
            inventory_ui=None,
            is_dialog_active_fn=lambda: False,
            virtual_height=600,
        )

        # top_hide_y = 600 - 40 - 5 = 555
        controller.on_mouse_motion(virt_x=100.0, virt_y=550.0, dx=0.0, dy=-10.0)
        assert menu_ui.enabled is False

    def test_bottom_inventory_bar_shows_when_pointer_at_bottom_edge(self) -> None:
        """Inventory bar enables when pointer reaches bottom trigger zone without active dialogue."""
        inv_ui = MagicMock()
        inv_ui.bar_height = 60
        inv_ui.enabled = False

        controller = HUDVisibilityController(
            menu_ui=None,
            inventory_ui=inv_ui,
            is_dialog_active_fn=lambda: False,
            virtual_height=600,
        )

        # bot_trigger_y = 60 // 3 = 20
        controller.on_mouse_motion(virt_x=100.0, virt_y=15.0, dx=0.0, dy=-5.0)
        assert inv_ui.enabled is True
        inv_ui.on_mouse_motion.assert_called_once_with(x=100.0, y=15.0, dx=0.0, dy=-5.0)

    def test_bottom_inventory_bar_hides_when_pointer_moves_up(self) -> None:
        """Inventory bar disables when pointer moves above bot_hide_y threshold."""
        inv_ui = MagicMock()
        inv_ui.bar_height = 60
        inv_ui.enabled = True

        controller = HUDVisibilityController(
            menu_ui=None,
            inventory_ui=inv_ui,
            is_dialog_active_fn=lambda: False,
            virtual_height=600,
        )

        # bot_hide_y = 60
        controller.on_mouse_motion(virt_x=100.0, virt_y=70.0, dx=0.0, dy=20.0)
        assert inv_ui.enabled is False

    @pytest.mark.constraint("F-FW-UI-HUD-003-C-002", hash="58eac")
    def test_inventory_bar_suppressed_when_dialog_is_active(self) -> None:
        """Inventory bar remains disabled when dialogue is active, even if pointer is at bottom edge."""
        inv_ui = MagicMock()
        inv_ui.bar_height = 60
        inv_ui.enabled = True

        controller = HUDVisibilityController(
            menu_ui=None,
            inventory_ui=inv_ui,
            is_dialog_active_fn=lambda: True,
            virtual_height=600,
        )

        controller.on_mouse_motion(virt_x=100.0, virt_y=10.0, dx=0.0, dy=-5.0)
        assert inv_ui.enabled is False
