"""Unit tests for ProjectRootContext."""

from pathlib import Path

import pytest

from pacframework.editor.state.project_context import ProjectRootContext


@pytest.fixture
def temp_project(tmp_path: Path) -> Path:
    """Fixture creating a temporary mock game project."""
    project_dir = tmp_path / "my_game"
    project_dir.mkdir()

    assets_dir = project_dir / "assets"
    assets_dir.mkdir()

    config_dir = assets_dir / "config"
    config_dir.mkdir()

    scenes_dir = assets_dir / "data" / "scenes"
    scenes_dir.mkdir(parents=True)

    # Create dummy config
    config_file = config_dir / "game_config.yaml"
    config_file.write_text("assets:\n  assets_dir: assets\ngameplay:\n  starting_scene: room_one\n")

    # Create dummy scenes
    (scenes_dir / "room_one.yaml").write_text("id: room_one\n")
    (scenes_dir / "room_two.json").write_text('{"id": "room_two"}\n')

    # Create dummy items
    items_file = assets_dir / "data" / "items.json"
    items_file.write_text("{}")

    return project_dir


def test_detect_project_root_from_scene_file(temp_project: Path) -> None:
    scene_file = temp_project / "assets" / "data" / "scenes" / "room_one.yaml"
    detected = ProjectRootContext.detect_project_root(search_start=scene_file)
    assert detected.resolve() == temp_project.resolve()


def test_from_path_resolves_config_and_scenes(temp_project: Path) -> None:
    ctx = ProjectRootContext.from_path(path=temp_project)
    assert ctx.root_path.resolve() == temp_project.resolve()
    assert ctx.game_config is not None
    assert ctx.game_config.gameplay.starting_scene == "room_one"
    assert ctx.assets_dir.resolve() == (temp_project / "assets").resolve()
    assert ctx.scenes_dir.resolve() == (temp_project / "assets" / "data" / "scenes").resolve()
    assert ctx.items_path is not None
    assert ctx.items_path.name == "items.json"


def test_discover_scenes(temp_project: Path) -> None:
    ctx = ProjectRootContext.from_path(path=temp_project)
    scenes = ctx.discover_scenes()
    scene_ids = [s[0] for s in scenes]
    assert "room_one" in scene_ids
    assert "room_two" in scene_ids


def test_from_path_fallback_without_config(tmp_path: Path) -> None:
    empty_dir = tmp_path / "empty_dir"
    empty_dir.mkdir()
    ctx = ProjectRootContext.from_path(path=empty_dir)
    assert ctx.root_path.resolve() == empty_dir.resolve()
    assert ctx.game_config is None
    assert ctx.discover_scenes() == []
