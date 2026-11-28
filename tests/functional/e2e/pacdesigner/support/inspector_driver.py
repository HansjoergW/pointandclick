"""Property Inspector driver mixin."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class InspectorDriverMixin:
    """Driver actions for Property Inspector panels, components, and scoped pickers."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...
