"""Scene-related event definitions."""

from dataclasses import dataclass

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import SceneModel


@dataclass(frozen=True, kw_only=True)
class SceneChangeRequestedEvent:
    """Request switching to a target scene with optional spawn coordinates."""

    target_scene: str
    player_pos: Point | None = None
    suppressed: bool = False


@dataclass(frozen=True, kw_only=True)
class SceneChangedEvent:
    """Emitted after a scene finishes loading, assets are updated and player spawns."""

    old_scene_id: str | None
    new_scene_id: str
    scene: SceneModel
