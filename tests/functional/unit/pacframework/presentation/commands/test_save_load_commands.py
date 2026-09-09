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
    mock_coord = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, save_load_coordinator=mock_coord)

    cmd = SaveGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_coord.save_game.assert_called_once_with(slot_id="slot_1")

    # Delegation via event_bus
    mock_bus = MagicMock()
    ctx_bus = CommandContext(view=mock_view, save_load_coordinator=None, event_bus=mock_bus)
    cmd.execute(context=ctx_bus)
    mock_bus.publish.assert_called_once()


def test_load_game_command() -> None:
    mock_coord = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, save_load_coordinator=mock_coord)

    cmd = LoadGameCommand(slot_id="slot_1")
    cmd.execute(context=ctx)
    mock_coord.load_game.assert_called_once_with(slot_id="slot_1")

    # Delegation via event_bus
    mock_bus = MagicMock()
    ctx_bus = CommandContext(view=mock_view, save_load_coordinator=None, event_bus=mock_bus)
    cmd.execute(context=ctx_bus)
    mock_bus.publish.assert_called_once()


def test_dialog_commands() -> None:
    mock_coord = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, save_load_coordinator=mock_coord)

    OpenSaveDialogCommand().execute(context=ctx)
    mock_coord.open_save_dialog.assert_called_once()

    OpenLoadDialogCommand().execute(context=ctx)
    mock_coord.open_load_dialog.assert_called_once()

    mock_view.ui_manager.has_active_modal.return_value = True
    CloseModalDialogCommand().execute(context=ctx)
    mock_view.ui_manager.pop_modal.assert_called_once()
