"""Tests for SceneDebugRenderer."""

from unittest.mock import MagicMock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.ui.scene_debug_renderer import SceneDebugRenderer

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


class TestSceneDebugRenderer:
    """Test suite for SceneDebugRenderer."""

    def test_draw_debug_without_window_handles_runtime_error(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        renderer = SceneDebugRenderer(scene_manager=sm)
        # Without an active arcade window context, drawing methods should handle or no-op safely
        renderer.draw_debug_walkboxes(walkboxes=[])
        renderer.draw_debug_walkboxes(walkboxes=[Polygon(vertices=[Point(x=0, y=0), Point(x=10, y=10)])])
        renderer.draw_debug(scene=None)

    @pytest.mark.feature("F-FW-UI-HUD-006", hash="38f00")
    @pytest.mark.constraint("F-FW-UI-HUD-006-C-001", hash="498ef")
    def test_draw_debug_with_window_context(self, monkeypatch):
        mock_draw_poly = MagicMock()
        mock_draw_text = MagicMock()
        monkeypatch.setattr("arcade.draw_polygon_outline", mock_draw_poly)
        monkeypatch.setattr("arcade.draw_text", mock_draw_text)

        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        sm.load_scene(scene_id="scene_primary")
        renderer = SceneDebugRenderer(scene_manager=sm)

        # Render scene debug with walkbox, hotspots, obstacles
        renderer.draw_debug(scene=sm.current_scene)
        assert mock_draw_poly.called
