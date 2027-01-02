import math
from unittest.mock import MagicMock

import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import PerspectiveScalingModel, resolve_perspective_scaling
from pacframework.core.scene.entities import MovingEntity
from pacframework.core.scene.models import SceneryModel
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawable,
    AnimatedSpriteDrawingModel,
)
from pacframework.rendering.drawables.moving_image import (
    MovingImageDrawable,
    MovingImageDrawingModel,
)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-002", hash="753ec")
def test_perspective_scaling_interpolation():
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)

    entity = MovingEntity(position=Point(x=100.0, y=40.0), speed=10.0, scale=1.0, perspective_scaling=ps)

    # At y_near = 40.0, scale must be exactly scale_near = 1.0
    assert math.isclose(entity.current_scale, 1.0)

    # At y_far = 80.0, scale must be exactly scale_far = 0.5
    entity.y = 80.0
    assert math.isclose(entity.current_scale, 0.5)

    # Clamping tests
    entity.y = 30.0
    assert math.isclose(entity.current_scale, 1.0)

    entity.y = 90.0
    assert math.isclose(entity.current_scale, 0.5)

    # Linear interpolation test at Y=60.0 (halfway between 40 and 80 should be 0.75)
    entity.y = 60.0
    assert math.isclose(entity.current_scale, 0.75)


def test_perspective_scaling_speed_modification():
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)

    entity = MovingEntity(position=Point(x=100.0, y=80.0), speed=10.0, scale=1.0, perspective_scaling=ps)

    # At Y=80.0, scale is 0.5. Since scale=1.0, scale_ratio is 0.5.
    # A movement controller should scale the update step.
    from pacframework.core.navigation.controllers.destination import (
        DestinationMovementController,
    )

    controller = DestinationMovementController()
    entity.movement_controller = controller
    # Set destination further away on X axis
    controller.set_destination(entity=entity, target=Point(x=200, y=80))

    # Perform update of 1.0 second. Speed=10.0, scale_ratio=0.5, expected move_step = 10.0 * 0.5 = 5.0 pixels.
    entity.update(delta_time=1.0)

    assert math.isclose(entity.x, 105.0)


def test_parsing_perspective_scaling_config():
    data = {
        "id": "rat",
        "type": "animated_sprite",
        "image": "assets/sprites/animals/rat.json",
        "scale": 1.0,
        "speed": 40.0,
        "anchor_offset_y": 0,
        "draw_shadow": False,
        "perspective_scaling": {"y_near": 40.0, "scale_near": 1.0, "y_far": 80.0, "scale_far": 0.4},
        "movement": {"type": "patrol", "waypoints": [[70, 70], [60, 40]], "mode": "pingpong"},
    }

    model = AnimatedSpriteDrawingModel(**data)
    assert model.perspective_scaling is not None
    assert model.perspective_scaling.y_near == 40.0
    assert model.perspective_scaling.scale_far == 0.4
    assert model.is_inheriting_perspective is True


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-004", hash="6b493")
def test_resolve_perspective_scaling_hierarchy() -> None:
    scene_ps = PerspectiveScalingModel(y_near=100, scale_near=1.5, y_far=400, scale_far=0.6)
    entity_ps = PerspectiveScalingModel(y_near=50, scale_near=0.8, y_far=200, scale_far=0.3)

    # Custom override takes precedence regardless of inherit flag
    assert (
        resolve_perspective_scaling(entity_scaling=entity_ps, is_inheriting_scene_scaling=True, scene_scaling=scene_ps)
        == entity_ps
    )
    assert (
        resolve_perspective_scaling(entity_scaling=entity_ps, is_inheriting_scene_scaling=False, scene_scaling=scene_ps)
        == entity_ps
    )
    # Omitted entity scaling + inherit=True inherits scene global
    assert (
        resolve_perspective_scaling(entity_scaling=None, is_inheriting_scene_scaling=True, scene_scaling=scene_ps)
        == scene_ps
    )
    # Omitted entity scaling + inherit=False disables scaling
    assert (
        resolve_perspective_scaling(entity_scaling=None, is_inheriting_scene_scaling=False, scene_scaling=scene_ps)
        is None
    )
    # No scene global -> None
    assert (
        resolve_perspective_scaling(entity_scaling=None, is_inheriting_scene_scaling=True, scene_scaling=None) is None
    )


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-004", hash="6b493")
def test_drawables_inherit_override_and_disable_scene_perspective_scaling() -> None:
    scene_ps = PerspectiveScalingModel(y_near=100, scale_near=1.6, y_far=300, scale_far=0.6)
    custom_ps = PerspectiveScalingModel(y_near=100, scale_near=0.9, y_far=300, scale_far=0.4)
    scenery = SceneryModel(perspective_scaling=scene_ps)
    mock_scene_manager = MagicMock()
    mock_scene_manager.current_scene.scenery = scenery
    mock_scene_manager.assets_path = None

    # 1. AnimatedSpriteDrawable inherits scene global by default
    anim_inherit = AnimatedSpriteDrawingModel(
        id="npc_inherit",
        image="assets/sprites/npc.yaml",
        movement={"type": "patrol", "waypoints": [[100, 200], [200, 200]], "mode": "loop"},
    )
    drawable_anim = AnimatedSpriteDrawable(model=anim_inherit, scene_manager=mock_scene_manager)
    drawable_anim._load_animator = MagicMock(return_value=None)  # type: ignore[method-assign]
    drawable_anim._ensure_entity()
    assert drawable_anim.entity is not None
    assert drawable_anim.entity.perspective_scaling == scene_ps
    assert math.isclose(drawable_anim.entity.current_scale, 1.1)

    # 2. MovingImageDrawable with custom override ignores scene global
    mov_override = MovingImageDrawingModel(
        id="bird_override",
        image="assets/objects/bird.png",
        perspective_scaling=custom_ps,
        movement={"type": "patrol", "waypoints": [[100, 200], [200, 200]], "mode": "loop"},
    )
    drawable_mov_override = MovingImageDrawable(model=mov_override, scene_manager=mock_scene_manager)
    drawable_mov_override._ensure_entity()
    assert drawable_mov_override.entity is not None
    assert drawable_mov_override.entity.perspective_scaling == custom_ps
    assert math.isclose(drawable_mov_override.entity.current_scale, 0.65)

    # 3. MovingImageDrawable with is_inheriting_perspective=False disables scaling (uses base width/height)
    mov_disabled = MovingImageDrawingModel(
        id="smoke_disabled",
        image="assets/objects/smoke.png",
        width=48,
        height=48,
        is_inheriting_perspective=False,
        movement={"type": "patrol", "waypoints": [[100, 200], [200, 200]], "mode": "loop"},
    )
    drawable_mov_disabled = MovingImageDrawable(model=mov_disabled, scene_manager=mock_scene_manager)
    drawable_mov_disabled._ensure_entity()
    assert drawable_mov_disabled.entity is not None
    assert drawable_mov_disabled.entity.perspective_scaling is None
    sx, sy = drawable_mov_disabled.entity.resolve_effective_scale(native_width=64.0, native_height=64.0)
    assert math.isclose(sx, 0.75)
    assert math.isclose(sy, 0.75)
