"""Gameplay control, pause and lifecycle commands."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.presentation.commands.base import CommandContext

logger = logging.getLogger(__name__)


class TogglePauseCommand:
    """Command to toggle the gameplay pause modal overlay on or off."""

    def execute(self, *, context: CommandContext) -> None:
        """Toggle pause state.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import TogglePauseRequestedEvent

        context.event_bus.publish(event=TogglePauseRequestedEvent())


class ToggleFullscreenCommand:
    """Command to toggle fullscreen mode on the active window."""

    def execute(self, *, context: CommandContext) -> None:
        """Toggle fullscreen mode.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import ToggleFullscreenRequestedEvent

        context.event_bus.publish(event=ToggleFullscreenRequestedEvent())


class QuitGameCommand:
    """Command to quit the game or exit to desktop/main menu."""

    def __init__(self, *, confirm: bool = False) -> None:
        """Initialize QuitGameCommand.

        Args:
            confirm: Whether to prompt for confirmation before quitting.
        """
        self.confirm = confirm

    def execute(self, *, context: CommandContext) -> None:
        """Execute game quit.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import QuitGameRequestedEvent

        logger.info("QuitGameCommand executed, publishing QuitGameRequestedEvent.")
        context.event_bus.publish(event=QuitGameRequestedEvent(is_confirmed=self.confirm))
