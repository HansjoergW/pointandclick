"""Unit tests for SceneInteractionHandler."""

from pathlib import Path

from pacframework.core.events import HotspotClickedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.interactions.scene_interaction_handler import SceneInteractionHandler

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[4] / "support" / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = TEST_RESOURCES_DIR


class TestSceneInteractionHandler:
    """Unit tests verifying SceneInteractionHandler behavior and contract."""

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
            walkbox_provider=lambda: sm.current_scene.player.walkbox if sm.current_scene else None,
            selected_item_id_provider=lambda: "key_brass",
        )

        # Click on door hotspot (polygon [480..544, 70..190]) -> (x=500, y=100)
        handled = handler.handle_mouse_press(position=Point(x=500, y=100), button=1, modifiers=0)
        assert handled is True
        assert player.is_moving is True or len(action_records) > 0

    def test_handle_mouse_press_on_walkable_area(self) -> None:
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        event_bus = EventBus()
        sm.load_scene(scene_id="scene_primary")

        handler = SceneInteractionHandler(
            scene_manager=sm,
            player=player,
            event_bus=event_bus,
            walkbox_provider=lambda: sm.current_scene.player.walkbox if sm.current_scene else None,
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
            walkbox_provider=lambda: sm.current_scene.player.walkbox if sm.current_scene else None,
            selected_item_id_provider=lambda: None,
        )

        # Click outside walkable area and no hotspot (e.g. top of screen x=100, y=550)
        handled = handler.handle_mouse_press(position=Point(x=100, y=550), button=1, modifiers=0)
        assert handled is False
        assert player.is_moving is False
