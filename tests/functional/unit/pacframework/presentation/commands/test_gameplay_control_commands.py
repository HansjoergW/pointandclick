"""Unit tests for presentation gameplay control commands."""

from unittest.mock import MagicMock

from pacframework.core.events import (
    QuitGameRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.gameplay_control_commands import (
    QuitGameCommand,
    ToggleFullscreenCommand,
    TogglePauseCommand,
)


def test_gameplay_control_commands_with_event_bus() -> None:
    """Test gameplay control commands dispatching via EventBus."""
    mock_bus = MagicMock()
    ctx = CommandContext(event_bus=mock_bus)

    TogglePauseCommand().execute(context=ctx)
    assert any(
        isinstance(call.kwargs.get("event"), TogglePauseRequestedEvent) for call in mock_bus.publish.call_args_list
    )

    mock_bus.reset_mock()
    ToggleFullscreenCommand().execute(context=ctx)
    assert any(
        isinstance(call.kwargs.get("event"), ToggleFullscreenRequestedEvent) for call in mock_bus.publish.call_args_list
    )

    mock_bus.reset_mock()
    QuitGameCommand(confirm=False).execute(context=ctx)
    assert any(isinstance(call.kwargs.get("event"), QuitGameRequestedEvent) for call in mock_bus.publish.call_args_list)
