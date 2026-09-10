"""Event system for the pacframework presentation layer.

Exposes standard request events and standard notification events.
"""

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
    TriggerDialogRequestedEvent,
)

__all__ = [
    "DialogType",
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
    "TriggerDialogRequestedEvent",
]
