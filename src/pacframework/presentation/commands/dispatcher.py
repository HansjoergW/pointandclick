"""Command dispatcher for presentation game commands."""

from __future__ import annotations

import logging
from typing import Any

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

    def dispatch(self, *, command: GameCommand) -> Any:
        """Execute a game command immediately.

        Args:
            command: The command to execute.

        Returns:
            Result returned by the command execution.
        """
        logger.debug("Dispatching command: %s", command.__class__.__name__)
        return command.execute(context=self.context)
