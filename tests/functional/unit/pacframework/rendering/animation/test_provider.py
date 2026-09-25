"""Unit tests for animation provider protocol and enum definitions."""

from pacframework.rendering.animation.provider import AnimationAction


def test_animation_action_enum_values() -> None:
    """Verifies that standard animation actions are correctly enumerated."""
    assert AnimationAction.WALK.value == "walk"
    assert AnimationAction.WAIT.value == "wait"
    assert AnimationAction.CAST.value == "cast"
    assert AnimationAction.SLASH.value == "slash"
    assert AnimationAction.DIE.value == "die"
