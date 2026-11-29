"""Unit tests for presentation save and load commands."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import CloseDialogRequestedEvent
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.save_load_commands import (
    CloseModalDialogCommand,
    LoadGameCommand,
    OpenLoadDialogCommand,
    OpenSaveDialogCommand,
    SaveGameCommand,
)


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-006-C-002", hash="04539")
def test_save_game_command() -> None:
    mock_bus = MagicMock()
    ctx = CommandContext(event_bus=mock_bus)

    cmd = SaveGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_bus.publish.assert_called_once()


def test_load_game_command() -> None:
    mock_bus = MagicMock()
    ctx = CommandContext(event_bus=mock_bus)

    cmd = LoadGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_bus.publish.assert_called_once()


def test_dialog_commands() -> None:
    mock_bus = MagicMock()
    ctx = CommandContext(event_bus=mock_bus)

    OpenSaveDialogCommand().execute(context=ctx)
    assert mock_bus.publish.call_count == 1

    OpenLoadDialogCommand().execute(context=ctx)
    assert mock_bus.publish.call_count == 2

    CloseModalDialogCommand().execute(context=ctx)
    assert mock_bus.publish.call_count == 3
    assert isinstance(mock_bus.publish.call_args[1]["event"], CloseDialogRequestedEvent)
