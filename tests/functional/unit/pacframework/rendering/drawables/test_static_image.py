from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from pacframework.core.navigation.geometry import Drawable
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import StaticSceneryEntity
from pacframework.rendering.drawables.static_image import (
    StaticImageDrawable,
    StaticImageDrawingModel,
)


@pytest.mark.feature("F-FW-SCENE-RENDERING-004", hash="20843")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-001", hash="eeb74")
def test_static_image_drawable():
    model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        position=PixelPoint(x=110, y=55),
        width=20,
        height=40,
        anchor_offset_y=5,
    )
    drawable = StaticImageDrawable(model=model)
    assert isinstance(drawable, Drawable)
    assert isinstance(drawable.entity, StaticSceneryEntity)
    assert drawable.entity.x == 110.0
    assert drawable.entity.y == 55.0
    assert drawable.get_ground_pivot() == 55


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-001", hash="2641b")
def test_static_image_drawable_elevation_preserves_ground_pivot_and_shifts_render() -> None:
    """Verify elevation preserves ground pivot at round(position.y) and passes anchor/elevation to renderer."""
    model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        position=PixelPoint(x=120, y=56),
        width=40,
        height=40,
        anchor_offset_y=6,
        elevation=20,
    )
    drawable = StaticImageDrawable(model=model)
    assert drawable.entity.y == pytest.approx(56.0)
    assert drawable.get_ground_pivot() == 56

    fake_texture = MagicMock()
    drawable._texture = fake_texture
    with patch("pacframework.rendering.drawables.static_image.StaticImageRenderer.draw_texture") as mock_draw_texture:
        drawable.draw()
        mock_draw_texture.assert_called_once()
        _, kwargs = mock_draw_texture.call_args
        assert kwargs["position"].x == pytest.approx(120.0)
        assert kwargs["position"].y == pytest.approx(56.0)
        assert kwargs["size"].width == pytest.approx(40.0)
        assert kwargs["size"].height == pytest.approx(40.0)
        assert kwargs["anchor_offset_y"] == pytest.approx(6.0)
        assert kwargs["elevation"] == pytest.approx(20.0)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-004", hash="7ab3b")
def test_static_image_model_object_id_validation_and_delegation(tmp_path: Path) -> None:
    """Verify StaticImageDrawingModel validates manifest/object_id pairing and delegates texture loading."""
    valid_sheet_model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/shop.yaml",
        object_id="barrel",
        position=PixelPoint(x=16, y=0),
        width=32,
        height=32,
    )
    assert valid_sheet_model.object_id == "barrel"

    with pytest.raises(ValidationError):
        StaticImageDrawingModel(type="static_img_object", image="assets/objects/shop.yaml")

    with pytest.raises(ValidationError):
        StaticImageDrawingModel(type="static_img_object", image="assets/objects/shop.yaml", object_id="  ")

    with pytest.raises(ValidationError):
        StaticImageDrawingModel(type="static_img_object", image="assets/objects/lantern.png", object_id="barrel")

    scene_mgr = SimpleNamespace(
        assets_path=tmp_path / "assets",
        current_scene_bundle_dir=None,
        register_entity=MagicMock(),
    )
    drawable = StaticImageDrawable(model=valid_sheet_model, scene_manager=scene_mgr)
    mock_tex = MagicMock()
    with (
        patch("pacframework.rendering.drawables.static_image.load_static_image_texture", return_value=mock_tex) as m_ld,
        patch("pacframework.rendering.static_image_renderer.StaticImageRenderer.draw_texture") as m_draw,
    ):
        drawable.draw()
        m_ld.assert_called_once_with(
            image="assets/objects/shop.yaml",
            object_id="barrel",
            assets_path=tmp_path / "assets",
            scene_bundle_dir=None,
            flip_x=False,
            flip_y=False,
        )
        m_draw.assert_called_once()


@pytest.mark.spec("F-FW-SCENE-RENDERING-004-C-005")
def test_static_image_model_flip_defaults_and_delegation(tmp_path: Path) -> None:
    """Verify StaticImageDrawingModel flip_x/flip_y defaults and delegation to load_static_image_texture."""
    default_model = StaticImageDrawingModel(type="static_img_object", image="assets/objects/lantern.png")
    assert default_model.is_flipped_x is False
    assert default_model.is_flipped_y is False

    flipped_model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        flip_x=True,
        flip_y=True,
        position=PixelPoint(x=26, y=20),
        width=32,
        height=32,
    )
    scene_mgr = SimpleNamespace(
        assets_path=tmp_path / "assets",
        current_scene_bundle_dir=None,
        register_entity=MagicMock(),
    )
    drawable = StaticImageDrawable(model=flipped_model, scene_manager=scene_mgr)
    mock_tex = MagicMock()
    with (
        patch("pacframework.rendering.drawables.static_image.load_static_image_texture", return_value=mock_tex) as m_ld,
        patch("pacframework.rendering.static_image_renderer.StaticImageRenderer.draw_texture") as m_draw,
    ):
        drawable.draw()
        m_ld.assert_called_once_with(
            image="assets/objects/lantern.png",
            object_id=None,
            assets_path=tmp_path / "assets",
            scene_bundle_dir=None,
            flip_x=True,
            flip_y=True,
        )
        m_draw.assert_called_once()
