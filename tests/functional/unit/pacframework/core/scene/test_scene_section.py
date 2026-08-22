from pathlib import Path

from pacframework.core.json.models import PlayerSceneModel, SceneModel, SceneryModel
from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.core.scene.scene_section import SceneSection
from pacframework.rendering.drawables.player import PlayerDrawable
from pacframework.rendering.drawables.static_image import StaticImageDrawable, StaticImageDrawingModel

PROJECT_ROOT = Path(__file__).resolve().parents[6]
SCENES_PATH = PROJECT_ROOT / "assets" / "data" / "scenes"
ASSETS_PATH = PROJECT_ROOT / "assets"


class TestSceneSection:
    """Unit tests for SceneSection."""

    def test_z_order_sorting(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)  # ground_pivot = 100 - 10 = 90
        section = SceneSection(sm, player)

        scene = SceneModel(
            id="mock_street",
            player=PlayerSceneModel(
                start_point=Point(x=100, y=50),
                walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=500, y=0), Point(x=500, y=200), Point(x=0, y=200)]),
                initial_action="wait",
            ),
            scenery=SceneryModel(
                background_image="assets/backgrounds/room_street_bg.png",
                foreground_image=None,
                drawings=[
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=BoundingBox(bottom_left=Point(x=250, y=65), top_right=Point(x=270, y=213)),
                        ground_offset=0,
                    ),
                    StaticImageDrawingModel(
                        type="static_img_object",
                        image="assets/objects/lantern.png",
                        drawbox=BoundingBox(bottom_left=Point(x=500, y=55), top_right=Point(x=520, y=203)),
                        ground_offset=0,
                    ),
                ],
            ),
            hotspots=[],
        )
        sm.current_scene = scene

        custom_drawing = StaticImageDrawingModel(
            type="static_img_object",
            image="assets/objects/lantern.png",
            drawbox=BoundingBox(bottom_left=Point(x=100, y=125), top_right=Point(x=120, y=200)),
            ground_offset=0,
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
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        sm.load_scene("room_street")
        section._update_scene_assets()

        assert section._background_texture is not None
        assert section._foreground_texture is not None

    def test_draw_scene_layers(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        sm.load_scene("room_street")
        section.draw_background(640, 360)
        section.draw_foreground(640, 360)

    def test_debug_mode_toggle(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        assert section.debug_mode is False
        section.debug_mode = True
        assert section.debug_mode is True

    def test_draw_debug(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        player = PlayerCharacterEntity(x=100, y=100)
        section = SceneSection(sm, player)
        sm.load_scene("room_street")
        section.draw_debug()
        section.debug_mode = True
        section.draw_debug()
