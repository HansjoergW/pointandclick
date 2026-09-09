"""Event system for the pacframework presentation layer.

Exposes EventBus, standard request events, and standard notification events.
"""

from pacframework.presentation.events.bus import EventBus
from pacframework.presentation.events.events import (
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    HotspotInteractedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    SceneChangedEvent,
    SceneChangeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)

__all__ = [
    "DialogType",
    "EventBus",
    "GameLoadedEvent",
    "GameSavedEvent",
    "HotspotInteractedEvent",
    "LoadGameRequestedEvent",
    "OpenDialogRequestedEvent",
    "PauseStateChangedEvent",
    "QuitGameRequestedEvent",
    "SaveGameRequestedEvent",
    "SceneChangeRequestedEvent",
    "SceneChangedEvent",
    "ToggleFullscreenRequestedEvent",
    "TogglePauseRequestedEvent",
]
