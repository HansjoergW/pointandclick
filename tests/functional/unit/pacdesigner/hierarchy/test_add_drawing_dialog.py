"""Unit tests for AddDrawingDialog and tree creation/deletion lifecycle."""

from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from pacdesigner.commands.drawing_commands import AddDrawingCommand
from pacdesigner.dialogs.scoped_asset_picker import AssetSelection, ScopedAssetPicker
from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
from pacdesigner.hierarchy.scene_tree_view import SceneTreeView
from pacdesigner.state.document_context import DocumentContext
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def test_add_drawing_dialog_creation(tmp_path: Path, qapp: QApplication) -> None:
    """Test AddDrawingDialog validates ID and returns model."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    dlg = AddDrawingDialog(context=context)
    dlg._id_edit.setText("lamp_post")
    dlg._asset_edit.setText("objects/lamp.png")
    dlg._on_accepted()

    drawing = dlg.get_created_drawing()
    assert drawing is not None
    assert drawing.id == "lamp_post"
    assert isinstance(drawing, StaticImageDrawingModel)


def test_scene_tree_view_commands(tmp_path: Path, qapp: QApplication) -> None:
    """Test SceneTreeView context menu command dispatching."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    view = SceneTreeView(context=context)
    assert view.model() is not None

    # Test adding drawing command via view helper
    d = StaticImageDrawingModel(id="barrel", image="objects/barrel.png")
    cmd = AddDrawingCommand(context=context, drawing=d)
    context.push_command(command=cmd)

    assert context.get_drawing(drawing_id="barrel") is not None

    view._delete_drawing(drawing_id="barrel")
    assert context.get_drawing(drawing_id="barrel") is None

    context.undo_stack.undo()
    assert context.get_drawing(drawing_id="barrel") is not None


@pytest.mark.constraint("F-DSN-HIERARCHY-005-C-003", hash="a78b7")
def test_add_drawing_dialog_object_sheet_selection_and_cropped_drawbox(tmp_path: Path, qapp: QApplication) -> None:
    """Verify AddDrawingDialog stores object_id and sizes default drawbox from cropped region."""
    objects_dir = tmp_path / "assets" / "objects"
    objects_dir.mkdir(parents=True)
    img = QImage(64, 48, QImage.Format.Format_RGB32)
    img.fill(0x224466)
    img.save(str(objects_dir / "shop.png"))
    (objects_dir / "shop.yaml").write_text(
        yaml.safe_dump(
            {
                "sheet_id": "shop",
                "image": "shop.png",
                "objects": {"barrel": {"x": 4, "y": 4, "width": 36, "height": 28}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    dlg = AddDrawingDialog(context=context)
    dlg._id_edit.setText("shop_barrel")

    with (
        patch.object(ScopedAssetPicker, "exec", return_value=ScopedAssetPicker.DialogCode.Accepted),
        patch.object(
            ScopedAssetPicker,
            "get_selected_asset_selection",
            return_value=AssetSelection(asset_path="assets/objects/shop.yaml", object_id="barrel"),
        ),
    ):
        dlg._on_browse_asset()

    assert dlg._asset_edit.text() == "assets/objects/shop.yaml"
    assert dlg._object_id_edit.text() == "barrel"

    dlg._on_accepted()
    created = dlg.get_created_drawing()
    assert isinstance(created, StaticImageDrawingModel)
    assert created.image == "assets/objects/shop.yaml"
    assert created.object_id == "barrel"
    assert created.drawbox is not None
    assert created.drawbox.top_right.x - created.drawbox.bottom_left.x == 36
    assert created.drawbox.top_right.y - created.drawbox.bottom_left.y == 28
