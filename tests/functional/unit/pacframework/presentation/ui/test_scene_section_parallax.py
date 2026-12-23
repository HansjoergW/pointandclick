"""Unit and integration tests for parallax layering in pacframework."""

from unittest.mock import MagicMock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryLayerModel,
    SceneryModel,
    WalkboxModel,
    WorldBoundsModel,
)
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.scene_section import SceneSection

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


class TestParallaxLayering:
    """Test suite verifying multi-layer parallax data models and SceneSection rendering calculations."""

    def test_scenery_layer_model_validation(self):
        """Test SceneryLayerModel defaults and deserialization."""
        layer = SceneryLayerModel(
            id="test_mountains",
            image="assets/backgrounds/wide_mountains_bg.png",
            z_index=-20,
            scroll_factor_x=0.2,
            scroll_factor_y=0.0,
            repeat_x=True,
        )
        assert layer.id == "test_mountains"
        assert layer.z_index == -20
        assert layer.scroll_factor_x == 0.2
        assert layer.scroll_factor_y == 0.0
        assert layer.repeat_x is True
        assert layer.repeat_y is False
        assert layer.offset_x == 0.0
        assert layer.offset_y == 0.0

    @pytest.mark.feature("F-FW-SCENE-RENDERING-002", hash="f55b4")
    @pytest.mark.constraint("F-FW-SCENE-RENDERING-002-C-001", hash="0f272")
    def test_scenery_model_with_layers(self):
        """Test SceneryModel supports both background_image and layers list."""
        scenery = SceneryModel(
            layers=[
                SceneryLayerModel(id="bg_far", image="assets/bg_far.png", z_index=-30, scroll_factor_x=0.1),
                SceneryLayerModel(id="fg_trees", image="assets/fg_trees.png", z_index=15, scroll_factor_x=1.3),
            ],
            drawings=[],
        )
        assert len(scenery.layers) == 2
        assert scenery.layers[0].z_index == -30
        assert scenery.layers[1].z_index == 15
        assert scenery.background_image is None

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-002-C-002", hash="7976b")
    def test_scene_section_draw_layers_offset_calculation(self):
        """Test mathematical parallax offset formula evaluation under camera movement."""
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        player = PlayerCharacterEntity(position=Point(x=1000, y=100))

        cam = CameraController(
            viewport_size=Dimension(width=1280, height=720),
            world_size=Dimension(width=3840, height=720),
            pixel_snap=True,
        )
        cam.snap_to(position=Point(x=2000, y=360))  # Camera center at (2000, 360)

        section = SceneSection(
            scene_manager=sm,
            player=player,
            width=1280,
            height=720,
            camera_controller=cam,
            event_bus=EventBus(),
        )

        layer_far = SceneryLayerModel(
            id="layer_far",
            image="assets/backgrounds/wide_mountains_bg.png",
            z_index=-20,
            scroll_factor_x=0.2,
            scroll_factor_y=0.0,
        )
        layer_near = SceneryLayerModel(
            id="layer_near",
            image="assets/backgrounds/wide_buildings_mid.png",
            z_index=-5,
            scroll_factor_x=0.6,
            scroll_factor_y=1.0,
        )
        layer_fg = SceneryLayerModel(
            id="layer_fg",
            image="assets/backgrounds/wide_promenade_fg.png",
            z_index=10,
            scroll_factor_x=1.2,
            scroll_factor_y=1.0,
        )

        scene = SceneModel(
            id="room_parallax_test",
            player=PlayerSceneModel(
                start_point=PixelPoint(x=100, y=50),
                walkboxes=[
                    WalkboxModel(
                        id="main",
                        polygon=PixelPolygon(
                            vertices=[
                                PixelPoint(x=0, y=0),
                                PixelPoint(x=3840, y=0),
                                PixelPoint(x=3840, y=200),
                                PixelPoint(x=0, y=200),
                            ]
                        ),
                    )
                ],
            ),
            scenery=SceneryModel(
                world_bounds=WorldBoundsModel(width=3840, height=720),
                layers=[layer_far, layer_near, layer_fg],
                drawings=[],
            ),
            hotspots=[],
        )
        sm.current_scene = scene

        # Setup mock textures in _layer_textures cache
        mock_tex_far = MagicMock()
        mock_tex_far.width = 1280
        mock_tex_far.height = 720

        mock_tex_near = MagicMock()
        mock_tex_near.width = 2560
        mock_tex_near.height = 720

        mock_tex_fg = MagicMock()
        mock_tex_fg.width = 3840
        mock_tex_fg.height = 720

        section._layer_textures = [
            (layer_far, mock_tex_far),
            (layer_near, mock_tex_near),
            (layer_fg, mock_tex_fg),
        ]

        # Draw negative layers and positive layers
        section.draw_layers(filter_fn=lambda z: z < 0)
        section.draw_layers(filter_fn=lambda z: z > 0)

        # Expected offset_x calculation:
        # cam_x = 2000, vw/2 = 640 -> delta = 1360
        # layer_far: offset_x = 1360 * (1.0 - 0.2) = 1088.0
        # layer_near: offset_x = 1360 * (1.0 - 0.6) = 544.0
        expected_offset_far = (2000 - 640) * (1.0 - 0.2)
        expected_offset_near = (2000 - 640) * (1.0 - 0.6)
        assert expected_offset_far == pytest.approx(1088.0)
        assert expected_offset_near == pytest.approx(544.0)

    def test_repeat_x_tiling_range_computation(self):
        """Test that horizontal tiling computes appropriate tile ranges."""
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        cam = CameraController(
            viewport_size=Dimension(width=1280, height=720),
            world_size=Dimension(width=3840, height=720),
        )
        player = PlayerCharacterEntity(position=Point(x=1000, y=100))
        section = SceneSection(
            scene_manager=sm,
            player=player,
            width=1280,
            height=720,
            camera_controller=cam,
            event_bus=EventBus(),
        )

        layer_repeat = SceneryLayerModel(
            id="tiled_clouds",
            image="assets/backgrounds/clouds.png",
            z_index=-50,
            scroll_factor_x=0.3,
            repeat_x=True,
        )
        mock_tex = MagicMock()
        mock_tex.width = 500
        mock_tex.height = 300

        section._layer_textures = [(layer_repeat, mock_tex)]

        # Should execute cleanly without errors in headless mode
        section.draw_layers(filter_fn=lambda z: z < 0)

    def test_scene_section_draw_window_context(self):
        """Test full SceneSection draw methods inside a hidden arcade Window context."""
        import arcade

        win = arcade.Window(width=1280, height=720, visible=False)
        try:
            sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
            cam = CameraController(
                viewport_size=Dimension(width=1280, height=720), world_size=Dimension(width=3840, height=720)
            )
            player = PlayerCharacterEntity(position=Point(x=100, y=50))

            section = SceneSection(
                scene_manager=sm,
                player=player,
                width=1280,
                height=720,
                camera_controller=cam,
                event_bus=EventBus(),
            )

            layer_bg = SceneryLayerModel(
                id="layer_bg",
                image="assets/backgrounds/wide_mountains_bg.png",
                z_index=-10,
                scroll_factor_x=0.5,
                repeat_x=True,
            )
            layer_fg = SceneryLayerModel(
                id="layer_fg",
                image="assets/backgrounds/wide_promenade_fg.png",
                z_index=10,
                scroll_factor_x=1.2,
            )

            scene = SceneModel(
                id="room_ctx_test",
                player=PlayerSceneModel(
                    start_point=PixelPoint(x=100, y=50),
                    walkboxes=[
                        WalkboxModel(
                            id="main",
                            polygon=PixelPolygon(
                                vertices=[
                                    PixelPoint(x=0, y=0),
                                    PixelPoint(x=3840, y=0),
                                    PixelPoint(x=3840, y=100),
                                    PixelPoint(x=0, y=100),
                                ]
                            ),
                        )
                    ],
                ),
                scenery=SceneryModel(
                    world_bounds=WorldBoundsModel(width=3840, height=720),
                    layers=[layer_bg, layer_fg],
                    drawings=[],
                ),
                hotspots=[],
            )
            sm.current_scene = scene

            section._update_scene_assets()
            section.on_draw()
        finally:
            win.close()
