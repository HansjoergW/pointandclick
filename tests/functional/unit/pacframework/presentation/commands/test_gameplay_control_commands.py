"""Unit tests for presentation gameplay control commands."""

from unittest.mock import MagicMock

from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.gameplay_control_commands import (
    QuitGameCommand,
    ToggleFullscreenCommand,
    TogglePauseCommand,
)


def test_gameplay_control_commands() -> None:
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view)

    TogglePauseCommand().execute(context=ctx)
    mock_view.toggle_pause.assert_called_once()

    ToggleFullscreenCommand().execute(context=ctx)
    mock_view.toggle_fullscreen.assert_called_once()

    mock_view.window = MagicMock()
    QuitGameCommand(confirm=False).execute(context=ctx)
    mock_view.window.close.assert_called_once()
