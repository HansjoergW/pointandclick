"""LPC Sprite Creator dialog driver mixin."""

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import patch

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QPushButton, QToolBar

from pacdesigner.inspector.drawing_visual_section import DrawingVisualSection
from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class LpcDriverMixin:
    """Driver actions for live LpcSpriteCreatorDialog workflows."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def set_lpc_spritesheets_dir_via_tools(self, *, assets_dir: Path) -> None:
        """Trigger Tools -> Set LPC Spritesheets Directory... with mocked native QFileDialog."""
        with patch.object(QFileDialog, "getExistingDirectory", return_value=str(assets_dir)):
            self._window._set_lpc_spritesheets_dir_action.trigger()
        self._pace(f"Configured LPC spritesheets directory via Tools menu: {assets_dir}")

    def open_lpc_creator_via_tools(
        self,
        *,
        on_dialog: Callable[[LpcSpriteCreatorDialog], None],
    ) -> None:
        """Launch LpcSpriteCreatorDialog via live Tools -> LPC Sprite Creator... action."""
        executed: list[bool] = []

        def _fake_exec(dialog: LpcSpriteCreatorDialog) -> int:
            executed.append(True)
            on_dialog(dialog)
            return int(LpcSpriteCreatorDialog.DialogCode.Accepted)

        with patch.object(LpcSpriteCreatorDialog, "exec", _fake_exec):
            self._window._lpc_sprite_creator_action.trigger()

        assert executed, "LpcSpriteCreatorDialog did not launch from Tools menu."
        self._pace("Launched LpcSpriteCreatorDialog via Tools menu")

    def open_lpc_creator_via_toolbar(
        self,
        *,
        on_dialog: Callable[[LpcSpriteCreatorDialog], None],
    ) -> None:
        """Launch LpcSpriteCreatorDialog via live Main Toolbar action button."""
        toolbar = self._window.findChild(QToolBar)
        assert toolbar is not None, "Main toolbar not found on MainWindow."
        lpc_action = self._window._lpc_sprite_creator_action
        assert lpc_action in toolbar.actions(), "LPC Sprite Creator action is not attached to Main Toolbar."
        assert not lpc_action.icon().isNull(), "LPC Sprite Creator toolbar action has no icon."

        executed: list[bool] = []

        def _fake_exec(dialog: LpcSpriteCreatorDialog) -> int:
            executed.append(True)
            on_dialog(dialog)
            return int(LpcSpriteCreatorDialog.DialogCode.Accepted)

        with patch.object(LpcSpriteCreatorDialog, "exec", _fake_exec):
            lpc_action.trigger()

        assert executed, "LpcSpriteCreatorDialog did not launch from Main Toolbar."
        self._pace("Launched LpcSpriteCreatorDialog via Main Toolbar")

    def open_lpc_creator_via_inspector(
        self,
        *,
        on_dialog: Callable[[LpcSpriteCreatorDialog], None],
    ) -> str:
        """Click the live Inspector 'Create Sprite' button on the active DrawingVisualSection."""
        visual_section = self._window.inspector_panel.findChild(DrawingVisualSection)
        assert visual_section is not None, "DrawingVisualSection not found in active InspectorPanel."
        assert not visual_section._create_sprite_btn.isHidden(), "Create Sprite button is hidden."

        executed: list[bool] = []

        def _fake_exec(dialog: LpcSpriteCreatorDialog) -> int:
            executed.append(True)
            on_dialog(dialog)
            return int(LpcSpriteCreatorDialog.DialogCode.Accepted)

        with patch.object(LpcSpriteCreatorDialog, "exec", _fake_exec):
            visual_section._create_sprite_btn.click()

        assert executed, "LpcSpriteCreatorDialog did not launch from Inspector Create Sprite button."
        self._pace("Launched LpcSpriteCreatorDialog via Inspector Create Sprite button")
        return visual_section._image_edit.text()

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

    def click_lpc_dialog_button(self, *, dlg: LpcSpriteCreatorDialog, button_text: str) -> None:
        """Click a real QPushButton inside LpcSpriteCreatorDialog matching button_text."""
        for btn in dlg.findChildren(QPushButton):
            if btn.text() == button_text:
                btn.click()
                self._pace(f"Clicked LPC dialog button '{button_text}'")
                return
        raise AssertionError(f"Button '{button_text}' not found in LpcSpriteCreatorDialog.")
