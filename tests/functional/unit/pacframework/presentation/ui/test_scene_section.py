import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events import HotspotClickedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection
from pacframework.rendering.drawables.base import BaseDrawable
from pacframework.rendering.drawables.player import PlayerDrawable
from pacframework.rendering.drawables.static_image import StaticImageDrawable, StaticImageDrawingModel

SCENES_PATH = SUPPORT_RESOURCES_DIR / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


def _make_scene_section(
    *,
    scene_manager: SceneManager,
    player: PlayerCharacterEntity,
    camera_controller: CameraController | None = None,
    event_bus: EventBus | None = None,
) -> SceneSection:
    cam = camera_controller or CameraController(
        viewport_size=Dimension(width=800, height=600),
        world_size=Dimension(width=800, height=600),
    )
    bus = event_bus or EventBus()
    return SceneSection(
        scene_manager=scene_manager,
        player=player,
        camera_controller=cam,
        event_bus=bus,
    )


class TestSceneSection:
    """Unit tests for SceneSection."""

    @pytest.mark.feature("F-FW-SCENE-RENDERING-003", hash="b4519")
    @pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-001", hash="2641b")
    def test_z_order_sorting(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))  # ground_pivot = 100 - 10 = 90
        section = _make_scene_section(scene_manager=sm, player=player)

        scene = SceneModel(
            id="mock_street",
            player=PlayerSceneModel(
                start_point=PixelPoint(x=100, y=50),
                walkboxes=[
                    WalkboxModel(
                        id="main",
                        polygon=PixelPolygon(
                            vertices=[
                                PixelPoint(x=0, y=0),
                                PixelPoint(x=500, y=0),
                                PixelPoint(x=500, y=200),
                                PixelPoint(x=0, y=200),
                            ]
                        ),
                    )
                ],
                initial_action="wait",
            ),
            scenery=SceneryModel(
                background_image="assets/backgrounds/room_street_bg.png",
                foreground_image=None,
                drawings=[
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=PixelBoundingBox(
                            bottom_left=PixelPoint(x=250, y=65), top_right=PixelPoint(x=270, y=213)
                        ),
                        anchor_offset_y=0,
                    ),
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=PixelBoundingBox(
                            bottom_left=PixelPoint(x=500, y=55), top_right=PixelPoint(x=520, y=203)
                        ),
                        anchor_offset_y=0,
                    ),
                ],
            ),
            hotspots=[],
        )
        sm.current_scene = scene

        custom_drawing = StaticImageDrawingModel(
            type="static_img_object",
            image="assets/objects/lantern.png",
            drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=125), top_right=PixelPoint(x=120, y=200)),
            anchor_offset_y=0,
        )
        sm.current_scene.scenery.drawings.append(custom_drawing)

        orig_drawing_draw = StaticImageDrawable.draw
        orig_player_draw = PlayerDrawable.draw
        calls = []
        try:

            def spy_drawing_draw(self):
                if self.model == custom_drawing:
                    calls.append("custom")
                else:
                    calls.append("lantern")

            def spy_player_draw(self):
                calls.append("player")

            StaticImageDrawable.draw = spy_drawing_draw
            PlayerDrawable.draw = spy_player_draw

            section.on_draw()
        finally:
            StaticImageDrawable.draw = orig_drawing_draw
            PlayerDrawable.draw = orig_player_draw

        assert calls == ["custom", "player", "lantern", "lantern"]

    def test_load_scene_textures(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player)
        sm.load_scene(scene_id="scene_primary")
        section._update_scene_assets()

        assert section._background_texture is not None
        assert section._foreground_texture is not None

    def test_draw_scene_layers(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player)
        sm.load_scene(scene_id="scene_primary")
        section.draw_background(screen_width=640, screen_height=360)
        section.draw_foreground(screen_width=640, screen_height=360)

    def test_debug_mode_toggle(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player)
        assert section.debug_mode is False
        section.debug_mode = True
        assert section.debug_mode is True

    def test_draw_debug(self):
        import arcade

        win = arcade.Window(width=640, height=360, visible=False)
        try:
            sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
            player = PlayerCharacterEntity(position=Point(x=100, y=100))
            section = _make_scene_section(scene_manager=sm, player=player)
            sm.load_scene(scene_id="scene_primary")
            section.draw_debug()
            section.debug_mode = True
            section.draw_debug()
        finally:
            win.close()

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-002-C-002", hash="2b2f6")
    def test_mouse_press_hotspot_and_walkable(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        section = _make_scene_section(scene_manager=sm, player=player)
        sm.load_scene(scene_id="scene_primary")

        action_records = []
        section.event_bus.subscribe(
            event_type=HotspotClickedEvent,
            handler=lambda event: action_records.append((event.hotspot.id, event.selected_item_id)),
        )

        # Click on door hotspot (polygon [480..544, 70..190]) -> (x=500, y=100)
        section.on_mouse_press(500, 100, 1, 0)
        assert player.is_moving is True or len(action_records) > 0

        # Click on walkable space without hotspot (x=100, y=50)
        section.on_mouse_press(100, 50, 1, 0)
        assert player.is_moving is True

    def test_key_press_debug_toggle(self):
        import arcade

        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player)

        assert section.debug_mode is False
        section.on_key_press(arcade.key.F3, 0)
        assert section.debug_mode is True
        section.on_key_press(arcade.key.D, 0)
        assert section.debug_mode is False

    def test_toggle_debug_mode_via_event_bus(self):
        from pacframework.core.events import ToggleDebugModeRequestedEvent
        from pacframework.core.events.bus import EventBus

        event_bus = EventBus()
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=50))
        section = _make_scene_section(scene_manager=sm, player=player, event_bus=event_bus)

        assert section.debug_mode is False
        event_bus.publish(event=ToggleDebugModeRequestedEvent())
        assert section.debug_mode is True
        event_bus.publish(event=ToggleDebugModeRequestedEvent())
        assert section.debug_mode is False

    def test_draw_debug_with_entity_hotspots(self):
        import arcade

        win = arcade.Window(width=640, height=360, visible=False)
        try:
            sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
            player = PlayerCharacterEntity(position=Point(x=100, y=50))
            section = _make_scene_section(scene_manager=sm, player=player)
            sm.load_scene(scene_id="scene_primary")
            section.debug_mode = True

            # Render debug with entities present (room_street has old_man and gem_ring hotspots attached to entities)
            section._update_scene_assets()
            section.draw_debug()
        finally:
            win.close()

    def test_draw_background_and_foreground_with_world_bounds(self):
        import arcade

        from pacframework.core.scene.models import WorldBoundsModel

        win = arcade.Window(width=640, height=360, visible=False)
        try:
            sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
            player = PlayerCharacterEntity(position=Point(x=100, y=50))
            section = _make_scene_section(scene_manager=sm, player=player)
            sm.load_scene(scene_id="scene_primary")

            # Set explicit world bounds on scene
            if sm.current_scene:
                sm.current_scene.scenery.world_bounds = WorldBoundsModel(width=3840, height=720)

            section._update_scene_assets()
            section.draw_background(screen_width=640, screen_height=360)
            section.draw_foreground(screen_width=640, screen_height=360)
        finally:
            win.close()

    def test_scene_section_reacts_to_scene_changed_event(self):
        from pacframework.core.events import SceneChangedEvent

        bus = EventBus()
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player, event_bus=bus)

        scene = sm.load_scene(scene_id="scene_primary")
        assert section._cached_scene_id is None

        bus.publish(
            event=SceneChangedEvent(
                old_scene_id=None,
                new_scene_id="scene_primary",
                scene=scene,
            )
        )

        assert section._cached_scene_id == "scene_primary"
        assert section._background_texture is not None

    def test_scene_section_polymorphic_renderer_update_and_ensure_entity(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = _make_scene_section(scene_manager=sm, player=player)

        class MockPolymorphicDrawable(BaseDrawable):
            def __init__(self):
                self.updated_time = 0.0
                self.ensured_called = False

            def update(self, *, delta_time: float) -> None:
                self.updated_time += delta_time

            def ensure_entity(self) -> None:
                self.ensured_called = True

            def draw(self) -> None:
                pass

            def get_ground_pivot(self) -> int:
                return 0

        mock_drawable = MockPolymorphicDrawable()
        section._scenery_renderers = [(None, mock_drawable)]

        section.update(delta_time=0.016)
        assert abs(mock_drawable.updated_time - 0.016) < 1e-6

        section._re_register_cached_entities()
        assert mock_drawable.ensured_called is True

    def test_scene_section_forwards_interaction_mode_and_walk_to_on_look(self) -> None:
        """Verify SceneSection forwards interaction_mode and walk_to_on_look to SceneInteractionHandler."""
        from unittest.mock import MagicMock

        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=100, y=100))
        section = SceneSection(
            scene_manager=sm,
            player=player,
            camera_controller=MagicMock(),
            event_bus=EventBus(),
            interaction_mode="single_click",
            walk_to_on_look=True,
        )
        assert section._interaction_handler.interaction_mode == "single_click"
        assert section._interaction_handler.walk_to_on_look is True
