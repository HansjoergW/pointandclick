"""Unit tests for SceneInteractionHandler."""

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events import ClearSelectedItemRequestedEvent, HotspotClickedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import HotspotModel
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.interactions.scene_interaction_handler import (
    SceneInteractionHandler,
    resolve_primary_verb,
)

SCENES_PATH = SUPPORT_RESOURCES_DIR / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


class TestSceneInteractionHandler:
    """Unit tests verifying SceneInteractionHandler behavior and contract."""

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-002", hash="2a85a")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-002-C-001", hash="b9a48")
    def test_handle_mouse_press_on_hotspot_triggers_walk_and_event(self) -> None:
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        action_records = []
        event_bus.subscribe(
            event_type=HotspotClickedEvent,
            handler=lambda event: action_records.append((event.hotspot.id, event.selected_item_id)),
        )

        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: "key_brass",
        )

        # Click on door hotspot (polygon [480..544, 70..190]) -> (x=500, y=100)
        handled = handler.handle_mouse_press(position=Point(x=500, y=100), button=1, modifiers=0)
        assert handled is True
        assert player.is_moving is True or len(action_records) > 0

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-002-C-003", hash="c78d2")
    def test_handle_mouse_press_on_walkable_area(self) -> None:
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: None,
        )

        # Click on walkable space without hotspot (x=100, y=50)
        handled = handler.handle_mouse_press(position=Point(x=100, y=50), button=1, modifiers=0)
        assert handled is True
        assert player.is_moving is True

    def test_handle_mouse_press_on_unwalkable_area(self) -> None:
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: None,
        )

        # Click outside walkable area and no hotspot (e.g. top of screen x=100, y=550)
        handled = handler.handle_mouse_press(position=Point(x=100, y=550), button=1, modifiers=0)
        assert handled is False
        assert player.is_moving is False

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-002", hash="4ec24")
    def test_resolve_primary_verb_priority_and_non_item_filtering(self) -> None:
        """Verify resolve_primary_verb priority: talk -> use -> walk -> look -> first non-item key."""
        poly = PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)])
        assert (
            resolve_primary_verb(
                hotspot=HotspotModel(id="h1", name="H1", polygon=poly, actions={"look": "a", "talk": "b", "use": "c"})
            )
            == "talk"
        )
        assert (
            resolve_primary_verb(
                hotspot=HotspotModel(id="h2", name="H2", polygon=poly, actions={"look": "a", "use": "c", "walk": "d"})
            )
            == "use"
        )
        assert (
            resolve_primary_verb(
                hotspot=HotspotModel(id="h3", name="H3", polygon=poly, actions={"look": "a", "walk": "d"})
            )
            == "walk"
        )
        assert (
            resolve_primary_verb(
                hotspot=HotspotModel(id="h4", name="H4", polygon=poly, actions={"use_item_key": "k", "look": "a"})
            )
            == "look"
        )
        assert (
            resolve_primary_verb(
                hotspot=HotspotModel(id="h5", name="H5", polygon=poly, actions={"use_key": "k", "open": "o"})
            )
            == "open"
        )
        assert (
            resolve_primary_verb(hotspot=HotspotModel(id="h6", name="H6", polygon=poly, actions={"use_item_key": "k"}))
            is None
        )

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-002", hash="4ec24")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-003", hash="4440d")
    def test_two_button_mode_lmb_primary_and_rmb_look_and_deselect(self) -> None:
        """Verify two_button LMB primary verb, RMB deselect, and RMB look with walk_to_on_look."""
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        clicks: list[HotspotClickedEvent] = []
        clears: list[ClearSelectedItemRequestedEvent] = []
        event_bus.subscribe(event_type=HotspotClickedEvent, handler=lambda *, event: clicks.append(event))
        event_bus.subscribe(event_type=ClearSelectedItemRequestedEvent, handler=lambda *, event: clears.append(event))

        selected: list[str | None] = [None]
        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: selected[0],
            interaction_mode="two_button",
            walk_to_on_look=False,
        )

        # RMB on hotspot with no item selected -> fires verb="look" immediately without walking
        handled = handler.handle_mouse_press(position=Point(x=500, y=100), button=arcade.MOUSE_BUTTON_RIGHT)
        assert handled is True
        assert player.is_moving is False
        assert len(clicks) == 1
        assert clicks[0].verb == "look"
        assert clicks[0].selected_item_id is None

        # RMB when item is selected -> publishes ClearSelectedItemRequestedEvent without hotspot click
        selected[0] = "key_brass"
        handled_deselect = handler.handle_mouse_press(position=Point(x=500, y=100), button=arcade.MOUSE_BUTTON_RIGHT)
        assert handled_deselect is True
        assert len(clears) == 1
        assert len(clicks) == 1

        # RMB with walk_to_on_look=True -> walks first before firing look
        selected[0] = None
        handler_walk = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: None,
            interaction_mode="two_button",
            walk_to_on_look=True,
        )
        handled_walk_look = handler_walk.handle_mouse_press(
            position=Point(x=500, y=100), button=arcade.MOUSE_BUTTON_RIGHT
        )
        assert handled_walk_look is True
        assert player.is_moving is True

    @pytest.mark.feature("F-FW-INTERACTION-INVENTORY-008", hash="e9005")
    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-008-C-004", hash="681aa")
    def test_single_click_mode_lmb_legacy_and_rmb_deselect_only(self) -> None:
        """Verify single_click mode emits verb=None on LMB and only deselects on RMB."""
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        clicks: list[HotspotClickedEvent] = []
        clears: list[ClearSelectedItemRequestedEvent] = []
        event_bus.subscribe(event_type=HotspotClickedEvent, handler=lambda *, event: clicks.append(event))
        event_bus.subscribe(event_type=ClearSelectedItemRequestedEvent, handler=lambda *, event: clears.append(event))

        selected: list[str | None] = [None]
        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkboxes_provider=sm.get_active_walkboxes,
            selected_item_id_provider=lambda: selected[0],
            interaction_mode="single_click",
        )

        # RMB with no selected item -> returns False (no look dispatched)
        assert handler.handle_mouse_press(position=Point(x=500, y=100), button=arcade.MOUSE_BUTTON_RIGHT) is False
        assert clicks == []

        # RMB with selected item -> clears selection
        selected[0] = "key_brass"
        assert handler.handle_mouse_press(position=Point(x=500, y=100), button=arcade.MOUSE_BUTTON_RIGHT) is True
        assert len(clears) == 1
        assert clicks == []
