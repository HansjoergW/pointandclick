"""File system watcher for detecting external disk modifications to scene files."""

import logging
import time
from pathlib import Path

from PySide6.QtCore import QFileSystemWatcher, QObject, Signal

logger = logging.getLogger(__name__)


class DiskChangeWatcher(QObject):
    """Monitors the active scene file on disk and emits file_modified when externally changed."""

    file_modified = Signal(str)

    def __init__(self, *, parent: QObject | None = None) -> None:
        """Initialize disk change watcher wrapping QFileSystemWatcher."""
        super().__init__(parent)
        self._watcher = QFileSystemWatcher(self)
        self._watched_path: Path | None = None
        self._suppress_next: bool = False
        self._suppress_until: float = 0.0
        self._watcher.fileChanged.connect(lambda path: self._on_file_changed(path=path))

    @property
    def watched_path(self) -> Path | None:
        """Return the currently monitored file path, or None."""
        return self._watched_path

    def watch_file(self, *, file_path: Path | None) -> None:
        """Set the file path to monitor, removing any previously monitored file."""
        previous_path = self._watched_path
        if self._watched_path is not None:
            watched_str = str(self._watched_path)
            if watched_str in self._watcher.files():
                self._watcher.removePath(watched_str)
            self._watched_path = None

        if file_path != previous_path:
            self._suppress_next = False
            self._suppress_until = 0.0

        if file_path is not None and file_path.exists():
            self._watched_path = file_path
            self._watcher.addPath(str(file_path))
            logger.debug("Watching file for external modifications: %s", file_path)

    def suppress_next_change(self) -> None:
        """Suppress notifications briefly, useful when saving explicitly from designer."""
        self._suppress_next = True
        self._suppress_until = time.monotonic() + 1.0

    def _on_file_changed(self, *, path: str) -> None:
        """Handle QFileSystemWatcher fileChanged signal."""
        if self._watched_path is None:
            return
        # QFileSystemWatcher sometimes removes the path if the editor writes via atomic replace
        if (
            self._watched_path is not None
            and str(self._watched_path) not in self._watcher.files()
            and self._watched_path.exists()
        ):
            self._watcher.addPath(str(self._watched_path))

        if self._suppress_next or time.monotonic() < self._suppress_until:
            self._suppress_next = False
            logger.debug("Suppressed internal modification event for %s", path)
            return

        logger.info("External modification detected on %s", path)
        self.file_modified.emit(path)
