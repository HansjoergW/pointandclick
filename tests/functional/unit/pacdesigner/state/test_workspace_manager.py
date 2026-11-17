"""Unit tests for pacdesigner workspace configuration and manager."""

from pathlib import Path

import pytest

from pacdesigner.state.workspace_manager import WorkspaceManager
from pacdesigner.state.workspace_models import (
    PaneVisibilityModel,
    WindowStateModel,
    WorkspaceConfigModel,
)


@pytest.fixture
def temp_project_root(tmp_path: Path) -> Path:
    """Provide a temporary directory simulating project root."""
    return tmp_path


@pytest.mark.spec("F-DSN-PROJECT-IO-004-C-001", "F-DSN-PROJECT-IO-004-C-002")
def test_workspace_models_roundtrip() -> None:
    """Test serialization and deserialization of workspace models."""
    window = WindowStateModel(is_maximized=True, geometry_b64="ABCDEF==", splitter_sizes=[200, 600, 200])
    panes = PaneVisibilityModel(hierarchy_visible=False, inspector_visible=True, game_pane_visible=False)
    config = WorkspaceConfigModel(
        version=1,
        last_opened_scene="scenes/room1.yaml",
        recent_scenes=["scenes/room1.yaml", "scenes/room2.yaml"],
        window=window,
        panes=panes,
    )

    data = config.to_dict()
    assert data["last_opened_scene"] == "scenes/room1.yaml"
    assert data["window"]["is_maximized"] is True
    assert data["panes"]["hierarchy_visible"] is False

    restored = WorkspaceConfigModel.from_dict(data=data)
    assert restored.version == 1
    assert restored.last_opened_scene == "scenes/room1.yaml"
    assert restored.recent_scenes == ["scenes/room1.yaml", "scenes/room2.yaml"]
    assert restored.window.is_maximized is True
    assert restored.window.geometry_b64 == "ABCDEF=="
    assert restored.window.splitter_sizes == [200, 600, 200]
    assert restored.panes.hierarchy_visible is False
    assert restored.panes.game_pane_visible is False
    assert restored.panes.inspector_visible is True


def test_workspace_manager_lifecycle(temp_project_root: Path) -> None:
    """Test WorkspaceManager file creation, gitignore creation, save and load."""
    wm = WorkspaceManager(project_root=temp_project_root)
    assert not wm.pac_dir.exists()

    config = wm.load_config()
    assert config.version == 1
    assert config.last_opened_scene is None
    assert wm.pac_dir.exists()
    assert (wm.pac_dir / ".gitignore").exists()
    assert "staging/" in (wm.pac_dir / ".gitignore").read_text(encoding="utf-8")

    # Record scenes and update window
    wm.record_opened_scene(scene_path="scenes/alpha.yaml")
    wm.record_opened_scene(scene_path="scenes/beta.yaml")
    wm.config.window.is_maximized = True
    wm.save_config()

    # Create new manager instance reading from same project root
    wm2 = WorkspaceManager(project_root=temp_project_root)
    loaded = wm2.load_config()
    assert loaded.last_opened_scene == "scenes/beta.yaml"
    assert loaded.recent_scenes == ["scenes/beta.yaml", "scenes/alpha.yaml"]
    assert loaded.window.is_maximized is True


def test_workspace_manager_corrupted_file(temp_project_root: Path) -> None:
    """Test graceful fallback when workspace.json is invalid JSON."""
    wm = WorkspaceManager(project_root=temp_project_root)
    wm.ensure_pac_dir()
    wm.workspace_file.write_text("{corrupt: true", encoding="utf-8")

    loaded = wm.load_config()
    assert loaded.version == 1
    assert loaded.last_opened_scene is None
