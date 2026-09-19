"""Unit tests for presentation gameplay control commands."""

from unittest.mock import MagicMock

from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.gameplay_control_commands import (
    QuitGameCommand,
    ToggleFullscreenCommand,
    TogglePauseCommand,
)


def test_gameplay_control_commands_with_event_bus() -> None:
    """Test gameplay control commands dispatching via EventBus."""
    mock_bus = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, event_bus=mock_bus)

    TogglePauseCommand().execute(context=ctx)
    mock_bus.publish.assert_called_once()

    mock_bus.reset_mock()
    ToggleFullscreenCommand().execute(context=ctx)
    mock_bus.publish.assert_called_once()

    QuitGameCommand(confirm=False).execute(context=ctx)
    mock_view.window.close.assert_called_once()
