import math

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.controllers.destination import DestinationMovementController
from pacframework.core.navigation.geometry import Direction, Point
from pacframework.core.scene.entities import MovingEntity, PlayerCharacterEntity
from pacframework.rendering.animation.manifest import ManifestSpriteSheet
from pacframework.rendering.drawables.player import PlayerDrawable
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer

MANIFEST_PATH = SUPPORT_RESOURCES_DIR / "sprites" / "player" / "player.yaml"


class TestPlayerCharacterEntity:
    """Tests for PlayerCharacterEntity movement and pathfinding integration."""

    def test_initial_position_and_state(self):
        player = PlayerCharacterEntity(position=Point(x=100.0, y=200.0), speed=100.0)
        assert player.position == Point(x=100.0, y=200.0)
        assert player.is_moving is False

    def test_movement_and_on_arrival_callback(self):
        player = PlayerCharacterEntity(position=Point(x=0.0, y=0.0), speed=100.0)
        arrived = False

        def callback():
            nonlocal arrived
            arrived = True

        player.set_destination(target=Point(x=50, y=0), on_arrival=callback)
        assert arrived is False
        player.update(delta_time=0.6)
        assert player.x == 50.0
        assert arrived is True

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-003", hash="0625e")
    def test_get_current_direction(self):
        player = PlayerCharacterEntity()

        # Test East
        player.facing_angle = 0.0
        assert EntitySpriteRenderer.get_current_direction(entity=player) == Direction.EAST
        assert player.current_direction == Direction.EAST
        player.facing_angle = math.radians(30.0)
        assert EntitySpriteRenderer.get_current_direction(entity=player) == Direction.EAST
        assert player.current_direction == Direction.EAST

        # Test North
        player.facing_angle = math.radians(90.0)
        assert EntitySpriteRenderer.get_current_direction(entity=player) == Direction.NORTH
        assert player.current_direction == Direction.NORTH

        # Test West
        player.facing_angle = math.radians(180.0)
        assert EntitySpriteRenderer.get_current_direction(entity=player) == Direction.WEST
        assert player.current_direction == Direction.WEST

        # Test South
        player.facing_angle = math.radians(270.0)
        assert EntitySpriteRenderer.get_current_direction(entity=player) == Direction.SOUTH
        assert player.current_direction == Direction.SOUTH

        # Test setting current_direction
        player.current_direction = "up"
        assert player.current_direction == Direction.NORTH
        player.current_direction = Direction.WEST
        assert player.current_direction == Direction.WEST

    def test_draw_headless(self):
        animator = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)
        player = PlayerCharacterEntity(position=Point(x=150.0, y=150.0), animator=animator)
        drawable = PlayerDrawable(player=player)
        drawable.draw()


class TestMovingEntity:
    """Tests for MovingEntity base capabilities and protocol-based navigation."""

    def test_moving_entity_with_destination_controller(self):
        from pacframework.core.navigation.controllers.destination import DestinationMovementController

        ctrl = DestinationMovementController()
        entity = MovingEntity(position=Point(x=10.0, y=20.0), speed=100.0, movement_controller=ctrl)
        arrived = False

        def on_arrive():
            nonlocal arrived
            arrived = True

        entity.set_destination(target=Point(x=60, y=20), on_arrival=on_arrive)
        assert entity.is_moving is True
        assert entity.on_arrival is on_arrive

        entity.update(delta_time=0.6)
        assert entity.x == 60.0
        assert arrived is True
        assert entity.is_moving is False

    def test_moving_entity_with_static_controller_ignores_destination(self, caplog):
        entity = MovingEntity(position=Point(x=10.0, y=20.0))
        entity.set_destination(target=Point(x=100, y=100))
        assert entity.is_moving is False
        assert "non-navigable controller" in caplog.text

    def test_moving_entity_pause_resume_movement(self):
        ctrl = DestinationMovementController()
        entity = MovingEntity(position=Point(x=10.0, y=20.0), speed=100.0, movement_controller=ctrl)
        entity.set_destination(target=Point(x=100, y=20))
        assert entity.is_moving is True

        entity.pause_movement()
        assert entity.paused is True
        assert entity.is_moving is False

        entity.resume_movement()
        assert entity.paused is False
        assert entity.is_moving is True

    def test_moving_entity_navigate_to_with_non_navigable_controller(self):
        entity = MovingEntity(position=Point(x=10.0, y=20.0), speed=100.0)
        # Defaults to StaticMovementController
        from pacframework.core.navigation.controllers.base import StaticMovementController

        assert isinstance(entity.movement_controller, StaticMovementController)

        arrived = False

        def on_arrive():
            nonlocal arrived
            arrived = True

        res = entity.navigate_to(target=Point(x=30.0, y=20.0), on_arrival=on_arrive)
        assert res is True
        assert entity.is_moving is True

        entity.update(delta_time=0.3)
        assert entity.x == 30.0
        assert arrived is True

    def test_base_entity_movement_methods_are_safe_noops(self):
        from pacframework.core.navigation.direction import Direction
        from pacframework.core.scene.entities import Entity

        base_entity = Entity(position=Point(x=5.0, y=10.0))
        base_entity.pause_movement()
        base_entity.resume_movement()
        assert base_entity.navigate_to(target=Point(x=10.0, y=10.0)) is False
        assert base_entity.pop_movement_controller() is None
        base_entity.set_direction(direction=Direction.NORTH)

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-006", hash="76ca5")
    def test_entity_draw_shadow_defaults_false_and_accepts_override(self) -> None:
        """MovingEntity and PlayerCharacterEntity default draw_shadow to False and accept True."""
        moving_default = MovingEntity(position=Point(x=10.0, y=20.0))
        moving_shadow = MovingEntity(position=Point(x=10.0, y=20.0), draw_shadow=True)
        player_default = PlayerCharacterEntity(position=Point(x=10.0, y=20.0))
        player_shadow = PlayerCharacterEntity(position=Point(x=10.0, y=20.0), draw_shadow=True)

        assert moving_default.draw_shadow is False
        assert moving_shadow.draw_shadow is True
        assert player_default.draw_shadow is False
        assert player_shadow.draw_shadow is True

    def test_resolve_effective_scale_non_uniform_and_perspective(self) -> None:
        """MovingEntity resolves independent (scale_x, scale_y) and multiplies both by perspective_factor."""
        from pacframework.core.scene.drawings import PerspectiveScalingModel

        ps = PerspectiveScalingModel(y_near=100, scale_near=1.0, y_far=300, scale_far=0.5)
        ent = MovingEntity(
            position=Point(x=100.0, y=200.0),
            scale=1.0,
            base_width=128,
            base_height=64,
            perspective_scaling=ps,
        )
        # Midpoint y=200 -> perspective_factor=0.75; base=(2.0, 1.0) -> effective=(1.5, 0.75)
        sx, sy = ent.resolve_effective_scale(native_width=64.0, native_height=64.0)
        assert sx == pytest.approx(1.5)
        assert sy == pytest.approx(0.75)

        # Native (None) with active perspective -> (0.75, 0.75)
        ent_native = MovingEntity(position=Point(x=100.0, y=200.0), scale=1.5, perspective_scaling=ps)
        sx2, sy2 = ent_native.resolve_effective_scale(native_width=64.0, native_height=64.0)
        assert sx2 == pytest.approx(0.75)
        assert sy2 == pytest.approx(0.75)
