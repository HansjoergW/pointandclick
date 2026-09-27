"""System, window, lifecycle and state persistence event definitions."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from pacframework.core.savegame.models import SaveGameDataModel


class DialogType(StrEnum):
    """Enumeration of modal dialog types."""

    SAVE = "save"
    LOAD = "load"
    PAUSE = "pause"
    SETTINGS = "settings"


@dataclass(frozen=True, kw_only=True)
class SaveGameRequestedEvent:
    """Request serializing and persisting game state to a save slot."""

    slot_id: str = "quicksave"


@dataclass(frozen=True, kw_only=True)
class LoadGameRequestedEvent:
    """Request loading and restoring game state from a save slot."""

    slot_id: str = "quicksave"


@dataclass(frozen=True, kw_only=True)
class GameSavedEvent:
    """Emitted after game state has been successfully persisted to disk."""

    slot_id: str
    filepath: Path


@dataclass(frozen=True, kw_only=True)
class GameLoadedEvent:
    """Emitted after a savegame has been successfully loaded and applied."""

    slot_id: str
    state: SaveGameDataModel


@dataclass(frozen=True, kw_only=True)
class OpenDialogRequestedEvent:
    """Request opening a modal system dialog."""

    dialog_type: DialogType


@dataclass(frozen=True, kw_only=True)
class CloseDialogRequestedEvent:
    """Request closing the active modal system dialog or dialog of specified type."""

    dialog_type: DialogType | None = None


@dataclass(frozen=True, kw_only=True)
class TogglePauseRequestedEvent:
    """Request toggling gameplay pause and modal pause dialog."""


@dataclass(frozen=True, kw_only=True)
class PauseStateChangedEvent:
    """Emitted when the pause overlay opens or closes."""

    is_paused: bool


@dataclass(frozen=True, kw_only=True)
class ToggleFullscreenRequestedEvent:
    """Request toggling fullscreen display mode."""


@dataclass(frozen=True, kw_only=True)
class ToggleDebugModeRequestedEvent:
    """Request toggling debug overlay mode across scenes and sections."""


@dataclass(frozen=True, kw_only=True)
class QuitGameRequestedEvent:
    """Request closing the game window or exiting."""

    is_confirmed: bool = False
