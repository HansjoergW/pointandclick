"""Unit tests for pacdesigner scene settings models and SceneSettingsManager."""

from pathlib import Path

import pytest

from pacdesigner.state.scene_settings_manager import SceneSettingsManager
from pacdesigner.state.workspace_models import (
    CameraConfigModel,
    GuidesConfigModel,
    SceneEditorConfigModel,
)


@pytest.fixture
def temp_project_root(tmp_path: Path) -> Path:
    """Provide a temporary directory simulating project root."""
    return tmp_path


@pytest.mark.spec("F-DSN-PROJECT-IO-005-C-001")
def test_scene_settings_models_roundtrip() -> None:
    """Test serialization and deserialization of SceneEditorConfigModel."""
    cam = CameraConfigModel(center_x=120.5, center_y=450.0, zoom=1.75)
    guides = GuidesConfigModel(
        background_visible=True,
        foreground_visible=True,
        walkbox_visible=False,
        hotspots_visible=True,
        drawings_visible=False,
        perspective_lines_visible=False,
        exits_visible=True,
        grid_visible=True,
        grid_spacing=64,
        snap_to_grid=True,
    )
    config = SceneEditorConfigModel(
        scene_id="mansion_hall",
        version=1,
        camera=cam,
        guides=guides,
    )

    data = config.to_dict()
    assert data["scene_id"] == "mansion_hall"
    assert data["camera"]["center_x"] == 120.5
    assert data["camera"]["zoom"] == 1.75
    assert data["guides"]["grid_spacing"] == 64
    assert data["guides"]["snap_to_grid"] is True

    restored = SceneEditorConfigModel.from_dict(data=data, scene_id="mansion_hall")
    assert restored.scene_id == "mansion_hall"
    assert restored.camera.center_x == 120.5
    assert restored.camera.center_y == 450.0
    assert restored.camera.zoom == 1.75
    assert restored.guides.background_visible is True
    assert restored.guides.foreground_visible is True
    assert restored.guides.walkbox_visible is False
    assert restored.guides.grid_spacing == 64
    assert restored.guides.snap_to_grid is True


def test_scene_settings_manager_lifecycle(temp_project_root: Path) -> None:
    """Test SceneSettingsManager saving, updating, and loading scene configs."""
    sm = SceneSettingsManager(project_root=temp_project_root)
    assert not sm.scenes_dir.exists()

    # Load non-existent config returns default
    default_cfg = sm.load_scene_config(scene_id="scene_01")
    assert default_cfg.scene_id == "scene_01"
    assert default_cfg.camera.zoom == 1.0
    assert default_cfg.guides.grid_spacing == 32

    # Update and save
    new_cam = CameraConfigModel(center_x=300.0, center_y=200.0, zoom=2.0)
    new_guides = GuidesConfigModel(grid_visible=True, grid_spacing=16, snap_to_grid=True)
    sm.update_and_save(scene_id="scene_01", camera=new_cam, guides=new_guides)

    assert sm.scenes_dir.exists()
    assert (sm.scenes_dir / "scene_01.json").is_file()

    # Read back with fresh manager instance
    sm2 = SceneSettingsManager(project_root=temp_project_root)
    loaded = sm2.load_scene_config(scene_id="scene_01")
    assert loaded.camera.center_x == 300.0
    assert loaded.camera.zoom == 2.0
    assert loaded.guides.grid_visible is True
    assert loaded.guides.grid_spacing == 16
    assert loaded.guides.snap_to_grid is True


def test_scene_settings_manager_corrupted_file(temp_project_root: Path) -> None:
    """Test graceful fallback when scene config is corrupted."""
    sm = SceneSettingsManager(project_root=temp_project_root)
    sm.ensure_scenes_dir()
    corrupt_file = sm.get_scene_config_path(scene_id="broken_scene")
    corrupt_file.write_text("NOT_JSON", encoding="utf-8")

    loaded = sm.load_scene_config(scene_id="broken_scene")
    assert loaded.scene_id == "broken_scene"
    assert loaded.camera.zoom == 1.0
