"""Save and load commands for presentation persistence."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from pacframework.presentation.commands.base import CommandContext


class SaveGameCommand:
    """Command to persist current gameplay state to a specified slot."""

    def __init__(self, *, slot_id: str = "quicksave") -> None:
        """Initialize SaveGameCommand.

        Args:
            slot_id: Identifier of the target save slot.
        """
        self.slot_id = slot_id

    def execute(self, *, context: CommandContext) -> Path:
        """Execute save game via save/load coordinator or view fallback.

        Args:
            context: Command execution context.

        Returns:
            Path to the saved game file.
        """
        if context.save_load_coordinator is not None:
            return context.save_load_coordinator.save_game(slot_id=self.slot_id)
        return context.view.save_game(slot_id=self.slot_id)


class LoadGameCommand:
    """Command to load and restore gameplay state from a specified slot."""

    def __init__(self, *, slot_id: str = "quicksave") -> None:
        """Initialize LoadGameCommand.

        Args:
            slot_id: Identifier of the target save slot.
        """
        self.slot_id = slot_id

    def execute(self, *, context: CommandContext) -> None:
        """Execute load game via save/load coordinator or view fallback.

        Args:
            context: Command execution context.
        """
        if context.save_load_coordinator is not None:
            context.save_load_coordinator.load_game(slot_id=self.slot_id)
        else:
            context.view.load_game(slot_id=self.slot_id)


class OpenSaveDialogCommand:
    """Command to display the modal save game dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Open the save game dialog.

        Args:
            context: Command execution context.
        """
        if context.save_load_coordinator is not None:
            context.save_load_coordinator.open_save_dialog()
        else:
            context.view.open_save_dialog()


class OpenLoadDialogCommand:
    """Command to display the modal load game dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Open the load game dialog.

        Args:
            context: Command execution context.
        """
        if context.save_load_coordinator is not None:
            context.save_load_coordinator.open_load_dialog()
        else:
            context.view.open_load_dialog()


class CloseModalDialogCommand:
    """Command to close the currently active modal dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Close active modal dialog if any.

        Args:
            context: Command execution context.
        """
        if context.view.ui_manager.has_active_modal():
            context.view.ui_manager.pop_modal()
