"""Command dispatcher for presentation game commands."""

from __future__ import annotations

import logging

from pacframework.presentation.commands.base import CommandContext, GameCommand

logger = logging.getLogger(__name__)


class CommandDispatcher:
    """Dispatches presentation game commands to their appropriate execution context."""

    def __init__(self, *, context: CommandContext) -> None:
        """Initialize CommandDispatcher with a execution context.

        Args:
            context: Context containing references to the view and coordinators.
        """
        self.context = context

    def dispatch(self, *, command: GameCommand) -> None:
        """Execute a game command immediately.

        Args:
            command: The command to execute.
        """
        logger.debug("Dispatching command: %s", command.__class__.__name__)
        command.execute(context=self.context)
