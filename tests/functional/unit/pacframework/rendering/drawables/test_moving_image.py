"""Functional tests for MovingImageDrawable."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import MovingEntity, StaticSceneryEntity
from pacframework.rendering.drawables.moving_image import (
    MovingImageDrawable,
    MovingImageDrawingModel,
)
from pacframework.rendering.drawables.static_image import (
    StaticImageDrawable,
    StaticImageDrawingModel,
)


def test_static_image_drawable_has_static_scenery_entity():
    """Verify StaticImageDrawable instantiates and holds a StaticSceneryEntity."""
    model = StaticImageDrawingModel(
        type="static_img_object",
        image="assets/objects/lantern.png",
        position=PixelPoint(x=110, y=55),
        width=20,
        height=40,
        anchor_offset_y=5,
        elevation=10,
    )
    drawable = StaticImageDrawable(model=model)
    assert isinstance(drawable.entity, StaticSceneryEntity)
    assert drawable.entity.x == 110.0
    assert drawable.entity.y == 55.0
    assert drawable.get_ground_pivot() == 55


def test_moving_image_drawable_movement_and_rendering():
    """Verify MovingImageDrawable creates MovingEntity and updates position according to movement controller."""
    model = MovingImageDrawingModel(
        id="cloud_1",
        type="moving_image",
        image="assets/objects/lantern.png",
        width=40,
        height=30,
        speed=50.0,
        anchor_offset_y=10,
        elevation=25,
        movement=PatrolMovementConfig(
            type="patrol",
            waypoints=[PixelPoint(x=100, y=200), PixelPoint(x=300, y=200)],
            mode="loop",
        ),
    )

    drawable = MovingImageDrawable(model=model)
    drawable._ensure_entity()

    assert drawable.entity is not None
    assert isinstance(drawable.entity, MovingEntity)
    assert drawable.entity.x == 100.0
    assert drawable.entity.y == 200.0
    assert drawable.entity.anchor_offset_y == 10.0
    assert drawable.entity.elevation == 25.0
    assert drawable.get_ground_pivot() == 200

    # Advance movement: first tick arrives at spawn waypoint, next updates along patrol path
    drawable.update(delta_time=0.1)
    assert drawable.entity.waypoints == [Point(x=300, y=200)]
    drawable.update(delta_time=1.0)
    assert drawable.entity.x == 150.0
    assert drawable.entity.y == 200.0

    # Headless draw invocation
    drawable.draw()


def test_moving_image_drawable_draw_with_texture():
    """Verify MovingImageDrawable loads texture and delegates to StaticImageRenderer."""
    from unittest.mock import MagicMock, patch

    model = MovingImageDrawingModel(
        id="cloud_2",
        type="moving_image",
        image="test_cloud.png",
        width=50,
        height=40,
        speed=10.0,
        movement=PatrolMovementConfig(
            type="patrol",
            waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0)],
        ),
    )
    drawable = MovingImageDrawable(model=model)
    drawable._ensure_entity()

    with (
        patch("arcade.load_texture") as mock_load,
        patch("pacframework.rendering.static_image_renderer.StaticImageRenderer.draw_texture") as mock_draw,
    ):
        mock_tex = MagicMock()
        mock_tex.width = 50
        mock_tex.height = 40
        mock_load.return_value = mock_tex
        drawable.draw()
        mock_load.assert_called_once_with("test_cloud.png")
        mock_draw.assert_called_once()


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-004", hash="7ab3b")
def test_moving_image_object_id_validation_and_delegation(tmp_path: Path) -> None:
    """Verify MovingImageDrawingModel enforces manifest/object_id pairing and delegates texture loading."""
    patrol = PatrolMovementConfig(type="patrol", waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0)])
    model = MovingImageDrawingModel(
        id="floating_barrel",
        type="moving_image",
        image="assets/objects/shop.yaml",
        object_id="barrel",
        movement=patrol,
    )
    assert model.object_id == "barrel"

    with pytest.raises(ValidationError):
        MovingImageDrawingModel(type="moving_image", image="assets/objects/shop.yaml", movement=patrol)

    with pytest.raises(ValidationError):
        MovingImageDrawingModel(
            type="moving_image",
            image="assets/objects/cloud.png",
            object_id="barrel",
            movement=patrol,
        )

    scene_mgr = SimpleNamespace(
        assets_path=tmp_path / "assets",
        current_scene_bundle_dir=None,
        register_entity=MagicMock(),
        current_scene=None,
    )
    drawable = MovingImageDrawable(model=model, scene_manager=scene_mgr)  # type: ignore[arg-type]
    mock_tex = MagicMock()
    mock_tex.width = 32
    mock_tex.height = 32
    with (
        patch("pacframework.rendering.drawables.moving_image.load_static_image_texture", return_value=mock_tex) as m_ld,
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
def test_moving_image_model_flip_defaults_and_delegation(tmp_path: Path) -> None:
    """Verify MovingImageDrawingModel flip_x/flip_y defaults and delegation to load_static_image_texture."""
    patrol = PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0)])
    default_model = MovingImageDrawingModel(type="moving_image", image="assets/objects/cloud.png", movement=patrol)
    assert default_model.is_flipped_x is False
    assert default_model.is_flipped_y is False

    flipped_model = MovingImageDrawingModel(
        id="flipped_cloud",
        type="moving_image",
        image="assets/objects/cloud.png",
        flip_x=True,
        flip_y=False,
        movement=patrol,
    )
    scene_mgr = SimpleNamespace(
        assets_path=tmp_path / "assets",
        current_scene_bundle_dir=None,
        register_entity=MagicMock(),
        current_scene=None,
    )
    drawable = MovingImageDrawable(model=flipped_model, scene_manager=scene_mgr)  # type: ignore[arg-type]
    mock_tex = MagicMock()
    mock_tex.width = 32
    mock_tex.height = 32
    with (
        patch("pacframework.rendering.drawables.moving_image.load_static_image_texture", return_value=mock_tex) as m_ld,
        patch("pacframework.rendering.static_image_renderer.StaticImageRenderer.draw_texture") as m_draw,
    ):
        drawable.draw()
        m_ld.assert_called_once_with(
            image="assets/objects/cloud.png",
            object_id=None,
            assets_path=tmp_path / "assets",
            scene_bundle_dir=None,
            flip_x=True,
            flip_y=False,
        )
        m_draw.assert_called_once()
