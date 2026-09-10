"""Event system for the pacframework presentation layer.

Exposes standard request events and standard notification events.
"""

from pacframework.presentation.events.events import (
    ClearSelectedItemRequestedEvent,
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    HotspotInteractedEvent,
    ItemSelectedEvent,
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
    "ClearSelectedItemRequestedEvent",
    "DialogType",
    "GameLoadedEvent",
    "GameSavedEvent",
    "HotspotInteractedEvent",
    "ItemSelectedEvent",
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
