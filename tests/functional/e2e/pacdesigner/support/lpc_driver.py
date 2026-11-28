"""LPC Sprite Creator dialog driver mixin."""

from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt

from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class LpcDriverMixin:
    """Driver actions for LpcSpriteCreatorDialog."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def create_lpc_dialog(self, *, assets_dir: Path, default_dir: Path | None = None) -> LpcSpriteCreatorDialog:
        """Instantiate an LpcSpriteCreatorDialog bound to MainWindow."""
        dlg = LpcSpriteCreatorDialog(assets_dir=assets_dir, default_dir=default_dir, parent=self._window)
        self._pace("Opened LpcSpriteCreatorDialog")
        return dlg

    def select_lpc_main_layer(self, *, dlg: LpcSpriteCreatorDialog, label_prefix: str) -> None:
        """Select a main layer row in Column 1 matching label_prefix."""
        matches = dlg._main_list.findItems(label_prefix, Qt.MatchFlag.MatchContains)
        assert matches, f"LPC main layer '{label_prefix}' not found."
        dlg._main_list.setCurrentItem(matches[0])
        self._pace(f"Selected LPC main layer '{label_prefix}'")

    def select_lpc_sub_layer(self, *, dlg: LpcSpriteCreatorDialog, sub_prefix: str) -> None:
        """Select a sub-layer row in Column 2 matching sub_prefix."""
        matches = dlg._sub_list.findItems(sub_prefix, Qt.MatchFlag.MatchStartsWith)
        assert matches, f"LPC sub-layer '{sub_prefix}' not found."
        dlg._sub_list.setCurrentItem(matches[0])
        self._pace(f"Selected LPC sub-layer '{sub_prefix}'")

    def select_lpc_asset(self, *, dlg: LpcSpriteCreatorDialog, layer_path: str) -> None:
        """Select an asset row in Column 3 matching layer_path."""
        matches = dlg._asset_list.findItems(layer_path, Qt.MatchFlag.MatchExactly)
        assert matches, f"LPC asset '{layer_path}' not found."
        dlg._asset_list.setCurrentItem(matches[0])
        self._pace(f"Selected LPC asset '{layer_path}'")
