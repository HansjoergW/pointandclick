"""Typed event definitions for the PAC Framework presentation layer.

Categorized into:
- Request Events (Intentions: "Please do X")
- Notification Events (Facts: "X has occurred")
"""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from pacframework.core.navigation.geometry import Point


class DialogType(StrEnum):
    """Enumeration of modal dialog types."""

    SAVE = "save"
    LOAD = "load"
    PAUSE = "pause"
    SETTINGS = "settings"


# ==============================================================================
# Request Events (Intentions / Subsystem Command Triggers)
# ==============================================================================


@dataclass(frozen=True, kw_only=True)
class SceneChangeRequestedEvent:
    """Request switching to a target scene with optional spawn coordinates."""

    target_scene: str
    player_pos: Point | None = None


@dataclass(frozen=True, kw_only=True)
class SaveGameRequestedEvent:
    """Request serializing and persisting game state to a save slot."""

    slot_id: str = "quicksave"


@dataclass(frozen=True, kw_only=True)
class LoadGameRequestedEvent:
    """Request loading and restoring game state from a save slot."""

    slot_id: str = "quicksave"


@dataclass(frozen=True, kw_only=True)
class OpenDialogRequestedEvent:
    """Request opening a modal system dialog."""

    dialog_type: DialogType


@dataclass(frozen=True, kw_only=True)
class TogglePauseRequestedEvent:
    """Request toggling gameplay pause and modal pause dialog."""


@dataclass(frozen=True, kw_only=True)
class ToggleFullscreenRequestedEvent:
    """Request toggling fullscreen display mode."""


@dataclass(frozen=True, kw_only=True)
class QuitGameRequestedEvent:
    """Request closing the game window or exiting."""

    is_confirmed: bool = False


@dataclass(frozen=True, kw_only=True)
class TriggerDialogRequestedEvent:
    """Request triggering a dialog message or Ink knot evaluation."""

    dialog_payload: str
    speaker_name: str | None = None


# ==============================================================================
# Notification Events (Facts / State Transitions)
# ==============================================================================


@dataclass(frozen=True, kw_only=True)
class SceneChangedEvent:
    """Emitted after a scene finishes loading, assets are updated and player spawns."""

    old_scene_id: str | None
    new_scene_id: str


@dataclass(frozen=True, kw_only=True)
class GameSavedEvent:
    """Emitted after game state has been successfully persisted to disk."""

    slot_id: str
    filepath: Path


@dataclass(frozen=True, kw_only=True)
class GameLoadedEvent:
    """Emitted after a savegame has been successfully loaded and applied."""

    slot_id: str


@dataclass(frozen=True, kw_only=True)
class PauseStateChangedEvent:
    """Emitted when the pause overlay opens or closes."""

    is_paused: bool


@dataclass(frozen=True, kw_only=True)
class ClearSelectedItemRequestedEvent:
    """Request clearing / deselecting active inventory item."""


@dataclass(frozen=True, kw_only=True)
class HotspotInteractedEvent:
    """Emitted when player triggers an interaction on a scene hotspot."""

    hotspot_id: str
    action_name: str


@dataclass(frozen=True, kw_only=True)
class ItemSelectedEvent:
    """Emitted when active inventory item selection changes."""

    item_id: str | None
