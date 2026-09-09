"""Unit tests for presentation CommandDispatcher."""

from unittest.mock import MagicMock

from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher


def test_command_dispatcher_execution() -> None:
    mock_ctx = MagicMock(spec=CommandContext)
    dispatcher = CommandDispatcher(context=mock_ctx)
    mock_cmd = MagicMock()
    mock_cmd.execute.return_value = "executed_result"

    result = dispatcher.dispatch(command=mock_cmd)

    assert result == "executed_result"
    mock_cmd.execute.assert_called_once_with(context=mock_ctx)
