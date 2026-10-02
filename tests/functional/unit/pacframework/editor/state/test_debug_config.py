"""Unit tests for DebugLaunchConfig model."""

from pacframework.editor.state.debug_config import DebugLaunchConfig


def test_debug_launch_config_initialization() -> None:
    """Verifies default values and field assignment in DebugLaunchConfig."""
    cfg = DebugLaunchConfig(
        spawn_point=(150.0, 250.0),
        initial_items=["key_brass", "lantern"],
        active_item="lantern",
        story_flags={"door_unlocked": True, "times_talked": 3},
    )
    assert cfg.spawn_point == (150.0, 250.0)
    assert cfg.initial_items == ["key_brass", "lantern"]
    assert cfg.active_item == "lantern"
    assert cfg.story_flags["door_unlocked"] is True
    assert cfg.story_flags["times_talked"] == 3


def test_debug_launch_config_defaults() -> None:
    """Verifies empty default fields in DebugLaunchConfig."""
    cfg = DebugLaunchConfig()
    assert cfg.spawn_point is None
    assert cfg.initial_items == []
    assert cfg.active_item is None
    assert cfg.story_flags == {}
