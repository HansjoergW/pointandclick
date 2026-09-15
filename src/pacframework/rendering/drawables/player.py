"""Player character drawable adapter for scene rendering."""

from pacframework.core.navigation.geometry import Drawable, Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer


class PlayerDrawable(Drawable):
    """Adapter exposing PlayerCharacterEntity as a Drawable for the scene rendering pipeline."""

    def __init__(self, *, player: PlayerCharacterEntity) -> None:
        self.player: PlayerCharacterEntity = player

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the player ground pivot point.

        Returns:
            The Y coordinate integer ground pivot.
        """
        return self.player.get_ground_pivot()

    def draw(self) -> None:
        """Render player character using EntitySpriteRenderer."""
        EntitySpriteRenderer.draw_entity(entity=self.player)

    def ensure_entity(self) -> None:
        """Player is already registered."""
        pass

    @property
    def position(self) -> Point | None:
        """Return position of the player character."""
        return self.player.position
