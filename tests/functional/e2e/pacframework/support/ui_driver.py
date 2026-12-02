"""UI and Narrative sub-driver facade for pacframework E2E tests."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import arcade

from pacframework.core.narrative.ink_runner import parse_ink_events
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.pause_dialog import PauseModalUI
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
        """Select an inventory item through DefaultInventoryUI.

        Args:
            item_id: Canonical item ID to select.
        """
        inventory_ui = self._view.ui_manager.require_element_by_type(element_type=DefaultInventoryUI)
        inventory_ui.select_item(item_id=item_id)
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
        """Trigger an Ink knot through NarrativeCoordinator.

        Args:
            knot_name: Target Ink knot name.
            speaker: Optional speaker label.
        """
        self._view.narrative_coordinator.trigger_dialog_or_knot(
            dialog_payload=f"ink:{knot_name}",
            speaker_name=speaker,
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
        """Select a pending Ink choice by index, drain branch text, and dispatch tag events.

        Args:
            index: Zero-based choice index.

        Raises:
            IndexError: If ``index`` is outside the available choices.
        """
        story = self._view.ink_runner.story
        assert story is not None, "No Ink story loaded"
        choices = story.get_current_choices()
        if index < 0 or index >= len(choices):
            msg = f"Invalid choice index {index}; available choices: {len(choices)}"
            raise IndexError(msg)

        story.choose_choice_index(index)
        output_lines: list[str] = []
        events: list[tuple[str, str]] = []
        while story.can_continue():
            output_lines.append(story.cont())
            tags = story.get_current_tags()
            if tags:
                for tag in tags:
                    events.extend(parse_ink_events(ink_output=tag))

        full_text = "".join(output_lines)
        events.extend(parse_ink_events(ink_output=full_text))

        for event_name, event_arg in events:
            self._view.ink_event_registry.dispatch(
                event_name=event_name,
                event_arg=event_arg,
                context=self._view.context,
            )

        dialog_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
        if dialog_ui is not None and full_text.strip():
            dialog_ui.show_dialog(text=full_text.strip())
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

    def dispatch_command(self, *, command: Any) -> None:
        """Dispatch a GameCommand through PACGameplayView's CommandDispatcher.

        Args:
            command: Command instance conforming to GameCommand.
        """
        self._view.command_dispatcher.dispatch(command=command)
        self._render_callback()
