"""Controller for HUD bar edge-hover visibility and hysteresis logic."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.presentation.ui.protocols import InventoryUIProtocol, MenuUIProtocol

logger = logging.getLogger(__name__)


class HUDVisibilityController:
    """Manages pointer edge-hover trigger zones and toggles HUD bars accordingly."""

    def __init__(
        self,
        *,
        menu_ui: MenuUIProtocol | None,
        inventory_ui: InventoryUIProtocol | None,
        is_dialog_active_fn: Callable[[], bool],
        virtual_height: int,
    ) -> None:
        """Initialize HUDVisibilityController.

        Args:
            menu_ui: Optional top menu bar presentation overlay.
            inventory_ui: Optional bottom inventory bar presentation overlay.
            is_dialog_active_fn: Callable returning True if a blocking modal dialogue is active.
            virtual_height: Virtual screen height for calculating edge trigger zones.
        """
        self.menu_ui = menu_ui
        self.inventory_ui = inventory_ui
        self.is_dialog_active_fn = is_dialog_active_fn
        self.virtual_height = virtual_height

    def on_mouse_motion(
        self,
        *,
        virt_x: float,
        virt_y: float,
        dx: float,
        dy: float,
    ) -> None:
        """Evaluate pointer position against trigger boundaries and update HUD bar visibility.

        Args:
            virt_x: Pointer X in virtual GUI coordinates.
            virt_y: Pointer Y in virtual GUI coordinates.
            dx: Movement delta X.
            dy: Movement delta Y.
        """
        # 1. Top Menu Bar Visibility
        if self.menu_ui is not None:
            menu_height = getattr(self.menu_ui, "bar_height", 35)
            top_trigger_y = self.virtual_height - (menu_height // 2)
            top_hide_y = self.virtual_height - menu_height - 5

            if virt_y >= top_trigger_y:
                self.menu_ui.enabled = True
            elif virt_y < top_hide_y:
                self.menu_ui.enabled = False

        # 2. Bottom Inventory Bar Visibility
        if self.inventory_ui is not None:
            if not self.is_dialog_active_fn():
                inv_height = getattr(self.inventory_ui, "bar_height", 45)
                bot_trigger_y = inv_height // 3
                bot_hide_y = inv_height

                if virt_y <= bot_trigger_y:
                    self.inventory_ui.enabled = True
                elif virt_y > bot_hide_y:
                    self.inventory_ui.enabled = False
            else:
                self.inventory_ui.enabled = False

            if self.inventory_ui.enabled:
                self.inventory_ui.on_mouse_motion(x=virt_x, y=virt_y, dx=dx, dy=dy)
