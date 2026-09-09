"""Presentation commands package exposing core protocols, dispatcher and built-in commands."""

from pacframework.presentation.commands.base import CommandContext, GameCommand
from pacframework.presentation.commands.dispatcher import CommandDispatcher
from pacframework.presentation.commands.gameplay_control_commands import (
    QuitGameCommand,
    ToggleFullscreenCommand,
    TogglePauseCommand,
)
from pacframework.presentation.commands.save_load_commands import (
    CloseModalDialogCommand,
    LoadGameCommand,
    OpenLoadDialogCommand,
    OpenSaveDialogCommand,
    SaveGameCommand,
)
from pacframework.presentation.commands.scene_commands import ChangeSceneCommand

__all__ = [
    "ChangeSceneCommand",
    "CloseModalDialogCommand",
    "CommandContext",
    "CommandDispatcher",
    "GameCommand",
    "LoadGameCommand",
    "OpenLoadDialogCommand",
    "OpenSaveDialogCommand",
    "QuitGameCommand",
    "SaveGameCommand",
    "ToggleFullscreenCommand",
    "TogglePauseCommand",
]
