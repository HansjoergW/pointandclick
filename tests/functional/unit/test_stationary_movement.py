"""Functional unit tests for stationary movement controller and animated scenery rendering."""

from pacframework.core.json.models import (
    MovingCharacterDrawingModel,
    StationaryMovementConfigModel,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.movement_controller import StationaryMovementController
from pacframework.core.scene.entities import MovingEntity, SceneryCharacter
from pacframework.rendering.renderers import MovingCharacterRenderer


def test_stationary_movement_config_model_parsing():
    """Verify StationaryMovementConfigModel schema parsing and defaults."""
    model = StationaryMovementConfigModel(
        type="stationary",
        position=Point(x=410, y=360),
        action="run",
    )
    assert model.movement_type == "stationary"
    assert model.position == Point(x=410, y=360)
    assert model.action == "run"
    assert model.fps is None

    drawing_model = MovingCharacterDrawingModel(
        id="smoke",
        type="moving_character",
        image="assets/sprites/objects/smoke.json",
        scale=1.0,
        draw_shadow=False,
        movement=model,
    )
    assert drawing_model.id == "smoke"
    assert drawing_model.draw_shadow is False
    assert drawing_model.movement.movement_type == "stationary"


def test_stationary_movement_controller_behavior():
    """Verify StationaryMovementController maintains position and sets action."""
    controller = StationaryMovementController(
        position=Point(x=150, y=250),
        action="smoke_loop",
        fps=12.0,
    )
    entity = MovingEntity(x=0.0, y=0.0)
    entity.movement_controller = controller

    assert controller.is_moving is False
    assert controller.waypoints == [Point(x=150, y=250)]

    # Update advances anim_time and aligns coordinates
    entity.update(0.5)
    assert entity.x == 150.0
    assert entity.y == 250.0
    assert entity.anim_time == 0.5
    assert entity.walk_fps == 12.0
    assert entity.current_action == "smoke_loop"
    assert entity.is_moving is False


def test_moving_character_renderer_with_stationary_movement():
    """Verify MovingCharacterRenderer initializes StationaryMovementController and scenery entity."""
    drawing_model = MovingCharacterDrawingModel(
        id="chimney_smoke",
        type="moving_character",
        image="assets/sprites/objects/smoke.json",
        scale=1.0,
        draw_shadow=False,
        movement=StationaryMovementConfigModel(
            type="stationary",
            position=Point(x=410, y=360),
            action="run",
        ),
    )
    renderer = MovingCharacterRenderer(drawing_model)
    renderer._ensure_character()

    assert renderer.character is not None
    assert isinstance(renderer.character, SceneryCharacter)
    assert renderer.character.x == 410.0
    assert renderer.character.y == 360.0
    assert renderer.character.draw_shadow is False
    assert isinstance(renderer.character.movement_controller, StationaryMovementController)

    renderer.update(0.2)
    assert renderer.character.anim_time == 0.2
    assert renderer.character.current_action == "run"
