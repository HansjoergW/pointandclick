"""Unit tests for StagingManager."""

from pathlib import Path

import pytest

from pacdesigner.state.scene_io import SceneIO
from pacdesigner.state.staging_manager import StagingManager


@pytest.fixture
def temp_project_root(tmp_path: Path) -> Path:
    """Provide a temporary directory simulating project root."""
    return tmp_path


def test_staging_manager_paths_and_dirs(temp_project_root: Path) -> None:
    """Test staging directories creation and path formatting."""
    sm = StagingManager(project_root=temp_project_root)
    assert not sm.staging_dir.exists()

    sm.ensure_staging_dirs()
    assert sm.staging_dir.is_dir()
    assert sm.staged_assets_dir.is_dir()

    staged_path = sm.get_staged_scene_path(scene_id="office_room")
    assert staged_path.name == "office_room.staged.yaml"
    assert staged_path.parent == sm.staging_dir


@pytest.mark.spec("F-DSN-PROJECT-IO-006-C-004")
def test_stage_scene_and_clean(temp_project_root: Path) -> None:
    """Test staging an in-memory scene and cleaning up."""
    sm = StagingManager(project_root=temp_project_root)
    scene = SceneIO.create_empty_scene(scene_id="test_scene")

    staged_path = sm.stage_scene(scene=scene)
    assert staged_path.is_file()
    assert "test_scene" in staged_path.read_text(encoding="utf-8")

    # Clean specific scene
    sm.clean_staged_scene(scene_id="test_scene")
    assert not staged_path.exists()


def test_stage_asset_copy_and_clean_all(temp_project_root: Path) -> None:
    """Test copying an asset into staging and cleaning all staging artifacts."""
    sm = StagingManager(project_root=temp_project_root)
    source_asset = temp_project_root / "temp_image.png"
    source_asset.write_bytes(b"PNG_DUMMY_DATA")

    dest = sm.stage_asset_copy(source_path=source_asset, relative_dest_name="sprites/actor.png")
    assert dest.is_file()
    assert dest.read_bytes() == b"PNG_DUMMY_DATA"

    scene = SceneIO.create_empty_scene(scene_id="staged_scene")
    sm.stage_scene(scene=scene)

    # Clean all
    sm.clean_all()
    assert not dest.exists()
    assert not sm.get_staged_scene_path(scene_id="staged_scene").exists()
