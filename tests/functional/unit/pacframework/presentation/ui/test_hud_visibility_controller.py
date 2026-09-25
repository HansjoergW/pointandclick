"""Unit tests for HUDVisibilityController edge-hover visibility and hysteresis logic."""

from unittest.mock import MagicMock

from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
from pacframework.presentation.ui.protocols import InventoryUIProtocol, MenuUIProtocol


def test_hud_visibility_top_menu_toggle() -> None:
    """Verifies top menu bar appearance when cursor approaches top screen edge."""
    menu = MagicMock(spec=MenuUIProtocol)
    menu.bar_height = 40
    menu.enabled = False

    controller = HUDVisibilityController(
        menu_ui=menu,
        inventory_ui=None,
        is_dialog_active_fn=lambda: False,
        virtual_height=720,
    )

    # Hover near top edge (720 - 10 = 710 >= 720 - 20) -> should enable
    controller.on_mouse_motion(virt_x=500.0, virt_y=710.0, dx=0.0, dy=0.0)
    assert menu.enabled is True

    # Move cursor down below hide threshold (< 720 - 40 - 5 = 675) -> should disable
    controller.on_mouse_motion(virt_x=500.0, virt_y=600.0, dx=0.0, dy=0.0)
    assert menu.enabled is False


def test_hud_visibility_bottom_inventory_toggle() -> None:
    """Verifies bottom inventory bar appearance and dialog suppression."""
    inv = MagicMock(spec=InventoryUIProtocol)
    inv.bar_height = 60
    inv.enabled = False

    is_dialog = False

    controller = HUDVisibilityController(
        menu_ui=None,
        inventory_ui=inv,
        is_dialog_active_fn=lambda: is_dialog,
        virtual_height=720,
    )

    # Hover near bottom edge (10 <= 60 // 3 = 20) -> should enable
    controller.on_mouse_motion(virt_x=500.0, virt_y=10.0, dx=0.0, dy=0.0)
    assert inv.enabled is True

    # If dialog is active, bottom bar must be suppressed
    is_dialog = True
    controller.on_mouse_motion(virt_x=500.0, virt_y=10.0, dx=0.0, dy=0.0)
    assert inv.enabled is False
