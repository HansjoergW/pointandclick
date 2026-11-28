"""LPC Sprite Creator dialog driver mixin."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class LpcDriverMixin:
    """Driver actions for LpcSpriteCreatorDialog."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...
