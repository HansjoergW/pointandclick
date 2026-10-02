"""Unit tests for SceneryLayerRenderer."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import arcade
import pytest

from pacframework.editor.canvas.scenery_renderer import SceneryLayerRenderer
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.editor_context import EditorContext


@pytest.fixture
def mock_context(tmp_path: Path) -> EditorContext:
    """Fixture providing an EditorContext with mocked scene images."""
    scene_file = tmp_path / "scenes" / "test_scene.yaml"
    scene_file.parent.mkdir(parents=True, exist_ok=True)
    scene_file.write_text("id: test_scene\n")

    assets_bg = tmp_path / "assets" / "backgrounds"
    assets_bg.mkdir(parents=True, exist_ok=True)
    bg_file = assets_bg / "bg.png"
    bg_file.write_bytes(b"mock_png")
    fg_file = assets_bg / "fg.png"
    fg_file.write_bytes(b"mock_png")

    context = EditorContext.create_new(scene_id="test_scene", file_path=scene_file)
    context.scene.scenery.background_image = "assets/backgrounds/bg.png"
    context.scene.scenery.foreground_image = "assets/backgrounds/fg.png"
    return context


def test_scenery_layer_renderer_resolution_and_draw(mock_context: EditorContext) -> None:
    """Verifies that SceneryLayerRenderer resolves paths and invokes arcade.draw_texture_rect."""
    mock_tex = MagicMock(spec=arcade.Texture)
    mock_tex.width = 800
    mock_tex.height = 600

    camera = EditorCamera(viewport_width=1280.0, viewport_height=720.0)

    with patch("arcade.load_texture", return_value=mock_tex):
        renderer = SceneryLayerRenderer(context=mock_context)
        assert renderer.background_texture is mock_tex
        assert renderer.foreground_texture is mock_tex

        with patch("arcade.draw_texture_rect") as mock_draw:
            renderer.draw_background(camera=camera)
            assert mock_draw.call_count == 1
            # Default fallback 640x360
            rect_arg = mock_draw.call_args[1]["rect"]
            assert rect_arg.width == 640.0
            assert rect_arg.height == 360.0

            renderer.draw_foreground(camera=camera)
            assert mock_draw.call_count == 2


def test_scenery_layer_renderer_empty_scene() -> None:
    """Verifies renderer behavior when no background or foreground image is specified."""
    context = EditorContext.create_new(scene_id="empty_scene")
    renderer = SceneryLayerRenderer(context=context)
    camera = EditorCamera(viewport_width=1280.0, viewport_height=720.0)

    assert renderer.background_texture is None
    assert renderer.foreground_texture is None

    with patch("arcade.draw_texture_rect") as mock_draw:
        renderer.draw_background(camera=camera)
        renderer.draw_foreground(camera=camera)
        mock_draw.assert_not_called()
