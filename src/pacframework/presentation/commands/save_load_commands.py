"""Save and load commands for presentation persistence."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.presentation.commands.base import CommandContext


class SaveGameCommand:
    """Command to persist current gameplay state to a specified slot."""

    def __init__(self, *, slot_id: str = "quicksave") -> None:
        """Initialize SaveGameCommand.

        Args:
            slot_id: Identifier of the target save slot.
        """
        self.slot_id = slot_id

    def execute(self, *, context: CommandContext) -> None:
        """Execute save game via event bus.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import SaveGameRequestedEvent

        context.event_bus.publish(event=SaveGameRequestedEvent(slot_id=self.slot_id))


class LoadGameCommand:
    """Command to load and restore gameplay state from a specified slot."""

    def __init__(self, *, slot_id: str = "quicksave") -> None:
        """Initialize LoadGameCommand.

        Args:
            slot_id: Identifier of the target save slot.
        """
        self.slot_id = slot_id

    def execute(self, *, context: CommandContext) -> None:
        """Execute load game via event bus.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import LoadGameRequestedEvent

        context.event_bus.publish(event=LoadGameRequestedEvent(slot_id=self.slot_id))


class OpenSaveDialogCommand:
    """Command to display the modal save game dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Open the save game dialog via event bus.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import DialogType, OpenDialogRequestedEvent

        context.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.SAVE))


class OpenLoadDialogCommand:
    """Command to display the modal load game dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Open the load game dialog via event bus.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import DialogType, OpenDialogRequestedEvent

        context.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.LOAD))


class CloseModalDialogCommand:
    """Command to close the currently active modal dialog overlay."""

    def execute(self, *, context: CommandContext) -> None:
        """Close active modal dialog if any.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import CloseDialogRequestedEvent

        context.event_bus.publish(event=CloseDialogRequestedEvent())
