"""Scene Interaction Handler.

Encapsulates mouse click dispatching, hotspot hit detection, verb resolution, and player walk-to routing.
"""

import logging
from collections.abc import Callable, Sequence
from typing import Literal

import arcade

from pacframework.core.events import ClearSelectedItemRequestedEvent, HotspotClickedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import HotspotModel
from pacframework.core.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)

_PRIMARY_VERB_PRIORITY: tuple[str, ...] = ("talk", "use", "walk", "look")


def resolve_primary_verb(*, hotspot: HotspotModel) -> str | None:
    """Resolve the primary non-item interaction verb for a hotspot in two-button mode.

    Priority order: ``talk`` -> ``use`` -> ``walk`` -> ``look`` (fallback if no higher-priority
    verb is declared) -> first remaining non-item action key (excluding ``use_*`` item keys).

    Args:
        hotspot: Target HotspotModel to inspect.

    Returns:
        Resolved primary verb string, or None if no non-item action is declared.
    """
    actions = hotspot.actions
    for verb in _PRIMARY_VERB_PRIORITY:
        if verb in actions:
            return verb
    for key in actions:
        if not key.startswith("use_"):
            return key
    return None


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
        interaction_mode: Literal["single_click", "two_button"] = "two_button",
        walk_to_on_look: bool = False,
    ) -> None:
        """Initialize SceneInteractionHandler.

        Args:
            scene_manager: SceneManager instance for hotspot and walkability checks.
            player: PlayerCharacterEntity instance for navigation dispatching.
            event_bus: EventBus for publishing hotspot events.
            walkboxes_provider: Callback providing the active scene walkbox polygons.
            selected_item_id_provider: Callback providing the currently selected inventory item ID.
            interaction_mode: Pointer interaction mode ('two_button' or 'single_click').
            walk_to_on_look: Whether right-click 'look' interactions walk to walk_to first.
        """
        self.scene_manager = scene_manager
        self.player = player
        self.event_bus = event_bus
        self._walkboxes_provider = walkboxes_provider
        self._selected_item_id_provider = selected_item_id_provider
        self.interaction_mode: Literal["single_click", "two_button"] = interaction_mode
        self.walk_to_on_look: bool = walk_to_on_look

    def _dispatch_hotspot_click(
        self,
        *,
        hotspot: HotspotModel,
        selected_item_id: str | None,
        verb: str | None,
        should_walk: bool,
    ) -> None:
        """Walk to hotspot waypoint if requested and publish HotspotClickedEvent."""
        walk_to = self.scene_manager.get_resolved_walk_to(hotspot=hotspot) if should_walk else None
        walkboxes = self._walkboxes_provider()

        def execute_action() -> None:
            self.event_bus.publish(
                event=HotspotClickedEvent(
                    hotspot=hotspot,
                    selected_item_id=selected_item_id,
                    verb=verb,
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

    def _handle_right_click(self, *, position: Point) -> bool:
        """Handle right-mouse-button click (deselect active item or look at hotspot)."""
        selected_item_id = self._selected_item_id_provider()
        if selected_item_id is not None:
            self.event_bus.publish(event=ClearSelectedItemRequestedEvent())
            return True

        if self.interaction_mode == "single_click":
            return False

        hotspot = self.scene_manager.get_hotspot_at(position=position)
        if hotspot is None:
            return False

        logger.info("Right-clicked hotspot for look: %s (%s)", hotspot.id, hotspot.name)
        self._dispatch_hotspot_click(
            hotspot=hotspot,
            selected_item_id=None,
            verb="look",
            should_walk=self.walk_to_on_look,
        )
        return True

    def handle_mouse_press(
        self,
        *,
        position: Point,
        button: int = arcade.MOUSE_BUTTON_LEFT,
        modifiers: int = 0,
    ) -> bool:
        """Process mouse click within the scene area.

        Args:
            position: Click Point coordinate.
            button: Mouse button identifier (defaults to arcade.MOUSE_BUTTON_LEFT).
            modifiers: Active modifier keys.

        Returns:
            True if the click was handled by a hotspot, item deselect, or walkable area, False otherwise.
        """
        del modifiers
        if button == arcade.MOUSE_BUTTON_RIGHT:
            return self._handle_right_click(position=position)

        if button != arcade.MOUSE_BUTTON_LEFT:
            return False

        click_pos = position
        hotspot = self.scene_manager.get_hotspot_at(position=click_pos)

        if hotspot:
            logger.info("Clicked hotspot: %s (%s)", hotspot.id, hotspot.name)
            selected_item_id = self._selected_item_id_provider()
            verb: str | None = None
            if selected_item_id is None and self.interaction_mode == "two_button":
                verb = resolve_primary_verb(hotspot=hotspot)

            self._dispatch_hotspot_click(
                hotspot=hotspot,
                selected_item_id=selected_item_id,
                verb=verb,
                should_walk=True,
            )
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


__all__ = ["SceneInteractionHandler", "resolve_primary_verb"]
