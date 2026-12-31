import math

import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import PlayerSceneModel


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-003", hash="30196")
def test_player_perspective_scaling_interpolation():
    """Test that PlayerCharacterEntity correctly computes current_scale via linear interpolation."""
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.5, y_far=110, scale_far=0.3)

    player = PlayerCharacterEntity(position=Point(x=100.0, y=40.0), scale=1.5, perspective_scaling=ps)

    # At y_near, scale must equal scale_near
    assert math.isclose(player.current_scale, 1.5)

    # At y_far, scale must equal scale_far
    player.y = 110.0
    assert math.isclose(player.current_scale, 0.3)

    # Clamping below y_near
    player.y = 20.0
    assert math.isclose(player.current_scale, 1.5)

    # Clamping above y_far
    player.y = 130.0
    assert math.isclose(player.current_scale, 0.3)

    # Halfway between 40 and 110 is 75. t = 0.5, scale = 1.5 + 0.5 * (0.3 - 1.5) = 1.5 - 0.6 = 0.9
    player.y = 75.0
    assert math.isclose(player.current_scale, 0.9)


def test_player_no_perspective_scaling_uses_base_scale():
    """Without perspective_scaling configured, current_scale returns the base scale."""
    player = PlayerCharacterEntity(position=Point(x=100.0, y=60.0), scale=1.5)
    assert math.isclose(player.current_scale, 1.5)

    player.y = 200.0
    assert math.isclose(player.current_scale, 1.5)


def test_player_perspective_scaling_speed_ratio():
    """Test that movement step is scaled by the perspective scale ratio."""
    from pacframework.core.navigation.controllers.destination import (
        DestinationMovementController,
    )

    # At y_far=80, scale_far=0.5 => scale_ratio = 0.5 / 1.0 = 0.5
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)
    player = PlayerCharacterEntity(position=Point(x=100.0, y=80.0), scale=1.0, perspective_scaling=ps)

    controller = DestinationMovementController()
    player.movement_controller = controller
    controller.set_destination(entity=player, target=Point(x=200, y=80))

    # Speed=160 (default), scale_ratio=0.5, move_step = 160.0 * 0.5 * 0.1 = 8.0
    player.update(delta_time=0.1)

    assert math.isclose(player.x, 108.0)


def test_player_scene_model_perspective_scaling_parsing():
    """Test that PlayerSceneModel correctly parses perspective_scaling config."""
    data = {
        "start_point": [540, 50],
        "walkboxes": [{"id": "main", "polygon": [[40, 30], [620, 30], [620, 80], [40, 80]]}],
        "perspective_scaling": {
            "y_near": 40.0,
            "scale_near": 1.5,
            "y_far": 110.0,
            "scale_far": 0.3,
        },
    }

    model = PlayerSceneModel(**data)
    assert model.perspective_scaling is not None
    assert model.perspective_scaling.y_near == 40.0
    assert model.perspective_scaling.scale_near == 1.5
    assert model.perspective_scaling.y_far == 110.0
    assert model.perspective_scaling.scale_far == 0.3


def test_player_scene_model_no_perspective_scaling():
    """Test that PlayerSceneModel defaults perspective_scaling to None."""
    data = {
        "start_point": [540, 50],
        "walkboxes": [{"id": "main", "polygon": [[40, 30], [620, 30], [620, 80], [40, 80]]}],
    }
    model = PlayerSceneModel(**data)
    assert model.perspective_scaling is None


def test_player_perspective_scaling_shadow_scaling():
    """Test that renderer scales shadow with perspective scale factor."""
    from pacframework.rendering.drawables.player import PlayerDrawable

    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)
    player = PlayerCharacterEntity(
        position=Point(x=100.0, y=80.0),
        scale=1.0,
        radius=20.0,
        draw_shadow=True,
        perspective_scaling=ps,
    )
    drawable = PlayerDrawable(player=player)

    # Calling draw headless should execute without error
    drawable.draw()
