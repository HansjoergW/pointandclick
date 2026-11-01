"""Unit tests for DiskChangeWatcher."""

from pathlib import Path

import pytest
from PySide6.QtCore import QCoreApplication

from pacdesigner.state.disk_watcher import DiskChangeWatcher


@pytest.fixture
def dummy_file(tmp_path: Path) -> Path:
    """Create a temporary dummy file to watch."""
    f = tmp_path / "scene.yaml"
    f.write_text("initial content", encoding="utf-8")
    return f


def test_disk_watcher_watch_and_emit(qtbot, dummy_file: Path) -> None:
    """Test that DiskChangeWatcher detects file changes and emits signal."""
    watcher = DiskChangeWatcher()
    watcher.watch_file(file_path=dummy_file)
    assert watcher.watched_path == dummy_file

    with qtbot.waitSignal(watcher.file_modified, timeout=2000) as blocker:
        # Overwrite file to trigger fileChanged
        dummy_file.write_text("updated content", encoding="utf-8")
        # Ensure event loop processes file events
        QCoreApplication.processEvents()

    assert Path(blocker.args[0]) == dummy_file


def test_disk_watcher_suppress_next(qtbot, dummy_file: Path) -> None:
    """Test that suppress_next_change prevents signal emission on subsequent edit."""
    watcher = DiskChangeWatcher()
    watcher.watch_file(file_path=dummy_file)
    watcher.suppress_next_change()

    signals_received: list[str] = []
    watcher.file_modified.connect(lambda p: signals_received.append(p))

    dummy_file.write_text("saved internally", encoding="utf-8")
    qtbot.wait(200)

    assert len(signals_received) == 0


def test_disk_watcher_unwatch(dummy_file: Path) -> None:
    """Test unwatching file by setting file_path to None."""
    watcher = DiskChangeWatcher()
    watcher.watch_file(file_path=dummy_file)
    assert watcher.watched_path == dummy_file

    watcher.watch_file(file_path=None)
    assert watcher.watched_path is None
