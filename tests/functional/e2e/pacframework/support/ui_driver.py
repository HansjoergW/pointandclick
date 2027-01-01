"""UI and Narrative sub-driver facade for pacframework E2E tests."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import arcade

from pacframework.core.events import TriggerDialogRequestedEvent
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
from pacframework.presentation.views.gameplay_view import PACGameplayView

_KEY_MAP: dict[str, int] = {
    "ESCAPE": arcade.key.ESCAPE,
    "SPACE": arcade.key.SPACE,
    "ENTER": arcade.key.ENTER,
    "RETURN": arcade.key.RETURN,
    "TAB": arcade.key.TAB,
    "P": arcade.key.P,
}


class UiAppDriver:
    """Composable UI, inventory, dialog, and command sub-driver for GameplayAppDriver."""

    def __init__(
        self,
        *,
        view: PACGameplayView,
        render_callback: Callable[[], None],
    ) -> None:
        """Initialize the UI sub-driver bound to an active PACGameplayView.

        Args:
            view: Active gameplay view instance.
            render_callback: Callback to refresh headed windows after UI actions.
        """
        self._view = view
        self._render_callback = render_callback

    def select_inventory_item(self, *, item_id: str) -> None:
        """Select an inventory item by clicking its slot in DefaultInventoryUI.

        Args:
            item_id: Canonical item ID to select.
        """
        inventory_ui = self._view.ui_manager.require_element_by_type(element_type=DefaultInventoryUI)
        items = list(inventory_ui.inventory.items)
        if item_id not in items:
            msg = f"Inventory item '{item_id}' not found in active inventory: {items}"
            raise ValueError(msg)
        if inventory_ui.selected_item_id != item_id:
            if not inventory_ui.enabled:
                inventory_ui.enabled = True
            slot_idx = items.index(item_id)
            rect = inventory_ui.layout.get_slot_rect(index=slot_idx)
            vp = self._view.viewport_coordinator
            vp_rect = vp.viewport_rect
            screen_x = vp_rect.x + (rect.center_x / vp.virtual_width) * vp_rect.width
            screen_y = vp_rect.y + (rect.center_y / vp.virtual_height) * vp_rect.height
            self._view.on_mouse_press(screen_x, screen_y, arcade.MOUSE_BUTTON_LEFT, 0)
            self._view.on_mouse_release(screen_x, screen_y, arcade.MOUSE_BUTTON_LEFT, 0)
        self._render_callback()

    def right_click_inventory_item(self, *, item_id: str) -> None:
        """Right-click an inventory item slot in DefaultInventoryUI (deselect or examine)."""
        inventory_ui = self._view.ui_manager.require_element_by_type(element_type=DefaultInventoryUI)
        items = list(inventory_ui.inventory.items)
        if item_id not in items:
            msg = f"Inventory item '{item_id}' not found in active inventory: {items}"
            raise ValueError(msg)
        if not inventory_ui.enabled:
            inventory_ui.enabled = True
        slot_idx = items.index(item_id)
        rect = inventory_ui.layout.get_slot_rect(index=slot_idx)
        vp = self._view.viewport_coordinator
        vp_rect = vp.viewport_rect
        screen_x = vp_rect.x + (rect.center_x / vp.virtual_width) * vp_rect.width
        screen_y = vp_rect.y + (rect.center_y / vp.virtual_height) * vp_rect.height
        self._view.on_mouse_press(screen_x, screen_y, arcade.MOUSE_BUTTON_RIGHT, 0)
        self._view.on_mouse_release(screen_x, screen_y, arcade.MOUSE_BUTTON_RIGHT, 0)
        self._render_callback()

    @property
    def selected_inventory_item(self) -> str | None:
        """Return the currently selected inventory item ID, or None."""
        inventory_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI)
        if inventory_ui is None:
            return None
        return inventory_ui.selected_item_id

    def advance_dialog(self) -> None:
        """Advance the active modal dialogue by pressing SPACE."""
        self.press_key(key_name="SPACE")

    def dismiss_dialog(self) -> None:
        """Dismiss the active modal dialogue."""
        dialog_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
        if dialog_ui is not None and dialog_ui.active:
            self.press_key(key_name="SPACE")

    def trigger_ink_knot(self, *, knot_name: str, speaker: str | None = None) -> None:
        """Trigger an Ink knot through the EventBus TriggerDialogRequestedEvent pipeline.

        Args:
            knot_name: Target Ink knot name.
            speaker: Optional speaker label.
        """
        self._view.context.event_bus.publish(
            event=TriggerDialogRequestedEvent(
                dialog_payload=f"ink:{knot_name}",
                speaker_name=speaker,
            )
        )
        self._render_callback()

    @property
    def dialog_choices(self) -> list[str]:
        """Return the current Ink story choice texts, if any are pending."""
        story = self._view.ink_runner.story
        if story is None:
            return []
        return [str(choice) for choice in story.get_current_choices()]

    def choose_dialog_option(self, *, index: int) -> None:
        """Select a pending Ink choice through NarrativeCoordinator.

        Args:
            index: Zero-based choice index.

        Raises:
            IndexError: If ``index`` is outside the available choices.
        """
        self._view.narrative_coordinator.choose_dialog_choice(index=index)
        self._render_callback()

    @property
    def is_cutscene_active(self) -> bool:
        """Return True while CutsceneRunner is actively executing an ActionList."""
        return bool(self._view.cutscene_runner.is_active())

    def press_key(self, *, key_name: str, modifiers: int = 0) -> None:
        """Simulate a key press and release through PACGameplayView.

        Args:
            key_name: Key name (e.g. ``"ESCAPE"``, ``"SPACE"``, ``"ENTER"``).
            modifiers: Optional Arcade modifier bitmask.
        """
        upper_name = key_name.upper()
        if upper_name not in _KEY_MAP:
            msg = f"Unsupported key_name '{key_name}' in UiAppDriver"
            raise ValueError(msg)
        symbol = _KEY_MAP[upper_name]
        self._view.on_key_press(symbol, modifiers)
        self._view.on_key_release(symbol, modifiers)
        self._render_callback()

    @property
    def is_menu_open(self) -> bool:
        """Return True when PauseModalUI or another modal overlay is visible."""
        pause_ui = self._view.ui_manager.get_element_by_type(element_type=PauseModalUI)
        return pause_ui is not None and bool(pause_ui.is_visible)

    @property
    def is_save_load_open(self) -> bool:
        """Return True when SaveLoadModalUI is currently visible."""
        save_load_ui = self._view.ui_manager.get_element_by_type(element_type=SaveLoadModalUI)
        return save_load_ui is not None and bool(save_load_ui.is_visible)

    def _click_virtual_point(self, *, vx: float, vy: float) -> None:
        """Click a virtual-canvas coordinate through PACGameplayView's screen-space input."""
        vp = self._view.viewport_coordinator
        vp_rect = vp.viewport_rect
        screen_x = vp_rect.x + (vx / vp.virtual_width) * vp_rect.width
        screen_y = vp_rect.y + (vy / vp.virtual_height) * vp_rect.height
        self._view.on_mouse_press(screen_x, screen_y, arcade.MOUSE_BUTTON_LEFT, 0)
        self._view.on_mouse_release(screen_x, screen_y, arcade.MOUSE_BUTTON_LEFT, 0)
        self._render_callback()

    def click_dialog(self) -> None:
        """Click inside the active DefaultDialogUI overlay to advance dialogue."""
        vp = self._view.viewport_coordinator
        self._click_virtual_point(vx=vp.virtual_width * 0.5, vy=vp.virtual_height * 0.15)

    def click_pause_modal(self) -> None:
        """Click inside PauseModalUI to resume gameplay."""
        vp = self._view.viewport_coordinator
        self._click_virtual_point(vx=vp.virtual_width * 0.5, vy=vp.virtual_height * 0.5)

    def click_save_load_slot(self, *, slot_index: int) -> None:
        """Click a specific slot tile (0..9) on the visible SaveLoadModalUI grid.

        Args:
            slot_index: Zero-based slot index (0..9).
        """
        save_load_ui = self._view.ui_manager.require_element_by_type(element_type=SaveLoadModalUI)
        rect = save_load_ui.card_renderer.get_tile_rect(index=slot_index)
        self._click_virtual_point(vx=rect.center_x, vy=rect.center_y)

    def dispatch_command(self, *, command: Any) -> None:
        """Dispatch a GameCommand through PACGameplayView's CommandDispatcher.

        Args:
            command: Command instance conforming to GameCommand.
        """
        self._view.command_dispatcher.dispatch(command=command)
        self._render_callback()
