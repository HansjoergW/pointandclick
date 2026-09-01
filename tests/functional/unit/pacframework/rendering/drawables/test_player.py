from pacframework.core.navigation.geometry import Drawable, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.rendering.drawables.player import PlayerDrawable


def test_player_drawable():
    player = PlayerCharacterEntity(position=Point(x=100, y=150))
    drawable = PlayerDrawable(player=player)
    assert isinstance(drawable, Drawable)
    assert drawable.get_ground_pivot() == 140
