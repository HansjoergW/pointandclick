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


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-001-C-001", "F-DSN-PREVIEW-RUNNER-001-C-002")
def test_runner_initial_state(runner: SubprocessPreviewRunner) -> None:
    """Test initial state of preview runner."""
    assert not runner.is_running


@pytest.mark.feature("F-DSN-PREVIEW-RUNNER-001", hash="7fc96")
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


@patch("pacdesigner.preview.subprocess_runner.PreviewStateBuilder.write_state_file")
@patch("pacdesigner.preview.subprocess_runner.QProcess.start")
def test_runner_launch_with_scene_file_arg(
    mock_start: MagicMock,
    mock_write_state: MagicMock,
    runner: SubprocessPreviewRunner,
    tmp_path: Path,
    qtbot,
) -> None:
    """Test launching preview includes --scene-file argument when staged path is configured."""
    staged_path = str(tmp_path / "staged.yaml")
    config = PreviewConfigModel(scene_id="scene_main", scene_file_path=staged_path)

    with qtbot.waitSignal(runner.started, timeout=1000):
        launched = runner.launch(project_root=tmp_path, config=config)

    assert launched is True
    mock_start.assert_called_once()
    call_args = mock_start.call_args[0]
    args_list = call_args[1]
    assert "--scene-file" in args_list
    assert str(Path(staged_path).resolve()) in args_list


def test_runner_stop_without_running(runner: SubprocessPreviewRunner) -> None:
    """Test calling stop when not running does not raise error."""
    runner.stop()
    assert not runner.is_running


def test_runner_slots_and_signals(runner: SubprocessPreviewRunner, qtbot) -> None:
    """Test output, finished, and error handlers emit corresponding signals."""
    mock_process = MagicMock()
    mock_process.readAllStandardOutput.return_value.data.return_value = b"Hello from preview"
    runner._process = mock_process

    with qtbot.waitSignal(runner.output_received, timeout=1000) as blocker:
        runner._on_ready_read()
    assert blocker.args == ["Hello from preview"]

    with qtbot.waitSignal(runner.finished, timeout=1000) as blocker:
        runner._on_finished(exit_code=0)
    assert blocker.args == [0]

    with qtbot.waitSignal(runner.error_occurred, timeout=1000) as blocker:
        mock_err = MagicMock()
        mock_err.name = "FailedToStart"
        runner._on_error(error=mock_err)
    assert "FailedToStart" in blocker.args[0]


def test_runner_stop_when_running(runner: SubprocessPreviewRunner) -> None:
    """Test calling stop on a running process terminates and kills if needed."""
    mock_process = MagicMock()
    mock_process.state.return_value = MagicMock()
    mock_process.waitForFinished.side_effect = [False, True]
    runner._process = mock_process

    with patch.object(SubprocessPreviewRunner, "is_running", new=True):
        runner.stop()
        mock_process.terminate.assert_called_once()
        mock_process.kill.assert_called_once()


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-003", "F-DSN-PREVIEW-RUNNER-003-C-001")
def test_runner_launch_with_disable_menu(runner: SubprocessPreviewRunner, tmp_path: Path) -> None:
    """Test launching preview passes --disable-menu when disable_menu is True."""
    config = PreviewConfigModel(
        scene_id="test_scene",
        scene_file_path=str(tmp_path / "test_scene.yaml"),
        disable_menu=True,
    )
    with patch("pacdesigner.preview.subprocess_runner.QProcess") as mock_qprocess_cls:
        mock_proc = mock_qprocess_cls.return_value
        mock_proc.state.return_value = 0
        runner.launch(config=config, project_root=tmp_path)
        mock_proc.start.assert_called_once()
        args = mock_proc.start.call_args[0][1]
        assert "--disable-menu" in args


@patch("pacdesigner.preview.subprocess_runner.PreviewStateBuilder.write_state_file")
@patch("pacdesigner.preview.subprocess_runner.QProcess.start")
def test_runner_launch_forwards_default_spawn(
    mock_start: MagicMock,
    mock_write_state: MagicMock,
    runner: SubprocessPreviewRunner,
    tmp_path: Path,
    qtbot,
) -> None:
    """Reproduce TASK-333: launch forwards default_spawn to PreviewStateBuilder.write_state_file."""
    config = PreviewConfigModel(scene_id="jungle_trail")

    with qtbot.waitSignal(runner.started, timeout=1000):
        launched = runner.launch(
            project_root=tmp_path,
            config=config,
            default_spawn=(187.0, 45.0),
        )

    assert launched is True
    mock_start.assert_called_once()
    mock_write_state.assert_called_once()
    assert mock_write_state.call_args.kwargs["default_spawn"] == (187.0, 45.0)
