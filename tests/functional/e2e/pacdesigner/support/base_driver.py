"""Shared base state and pacing utilities for pacdesigner E2E driver mixins."""

import sys
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QApplication

from pacdesigner.app.main_window import MainWindow
from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext

if TYPE_CHECKING:
    from pytestqt.qtbot import QtBot


class BaseDriver:
    """Shared host references, properties, and slow-motion pacing for DesignerAppDriver."""

    def __init__(
        self,
        *,
        window: MainWindow,
        qtbot: "QtBot",
        slowmo_ms: int = 0,
        capsys: object = None,
    ) -> None:
        """Initialize BaseDriver.

        Args:
            window: Running MainWindow instance.
            qtbot: Pytest-qt interaction bot.
            slowmo_ms: Optional millisecond pacing delay between user actions.
            capsys: Optional pytest capsys fixture to suspend capture and output live to terminal.
        """
        self._window: MainWindow = window
        self._qtbot: QtBot = qtbot
        self._slowmo_ms: int = slowmo_ms
        self._capsys = capsys

        self._context: DocumentContext = window._context
        self._canvas_pane: CanvasPaneWidget | None = getattr(window, "_canvas_view", None)
        self._scene_model: CanvasSceneModel | None = getattr(window, "_canvas_scene_model", None)

    @property
    def window(self) -> MainWindow:
        """Get the MainWindow instance."""
        return self._window

    @property
    def context(self) -> DocumentContext:
        """Get the DocumentContext instance."""
        return self._context

    @property
    def scene_model(self) -> CanvasSceneModel | None:
        """Get the CanvasSceneModel instance."""
        return self._scene_model

    @property
    def canvas_pane(self) -> CanvasPaneWidget | None:
        """Get the CanvasPaneWidget instance."""
        return self._canvas_pane

    @property
    def canvas_view(self) -> CanvasPaneWidget | None:
        """Compatibility property returning CanvasPaneWidget."""
        return self._canvas_pane

    def _pace(self, message: str | None = None) -> None:
        """Inject slow-motion pacing delay and print step if requested."""
        if self._slowmo_ms > 0:
            if message:
                if self._capsys is not None and hasattr(self._capsys, "disabled"):
                    with self._capsys.disabled():  # type: ignore[union-attr]
                        print(f"[E2E SlowMo] {message}", flush=True)
                else:
                    sys.stderr.write(f"[E2E SlowMo] {message}\n")
                    sys.stderr.flush()
            self._qtbot.wait(self._slowmo_ms)
        QApplication.processEvents()

    def step(self, description: str) -> None:
        """Log a high-level test step if running in slow-motion mode.

        Args:
            description: Narrative step description.
        """
        self._pace(message=description)
