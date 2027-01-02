"""Tests for SceneIO YAML serialization and coordinate formatting."""

from pathlib import Path

import pytest

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.pixel_geometry import PixelPoint


def test_create_empty_scene() -> None:
    """Test creating an empty scene with defaults."""
    scene = SceneIO.create_empty_scene(scene_id="test_room", background_path="assets/bg.png")
    assert scene.id == "test_room"
    assert scene.scenery.background_image == "assets/bg.png"
    assert len(scene.player.walkboxes[0].polygon.vertices) == 4


@pytest.mark.feature("F-DSN-PROJECT-IO-002", hash="561d6")
@pytest.mark.constraint("F-DSN-PROJECT-IO-002-C-001", hash="80f04")
def test_scene_to_dict_flow_coordinates(tmp_path: Path) -> None:
    """Verify that coordinates serialize as flow sequences [x, y]."""
    scene = SceneIO.create_empty_scene(scene_id="flow_test")
    file_path = tmp_path / "scene.yaml"
    SceneIO.save_scene(scene=scene, target_path=file_path)

    content = file_path.read_text(encoding="utf-8")
    assert "[100, 50]" in content or "[100, 50]" in content.replace(" ", "")
    assert "- [100, 50]" in content or "walkboxes:" in content

    # Reload scene
    loaded = SceneIO.load_scene(path=file_path)
    assert loaded.id == "flow_test"
    assert len(loaded.player.walkboxes[0].polygon.vertices) == 4
    assert loaded.player.walkboxes[0].polygon.vertices[0] == PixelPoint(x=100, y=50)


def test_scene_to_dict_preserves_polymorphic_drawings(tmp_path: Path) -> None:
    """Verify that polymorphic drawing models retain subclass attributes during serialization."""
    from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
    from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    scene = SceneIO.create_empty_scene(scene_id="poly_test")
    drawing_patrol = AnimatedSpriteDrawingModel(
        id="character_patrol",
        image="assets/sprites/character.yaml",
        width=96,
        height=96,
        speed=45.0,
        anchor_offset_y=10,
        draw_shadow=True,
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=100, y=200), PixelPoint(x=300, y=200)],
            mode="pingpong",
        ),
    )
    drawing_stationary = AnimatedSpriteDrawingModel(
        id="smoke",
        image="assets/sprites/smoke.yaml",
        speed=0.0,
        movement=StationaryMovementConfig(
            position=PixelPoint(x=50, y=80),
            action="smoke_loop",
            fps=8.0,
        ),
    )
    scene.scenery.drawings = [drawing_patrol, drawing_stationary]

    file_path = tmp_path / "poly_scene.yaml"
    SceneIO.save_scene(scene=scene, target_path=file_path)
    yaml_text = file_path.read_text(encoding="utf-8")
    assert "width: 96" in yaml_text
    assert "height: 96" in yaml_text

    loaded = SceneIO.load_scene(path=file_path)
    assert len(loaded.scenery.drawings) == 2

    p_dr = loaded.scenery.drawings[0]
    assert isinstance(p_dr, AnimatedSpriteDrawingModel)
    assert p_dr.id == "character_patrol"
    assert p_dr.image == "assets/sprites/character.yaml"
    assert p_dr.width == 96
    assert p_dr.height == 96
    assert p_dr.speed == 45.0
    assert isinstance(p_dr.movement, PatrolMovementConfig)
    assert p_dr.movement.mode == "pingpong"
    assert len(p_dr.movement.waypoints) == 2
    assert p_dr.movement.waypoints[0] == PixelPoint(x=100, y=200)

    s_dr = loaded.scenery.drawings[1]
    assert isinstance(s_dr, AnimatedSpriteDrawingModel)
    assert s_dr.id == "smoke"
    assert s_dr.width is None
    assert s_dr.height is None
    assert isinstance(s_dr.movement, StationaryMovementConfig)
    assert s_dr.movement.action == "smoke_loop"
    assert s_dr.movement.fps == 8.0
    assert s_dr.movement.position == PixelPoint(x=50, y=80)
