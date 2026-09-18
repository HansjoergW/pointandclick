"""Unit tests for scene events."""

from pacframework.core.events import scene
from pacframework.core.events.scene import SceneChangedEvent, SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Point


def test_scene_events_instantiation() -> None:
    req = SceneChangeRequestedEvent(target_scene="tavern", player_pos=Point(x=10.0, y=20.0))
    assert req.target_scene == "tavern"
    assert req.player_pos == Point(x=10.0, y=20.0)

    changed = SceneChangedEvent(old_scene_id="s1", new_scene_id="s2")
    assert changed.old_scene_id == "s1"
    assert changed.new_scene_id == "s2"
    assert scene is not None
