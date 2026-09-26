"""Unit tests for scene events."""

from unittest.mock import MagicMock

from pacframework.core.events import scene
from pacframework.core.events.scene import SceneChangedEvent, SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Point


def test_scene_events_instantiation() -> None:
    req = SceneChangeRequestedEvent(target_scene="tavern", player_pos=Point(x=10.0, y=20.0))
    assert req.target_scene == "tavern"
    assert req.player_pos == Point(x=10.0, y=20.0)

    mock_scene = MagicMock()
    changed = SceneChangedEvent(old_scene_id="s1", new_scene_id="s2", scene=mock_scene)
    assert changed.old_scene_id == "s1"
    assert changed.new_scene_id == "s2"
    assert changed.scene is mock_scene
    assert scene is not None
