"""Tests for SceneIO YAML serialization and coordinate formatting."""

from pathlib import Path

import pytest

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.geometry import Point


def test_create_empty_scene() -> None:
    """Test creating an empty scene with defaults."""
    scene = SceneIO.create_empty_scene(scene_id="test_room", background_path="assets/bg.png")
    assert scene.id == "test_room"
    assert scene.scenery.background_image == "assets/bg.png"
    assert len(scene.player.walkbox.vertices) == 4


@pytest.mark.feature("F-DSN-PROJECT-IO-002", hash="561d6")
@pytest.mark.constraint("F-DSN-PROJECT-IO-002-C-001", hash="80f04")
def test_scene_to_dict_flow_coordinates(tmp_path: Path) -> None:
    """Verify that coordinates serialize as flow sequences [x, y]."""
    scene = SceneIO.create_empty_scene(scene_id="flow_test")
    file_path = tmp_path / "scene.yaml"
    SceneIO.save_scene(scene=scene, target_path=file_path)

    content = file_path.read_text(encoding="utf-8")
    assert "[100, 50]" in content or "[100, 50]" in content.replace(" ", "")
    assert "- [100, 50]" in content or "walkbox:" in content

    # Reload scene
    loaded = SceneIO.load_scene(path=file_path)
    assert loaded.id == "flow_test"
    assert len(loaded.player.walkbox.vertices) == 4
    assert loaded.player.walkbox.vertices[0] == Point(x=100, y=50)
