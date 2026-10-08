"""Unit tests for pacdesigner SubprocessPreviewRunner."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.subprocess_runner import SubprocessPreviewRunner


@pytest.fixture
def runner(qtbot) -> SubprocessPreviewRunner:
    """Fixture providing an initialized SubprocessPreviewRunner."""
    inst = SubprocessPreviewRunner()
    return inst


def test_runner_initial_state(runner: SubprocessPreviewRunner) -> None:
    """Test initial state of preview runner."""
    assert not runner.is_running


@patch("pacdesigner.preview.subprocess_runner.PreviewStateBuilder.write_state_file")
@patch("pacdesigner.preview.subprocess_runner.QProcess.start")
def test_runner_launch_emits_started(
    mock_start: MagicMock,
    mock_write_state: MagicMock,
    runner: SubprocessPreviewRunner,
    tmp_path: Path,
    qtbot,
) -> None:
    """Test launching preview initiates QProcess and emits started signal."""
    config = PreviewConfigModel(scene_id="scene_main")

    with qtbot.waitSignal(runner.started, timeout=1000):
        launched = runner.launch(project_root=tmp_path, config=config)

    assert launched is True
    mock_start.assert_called_once()
    mock_write_state.assert_called_once()


def test_runner_stop_without_running(runner: SubprocessPreviewRunner) -> None:
    """Test calling stop when not running does not raise error."""
    runner.stop()
    assert not runner.is_running
