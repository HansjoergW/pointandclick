"""Preview Runner and Run Configuration Dialog driver mixin."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class PreviewDriverMixin:
    """Driver actions for Preview Runner configuration and subprocess launch."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...
