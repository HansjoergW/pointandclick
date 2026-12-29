"""Subprocess runner managing QProcess lifecycle for scene preview."""

import contextlib
import logging
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, Signal

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.state_builder import PreviewStateBuilder

logger = logging.getLogger(__name__)


class SubprocessPreviewRunner(QObject):
    """Supervises the asynchronous execution lifecycle of engine preview subprocesses."""

    started = Signal()
    finished = Signal(int)  # exit code
    error_occurred = Signal(str)
    output_received = Signal(str)

    def __init__(self, *, parent: QObject | None = None) -> None:
        """Initialize runner.

        Args:
            parent: Optional Qt parent.
        """
        super().__init__(parent)
        self._process: QProcess | None = None
        self._temp_state_file: Path | None = None

    @property
    def is_running(self) -> bool:
        """Whether a preview process is currently executing."""
        return self._process is not None and self._process.state() != QProcess.ProcessState.NotRunning

    def launch(
        self,
        *,
        project_root: Path,
        config: PreviewConfigModel,
        default_spawn: tuple[float, float] = (100.0, 100.0),
    ) -> bool:
        """Launch the engine preview subprocess with injected simulation state.

        Args:
            project_root: Game project root directory.
            config: Preview configuration profile.
            default_spawn: Fallback spawn coordinates (e.g. scene start_point) when
                ``config.spawn_position`` is not explicitly overridden.

        Returns:
            True if process start was initiated, False if already running.
        """
        if self.is_running:
            logger.warning("Preview process is already running. Stop it before launching a new one.")
            return False

        # Serialize state payload to temporary cache file
        cache_dir = project_root / ".pacdesigner"
        self._temp_state_file = cache_dir / f"preview_state_{config.scene_id}.json"
        PreviewStateBuilder.write_state_file(
            config=config,
            destination_path=self._temp_state_file,
            default_spawn=default_spawn,
        )

        process = QProcess(self)
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        process.setWorkingDirectory(str(project_root.resolve()))

        # Command arguments to run CLI preview via python -m paccli
        python_exe = sys.executable
        args = [
            "-m",
            "paccli",
            "preview",
            "--project",
            str(project_root.resolve()),
            "--scene",
            config.scene_id,
            "--state-file",
            str(self._temp_state_file.resolve()),
        ]
        if config.scene_file_path:
            args.extend(["--scene-file", str(Path(config.scene_file_path).resolve())])
        if config.scene_bundle_dir:
            args.extend(["--scene-bundle-dir", str(Path(config.scene_bundle_dir).resolve())])

        if config.isolate_scene:
            args.append("--isolate-scene")
        else:
            args.append("--no-isolate-scene")

        if config.disable_menu:
            args.append("--disable-menu")
        else:
            args.append("--no-disable-menu")

        process.readyReadStandardOutput.connect(self._on_ready_read)
        process.finished.connect(lambda code, status: self._on_finished(exit_code=code, exit_status=status))
        process.errorOccurred.connect(lambda err: self._on_error(error=err))

        self._process = process
        logger.info("Starting preview process: %s %s", python_exe, " ".join(args))
        process.start(python_exe, args)
        self.started.emit()
        return True

    def stop(self) -> None:
        """Terminate or kill running preview child process."""
        if self._process is not None and self.is_running:
            logger.info("Stopping preview child process...")
            self._process.terminate()
            if not self._process.waitForFinished(1000):
                logger.warning("Preview process did not terminate gracefully; killing.")
                self._process.kill()
                self._process.waitForFinished(500)
        self._cleanup_temp_file()

    def _on_ready_read(self) -> None:
        if self._process is not None:
            raw_bytes = bytes(self._process.readAllStandardOutput().data())
            raw = raw_bytes.decode("utf-8", errors="replace")
            self.output_received.emit(raw)

    def _on_finished(self, *, exit_code: int, exit_status: QProcess.ExitStatus | None = None) -> None:
        logger.info("Preview process finished with exit code %d (status: %s).", exit_code, exit_status)
        self._cleanup_temp_file()
        self.finished.emit(exit_code)

    def _on_error(self, *, error: QProcess.ProcessError) -> None:
        err_msg = f"Preview process error: {error.name}"
        logger.error(err_msg)
        self._cleanup_temp_file()
        self.error_occurred.emit(err_msg)

    def _cleanup_temp_file(self) -> None:
        if self._temp_state_file is not None and self._temp_state_file.exists():
            with contextlib.suppress(OSError):
                self._temp_state_file.unlink()
            self._temp_state_file = None
