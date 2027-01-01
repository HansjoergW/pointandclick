"""Core events package — strongly-typed pub/sub event bus and domain event definitions."""

from pacframework.core.events.bus import EventBus, EventHandlerType
from pacframework.core.events.camera import CameraResetRequestedEvent, CameraZoomRequestedEvent
from pacframework.core.events.cutscene import CutsceneStartRequestedEvent
from pacframework.core.events.interaction import HotspotClickedEvent, HotspotInteractedEvent
from pacframework.core.events.inventory import (
    ClearSelectedItemRequestedEvent,
    ItemCombinedEvent,
    ItemExaminedEvent,
    ItemSelectedEvent,
)
from pacframework.core.events.narrative import TriggerDialogRequestedEvent
from pacframework.core.events.scene import SceneChangedEvent, SceneChangeRequestedEvent
from pacframework.core.events.system import (
    CloseDialogRequestedEvent,
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    QuitGameRequestedEvent,
    SaveGameRequestedEvent,
    ToggleDebugModeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)

__all__ = [
    "CameraResetRequestedEvent",
    "CameraZoomRequestedEvent",
    "ClearSelectedItemRequestedEvent",
    "CloseDialogRequestedEvent",
    "CutsceneStartRequestedEvent",
    "DialogType",
    "EventBus",
    "EventHandlerType",
    "GameLoadedEvent",
    "GameSavedEvent",
    "HotspotClickedEvent",
    "HotspotInteractedEvent",
    "ItemCombinedEvent",
    "ItemExaminedEvent",
    "ItemSelectedEvent",
    "LoadGameRequestedEvent",
    "OpenDialogRequestedEvent",
    "PauseStateChangedEvent",
    "QuitGameRequestedEvent",
    "SaveGameRequestedEvent",
    "SceneChangeRequestedEvent",
    "SceneChangedEvent",
    "ToggleDebugModeRequestedEvent",
    "ToggleFullscreenRequestedEvent",
    "TogglePauseRequestedEvent",
    "TriggerDialogRequestedEvent",
]
