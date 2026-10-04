"""Reusable test fixtures for CLI testing and headless Arcade editor mocks.

Provides canonical Click CliRunner and mocked Arcade Window/View fixtures to eliminate
boilerplate mock setup and repetitive discovery loops across test suites.
"""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner


@dataclass(frozen=True, slots=True)
class MockedEditorWindowHarness:
    """Canonical mock harness bundle for Arcade window, views, and run loop."""

    mock_window: MagicMock
    mock_window_instance: MagicMock
    mock_view_class: MagicMock
    mock_run: MagicMock


@pytest.fixture
def cli_runner() -> CliRunner:
    """Provide a standard Click CliRunner instance.

    Returns:
        A ready-to-use Click CliRunner.
    """
    return CliRunner()


@pytest.fixture
def mocked_editor_window_harness() -> Generator[MockedEditorWindowHarness, None, None]:
    """Provide a mocked Arcade window, SceneEditorView, and arcade.run environment.

    Ensures that tests invoking the editor CLI command do not open real windows
    or depend on desktop display servers, while asserting proper orchestration.

    Yields:
        A MockedEditorWindowHarness containing the mocked classes and instances.
    """
    with (
        patch("arcade.Window") as mock_window,
        patch("pacframework.editor.views.scene_editor_view.SceneEditorView") as mock_view_class,
        patch("arcade.run") as mock_run,
    ):
        mock_win_instance = MagicMock()
        mock_window.return_value = mock_win_instance
        yield MockedEditorWindowHarness(
            mock_window=mock_window,
            mock_window_instance=mock_win_instance,
            mock_view_class=mock_view_class,
            mock_run=mock_run,
        )
