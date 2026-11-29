"""Unit tests for presentation CommandDispatcher."""

from unittest.mock import MagicMock

import pytest

from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.dispatcher import CommandDispatcher


@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-006", hash="be9ac")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-006-C-001", hash="de400")
def test_command_dispatcher_execution() -> None:
    mock_ctx = MagicMock(spec=CommandContext)
    dispatcher = CommandDispatcher(context=mock_ctx)
    mock_cmd = MagicMock()

    result = dispatcher.dispatch(command=mock_cmd)

    assert result is None
    mock_cmd.execute.assert_called_once_with(context=mock_ctx)
