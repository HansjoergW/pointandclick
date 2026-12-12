"""Unit tests for ParallaxSceneryRenderer."""

from unittest.mock import MagicMock, patch

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryLayerModel,
    SceneryModel,
    WorldBoundsModel,
)
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.rendering.parallax_scenery_renderer import ParallaxSceneryRenderer

ASSETS_PATH = SUPPORT_RESOURCES_DIR


def _make_dummy_scene(
    *, layers: list[SceneryLayerModel] | None = None, world_bounds: WorldBoundsModel | None = None
) -> SceneModel:
    return SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=50),
            walkbox=PixelPolygon(
                vertices=[
                    PixelPoint(x=0, y=0),
                    PixelPoint(x=500, y=0),
                    PixelPoint(x=500, y=200),
                    PixelPoint(x=0, y=200),
                ]
            ),
            initial_action="wait",
        ),
        scenery=SceneryModel(
            background_image="backgrounds/bg_scene_primary.png",
            foreground_image="backgrounds/fg_scene_primary.png",
            layers=layers or [],
            world_bounds=world_bounds,
        ),
        hotspots=[],
    )


class TestParallaxSceneryRenderer:
    """Unit tests verifying ParallaxSceneryRenderer behavior and contract."""

    def test_resolve_texture_existing_and_missing(self) -> None:
        renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
        assert renderer.resolve_texture(rel_path=None) is None
        assert renderer.resolve_texture(rel_path="non_existing_file_xyz.png") is None

        tex = renderer.resolve_texture(rel_path="backgrounds/bg_scene_primary.png")
        assert tex is not None

    def test_load_scene_textures_and_clear(self) -> None:
        renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
        scene = _make_dummy_scene(
            layers=[
                SceneryLayerModel(
                    id="layer_bg_1",
                    image="backgrounds/bg_scene_primary.png",
                    z_index=-1,
                    scroll_factor_x=0.5,
                    scroll_factor_y=0.5,
                )
            ]
        )

        renderer.load_scene_textures(scene=scene)
        assert renderer.background_texture is not None
        assert renderer.foreground_texture is not None
        assert len(renderer.layer_textures) == 1

        renderer.clear()
        assert renderer.background_texture is None
        assert renderer.foreground_texture is None
        assert len(renderer.layer_textures) == 0

    def test_draw_background_and_foreground(self) -> None:
        renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
        scene = _make_dummy_scene(world_bounds=WorldBoundsModel(width=1600, height=900))
        renderer.load_scene_textures(scene=scene)

        # Headless drawing calls must not crash even without window context
        renderer.draw_background(scene=scene, screen_width=800, screen_height=600)
        renderer.draw_foreground(scene=scene, screen_width=800, screen_height=600)

    def test_draw_layers_with_filter_and_mock_window(self) -> None:
        win = arcade.Window(width=800, height=600, visible=False)
        try:
            cam = CameraController(
                viewport_size=Dimension(width=800, height=600),
                world_size=Dimension(width=1600, height=1200),
            )
            cam.snap_to(position=Point(x=400, y=300))

            renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
            scene = _make_dummy_scene(
                layers=[
                    SceneryLayerModel(
                        id="layer_deep_bg",
                        image="backgrounds/bg_scene_primary.png",
                        z_index=-5,
                        scroll_factor_x=0.2,
                        scroll_factor_y=0.2,
                        repeat_x=True,
                    ),
                    SceneryLayerModel(
                        id="layer_fg_overlay",
                        image="backgrounds/bg_scene_primary.png",
                        z_index=10,
                        scroll_factor_x=1.0,
                        scroll_factor_y=1.0,
                    ),
                ]
            )
            renderer.load_scene_textures(scene=scene)

            # Draw negative layers
            renderer.draw_layers(
                scene=scene,
                camera_controller=cam,
                filter_fn=lambda z: z < 0,
                viewport_width=800,
                viewport_height=600,
            )

            # Draw positive layers
            renderer.draw_layers(
                scene=scene,
                camera_controller=cam,
                filter_fn=lambda z: z > 0,
                viewport_width=800,
                viewport_height=600,
            )
        finally:
            win.close()

    def test_draw_layers_scales_non_repeating_layer_proportionally_to_world_bounds_height(self) -> None:
        """Non-repeating parallax layers scale proportionally to world_bounds.height."""
        cam = CameraController(
            viewport_size=Dimension(width=640, height=360),
            world_size=Dimension(width=1920, height=360),
        )
        cam.snap_to(position=Point(x=320, y=180))

        layer_mid = SceneryLayerModel(
            id="layer_buildings_mid",
            image="assets/backgrounds/wide_buildings_mid.png",
            z_index=-10,
            scroll_factor_x=0.5,
            scroll_factor_y=0.0,
            repeat_x=False,
        )
        scene = _make_dummy_scene(
            layers=[layer_mid],
            world_bounds=WorldBoundsModel(width=1920, height=360),
        )
        renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
        mock_tex = MagicMock()
        mock_tex.width = 2560
        mock_tex.height = 720
        renderer.layer_textures = [(layer_mid, mock_tex)]

        with patch("arcade.draw_texture_rect") as mock_draw:
            renderer.draw_layers(
                scene=scene,
                camera_controller=cam,
                filter_fn=lambda z: z < 0,
                viewport_width=640.0,
                viewport_height=360.0,
            )

        assert mock_draw.call_count == 1
        drawn_rect = mock_draw.call_args.args[1]
        assert drawn_rect.width == pytest.approx(1280.0)
        assert drawn_rect.height == pytest.approx(360.0)

    def test_draw_layers_scales_repeating_layer_proportionally_to_world_bounds_height(self) -> None:
        """Repeating parallax layers scale proportionally to world_bounds.height and tile by scaled width."""
        cam = CameraController(
            viewport_size=Dimension(width=640, height=360),
            world_size=Dimension(width=1920, height=360),
        )
        cam.snap_to(position=Point(x=320, y=180))

        layer_far = SceneryLayerModel(
            id="layer_mountains_far",
            image="assets/backgrounds/wide_mountains_bg.png",
            z_index=-20,
            scroll_factor_x=0.2,
            scroll_factor_y=0.0,
            repeat_x=True,
        )
        scene = _make_dummy_scene(
            layers=[layer_far],
            world_bounds=WorldBoundsModel(width=1920, height=360),
        )
        renderer = ParallaxSceneryRenderer(assets_path=ASSETS_PATH)
        mock_tex = MagicMock()
        mock_tex.width = 1280
        mock_tex.height = 720
        renderer.layer_textures = [(layer_far, mock_tex)]

        with patch("arcade.draw_texture_rect") as mock_draw:
            renderer.draw_layers(
                scene=scene,
                camera_controller=cam,
                filter_fn=lambda z: z < 0,
                viewport_width=640.0,
                viewport_height=360.0,
            )

        assert mock_draw.call_count >= 1
        for call in mock_draw.call_args_list:
            drawn_rect = call.args[1]
            assert drawn_rect.width == pytest.approx(640.0)
            assert drawn_rect.height == pytest.approx(360.0)
