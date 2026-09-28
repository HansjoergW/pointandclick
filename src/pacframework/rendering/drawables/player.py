"""Player character drawable adapter for scene rendering."""

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.rendering.drawables.base import BaseDrawable
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer


class PlayerDrawable(BaseDrawable):
    """Adapter exposing PlayerCharacterEntity as a Drawable for the scene rendering pipeline."""

    def __init__(self, *, player: PlayerCharacterEntity) -> None:
        self.player: PlayerCharacterEntity = player

    @property
    def position(self) -> Point | None:
        """Get the position of the player character entity."""
        return self.player.position

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the player ground pivot point.

        Returns:
            The Y coordinate integer ground pivot.
        """
        return self.player.get_ground_pivot()

    def draw(self) -> None:
        """Render player character using EntitySpriteRenderer."""
        EntitySpriteRenderer.draw_entity(entity=self.player)
