"""End-to-end tests for pacdesigner workspace lifecycle and preview staging."""

from pathlib import Path
from unittest.mock import patch

import pytest

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO


@pytest.fixture
def sample_project(tmp_path: Path) -> tuple[Path, Path]:
    """Create sample game project structure with a scene."""
    scenes_dir = tmp_path / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_file = scenes_dir / "intro.yaml"
    scene = SceneIO.create_empty_scene(scene_id="intro")
    SceneIO.save_scene(scene=scene, target_path=scene_file)
    return tmp_path, scene_file


def test_e2e_workspace_session_and_staging(qtbot, sample_project: tuple[Path, Path]) -> None:
    """Test full E2E flow: project open, edit scene, staging generation, settings persistence."""
    project_root, scene_file = sample_project

    context = DocumentContext()
    context.set_project_root(project_root=project_root)
    context.load_scene(path=scene_file)

    window = MainWindow(context=context)
    qtbot.addWidget(window)

    coord = window.workspace_coordinator
    assert coord.workspace_manager is not None
    assert coord.staging_manager is not None

    # Step 1: Check workspace auto-created
    assert (project_root / ".pac" / "workspace.json").exists()

    # Step 2: Modify scene without saving (dirty state)
    context._set_dirty(is_dirty=True)

    # Step 3: Trigger preview run -> verify staging file is created
    with patch.object(window._preview_coordinator.runner, "launch") as mock_launch:
        window._preview_coordinator.action_run_preview()
        mock_launch.assert_called_once()
        # Verify staged scene was generated in .pac/staging/
        staged_file = project_root / ".pac" / "staging" / "intro.staged.yaml"
        assert staged_file.exists()

    # Step 4: Save scene explicitly -> verify staging file cleaned up
    with patch("PySide6.QtWidgets.QFileDialog.getSaveFileName", return_value=(str(scene_file), "YAML")):
        window.action_save_scene()
        assert not staged_file.exists()

    # Step 5: Test orderly shutdown
    window.close()
    assert (project_root / ".pac" / "scenes" / "intro.json").exists()
