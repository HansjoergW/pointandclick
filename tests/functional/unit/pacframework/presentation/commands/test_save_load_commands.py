"""Unit tests for presentation save and load commands."""

from unittest.mock import MagicMock

from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.save_load_commands import (
    CloseModalDialogCommand,
    LoadGameCommand,
    OpenLoadDialogCommand,
    OpenSaveDialogCommand,
    SaveGameCommand,
)


def test_save_game_command() -> None:
    mock_bus = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, event_bus=mock_bus)

    cmd = SaveGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_bus.publish.assert_called_once()


def test_load_game_command() -> None:
    mock_bus = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, event_bus=mock_bus)

    cmd = LoadGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_bus.publish.assert_called_once()


def test_dialog_commands() -> None:
    mock_bus = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, event_bus=mock_bus)

    OpenSaveDialogCommand().execute(context=ctx)
    assert mock_bus.publish.call_count == 1

    OpenLoadDialogCommand().execute(context=ctx)
    assert mock_bus.publish.call_count == 2

    mock_view.ui_manager.has_active_modal.return_value = True
    CloseModalDialogCommand().execute(context=ctx)
    mock_view.ui_manager.pop_modal.assert_called_once()
