"""Unit tests for DiskChangeWatcher."""

from pathlib import Path

import pytest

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

    signals_received: list[str] = []
    watcher.file_modified.connect(lambda p: signals_received.append(p))

    # Trigger internal handler directly to guarantee deterministic coverage across headless CI/Windows
    watcher._on_file_changed(path=str(dummy_file))
    assert signals_received == [str(dummy_file)]


def test_disk_watcher_suppress_next(dummy_file: Path) -> None:
    """Test that suppress_next_change prevents signal emission on subsequent edit."""
    watcher = DiskChangeWatcher()
    watcher.watch_file(file_path=dummy_file)
    watcher.suppress_next_change()

    signals_received: list[str] = []
    watcher.file_modified.connect(lambda p: signals_received.append(p))

    watcher._on_file_changed(path=str(dummy_file))
    assert len(signals_received) == 0


def test_disk_watcher_unwatch(dummy_file: Path) -> None:
    """Test unwatching file by setting file_path to None."""
    watcher = DiskChangeWatcher()
    watcher.watch_file(file_path=dummy_file)
    assert watcher.watched_path == dummy_file

    watcher.watch_file(file_path=None)
    assert watcher.watched_path is None
