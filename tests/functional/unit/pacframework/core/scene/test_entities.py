import math
from pathlib import Path

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.rendering.animation.lpc import LPCSpriteSheet
from pacframework.rendering.animation.provider import AnimationDirection
from pacframework.rendering.drawables.player import PlayerDrawable
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
SHEET_PATH = TEST_RESOURCES_DIR / "sprites" / "player" / "player_sheet.png"


class TestPlayerCharacterEntity:
    """Tests for PlayerCharacterEntity movement and pathfinding integration."""

    def test_initial_position_and_state(self):
        player = PlayerCharacterEntity(x=100.0, y=200.0, speed=100.0)
        assert player.position == (100.0, 200.0)
        assert player.is_moving is False

    def test_movement_and_on_arrival_callback(self):
        player = PlayerCharacterEntity(x=0.0, y=0.0, speed=100.0)
        arrived = False

        def callback():
            nonlocal arrived
            arrived = True

        player.set_destination(Point(x=50, y=0), on_arrival=callback)
        assert arrived is False
        player.update(0.6)
        assert player.x == 50.0
        assert arrived is True

    def test_get_current_direction(self):
        player = PlayerCharacterEntity()

        # Test East
        player.facing_angle = 0.0
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.EAST
        player.facing_angle = math.radians(30.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.EAST

        # Test North
        player.facing_angle = math.radians(90.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.NORTH

        # Test West
        player.facing_angle = math.radians(180.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.WEST

        # Test South
        player.facing_angle = math.radians(270.0)
        assert EntitySpriteRenderer.get_current_direction(player) == AnimationDirection.SOUTH

    def test_draw_headless(self):
        animator = LPCSpriteSheet(SHEET_PATH)
        player = PlayerCharacterEntity(x=150.0, y=150.0, animator=animator)
        drawable = PlayerDrawable(player)
        drawable.draw()
