"""Unit tests for animation provider protocol and enum definitions."""

import pytest

from pacframework.rendering.animation.provider import AnimationAction


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-004", hash="ecfb6")
def test_animation_action_enum_values() -> None:
    """Verifies that standard animation actions are correctly enumerated."""
    assert AnimationAction.WALK.value == "walk"
    assert AnimationAction.WAIT.value == "wait"
    assert AnimationAction.CAST.value == "cast"
    assert AnimationAction.SLASH.value == "slash"
    assert AnimationAction.DIE.value == "die"
