"""Unit tests for NewSceneDialog validation and optional background selection."""

from pathlib import Path
from unittest.mock import patch

import pytest
from PySide6.QtWidgets import QDialog, QDialogButtonBox
from pytestqt.qtbot import QtBot

from pacdesigner.dialogs.new_scene_dialog import NewSceneDialog
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.spec("F-DSN-PROJECT-IO-007-C-001")
def test_new_scene_dialog_validates_scene_id_and_uniqueness(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify NewSceneDialog enforces non-empty regex format and project-wide ID/stem uniqueness."""
    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    dlg = NewSceneDialog(
        existing_scene_ids={"room_street"},
        existing_file_stems={"room_tavern"},
        context=ctx,
    )
    qtbot.addWidget(dlg)
    ok_btn = dlg._button_box.button(QDialogButtonBox.StandardButton.Ok)
    assert ok_btn is not None

    # Empty initially -> OK disabled
    assert not ok_btn.isEnabled()

    # Invalid characters -> OK disabled
    dlg._scene_id_edit.setText("bad scene/id")
    assert not ok_btn.isEnabled()

    # Duplicate scene ID -> OK disabled
    dlg._scene_id_edit.setText("room_street")
    assert not ok_btn.isEnabled()

    # Duplicate filename stem -> OK disabled
    dlg._scene_id_edit.setText("room_tavern")
    assert not ok_btn.isEnabled()

    # Valid unique ID with surrounding whitespace -> trimmed and enabled
    dlg._scene_id_edit.setText("  room_attic-2  ")
    assert ok_btn.isEnabled()
    assert dlg.scene_id == "room_attic-2"
    assert dlg.background_image is None


@pytest.mark.spec("F-DSN-PROJECT-IO-007-C-001")
def test_new_scene_dialog_optional_background_picker_and_clear(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify NewSceneDialog delegates background picking to ScopedAssetPicker and supports clearing."""
    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    dlg = NewSceneDialog(
        existing_scene_ids=set(),
        existing_file_stems=set(),
        context=ctx,
    )
    qtbot.addWidget(dlg)

    with patch("pacdesigner.dialogs.new_scene_dialog.ScopedAssetPicker") as mock_picker_cls:
        mock_picker = mock_picker_cls.return_value
        mock_picker.exec.return_value = QDialog.DialogCode.Accepted
        mock_picker.get_selected_asset.return_value = "assets/backgrounds/attic.png"

        dlg._on_browse_background()
        assert dlg.background_image == "assets/backgrounds/attic.png"
        assert dlg._clear_bg_btn.isEnabled()

    dlg._on_clear_background()
    assert dlg.background_image is None
    assert not dlg._clear_bg_btn.isEnabled()
