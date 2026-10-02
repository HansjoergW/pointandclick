"""Unit tests for pacframework.editor.state.yaml_serializer."""

from pathlib import Path

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import SceneModel
from pacframework.editor.state.yaml_serializer import FlowSequence, YAMLSerializer


def test_create_empty_scene() -> None:
    """Verifies that create_empty_scene creates a valid baseline SceneModel."""
    scene = YAMLSerializer.create_empty_scene(scene_id="test_new_scene")
    assert isinstance(scene, SceneModel)
    assert scene.id == "test_new_scene"
    assert len(scene.player.walkbox.vertices) == 4
    assert scene.player.start_point is not None
    assert scene.scenery.background_image == "assets/backgrounds/placeholder.png"


def test_load_existing_scene_file(tmp_path: Path) -> None:
    """Verifies loading a scene YAML file."""
    yaml_content = """
id: room_test
player:
  start_point: [100, 50]
  walkbox:
  - [10, 20]
  - [200, 20]
  - [200, 80]
  - [10, 80]
  initial_action: wait
scenery:
  background_image: assets/bg.png
hotspots: []
"""
    file_path = tmp_path / "room_test.yaml"
    file_path.write_text(yaml_content, encoding="utf-8")

    scene = YAMLSerializer.load_scene(path=file_path)
    assert scene.id == "room_test"
    assert scene.player.start_point == Point(x=100, y=50)
    assert len(scene.player.walkbox.vertices) == 4


def test_save_scene_formats_flow_coordinates(tmp_path: Path) -> None:
    """Verifies that save_scene outputs compact flow coordinates [x, y] and no nested blocks."""
    scene = YAMLSerializer.create_empty_scene(scene_id="save_test")
    out_file = tmp_path / "saved_scene.yaml"

    YAMLSerializer.save_scene(scene=scene, target_path=out_file)
    assert out_file.is_file()

    content = out_file.read_text(encoding="utf-8")
    # Verify flow formatting exists
    assert "[100, 50]" in content or "[100.0, 50.0]" in content
    # Verify forbidden nested block coordinate pattern is not present
    lines = content.splitlines()
    for line in lines:
        stripped = line.strip()
        assert not stripped.startswith("- -"), f"Forbidden nested block sequence found: '{line}'"

    # Verify reloading produces an identical valid model
    reloaded = YAMLSerializer.load_scene(path=out_file)
    assert reloaded.id == "save_test"
    assert len(reloaded.player.walkbox.vertices) == 4


def test_scene_to_dict_wraps_coordinates() -> None:
    """Verifies that _transform_coordinates_to_flow wraps point lists into FlowSequence."""
    scene = YAMLSerializer.create_empty_scene(scene_id="flow_test")
    payload = YAMLSerializer.scene_to_dict(scene=scene)

    assert isinstance(payload["player"]["start_point"], FlowSequence)
    assert payload["player"]["start_point"] == [400, 100]

    walkbox = payload["player"]["walkbox"]
    assert isinstance(walkbox, list)
    for vertex in walkbox:
        assert isinstance(vertex, FlowSequence)
