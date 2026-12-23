"""Scene Interaction Handler.

Encapsulates mouse click dispatching, hotspot hit detection, and player walk-to routing.
"""

import logging
from collections.abc import Callable, Sequence

from pacframework.core.events import HotspotClickedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)


class SceneInteractionHandler:
    """Handles scene mouse click interactions, hotspot dispatching, and walk routing."""

    def __init__(
        self,
        *,
        scene_manager: SceneManager,
        player: PlayerCharacterEntity,
        event_bus: EventBus,
        walkboxes_provider: Callable[[], Sequence[Polygon] | None],
        selected_item_id_provider: Callable[[], str | None],
    ) -> None:
        """Initialize SceneInteractionHandler.

        Args:
            scene_manager: SceneManager instance for hotspot and walkability checks.
            player: PlayerCharacterEntity instance for navigation dispatching.
            event_bus: EventBus for publishing hotspot events.
            walkboxes_provider: Callback providing the active scene walkbox polygons.
            selected_item_id_provider: Callback providing the currently selected inventory item ID.
        """
        self.scene_manager = scene_manager
        self.player = player
        self.event_bus = event_bus
        self._walkboxes_provider = walkboxes_provider
        self._selected_item_id_provider = selected_item_id_provider

    def handle_mouse_press(
        self,
        *,
        position: Point,
        button: int,
        modifiers: int,
    ) -> bool:
        """Process mouse click within the scene area.

        Args:
            position: Click Point coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.

        Returns:
            True if the click was handled by a hotspot or walkable area, False otherwise.
        """
        del button, modifiers  # Currently unused in default point & click routing
        click_pos = position
        hotspot = self.scene_manager.get_hotspot_at(position=click_pos)

        if hotspot:
            logger.info("Clicked hotspot: %s (%s)", hotspot.id, hotspot.name)
            walk_to = self.scene_manager.get_resolved_walk_to(hotspot=hotspot)
            walkboxes = self._walkboxes_provider()
            selected_item_id = self._selected_item_id_provider()

            def execute_action() -> None:
                self.event_bus.publish(
                    event=HotspotClickedEvent(
                        hotspot=hotspot,
                        selected_item_id=selected_item_id,
                    )
                )

            obstacles = self.scene_manager.get_active_obstacles()
            if walk_to:
                self.player.set_destination(
                    target=walk_to,
                    walkboxes=walkboxes,
                    on_arrival=execute_action,
                    obstacles=obstacles,
                )
            else:
                execute_action()
            return True

        if self.scene_manager.is_walkable(position=click_pos):
            logger.info("Clicked walkable area at (%s, %s)", click_pos.x, click_pos.y)
            walkboxes = self._walkboxes_provider()
            obstacles = self.scene_manager.get_active_obstacles()
            self.player.set_destination(
                target=click_pos,
                walkboxes=walkboxes,
                obstacles=obstacles,
            )
            return True

        return False
