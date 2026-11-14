"""E2E tests for LPC Sprite Creator integration in PacDesigner."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image
from PySide6.QtWidgets import QFileDialog, QMessageBox
from pytestqt.qtbot import QtBot

from pacdesigner.app.main_window import MainWindow
from pacdesigner.inspector.drawing_visual_section import DrawingVisualSection
from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog
from pacdesigner.state.document_context import DocumentContext
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def _create_synthetic_lpc_assets(root: Path) -> Path:
    """Create a minimal synthetic LPC spritesheet asset tree for E2E testing."""
    assets_dir = root / "lpc_assets"
    body_dir = assets_dir / "body" / "bodies" / "male"
    body_dir.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (832, 1344), (255, 0, 0, 255))
    img.save(body_dir / "light.png")
    return assets_dir


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-001")
@pytest.mark.spec("F-DSN-LPC-SPRITE-CREATOR-001", "F-DSN-LPC-SPRITE-CREATOR-001-C-001")
def test_lpc_sprite_creator_e2e_export_and_assign(qtbot: QtBot, tmp_path: Path) -> None:
    """E2E: Configure LPC dir, open creator, select layer, export, and auto-assign to animated drawable."""
    from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

    assets_dir = _create_synthetic_lpc_assets(tmp_path)
    export_dir = tmp_path / "assets" / "sprites"
    export_dir.mkdir(parents=True, exist_ok=True)

    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    drawing = AnimatedSpriteDrawingModel(
        id="hero",
        type="animated_sprite",
        image="assets/sprites/old.yaml",
        movement={"type": "stationary", "position": [0.0, 0.0]},
    )
    ctx.scene.scenery.drawings.append(drawing)

    window = MainWindow(context=ctx)
    qtbot.addWidget(window)
    driver = DesignerAppDriver(window=window, qtbot=qtbot)
    driver.step("Configure LPC spritesheets directory")
    window.workspace_coordinator.set_lpc_spritesheets_dir(path=assets_dir)

    section = DrawingVisualSection(context=ctx, drawing_id="hero")
    qtbot.addWidget(section)
    section.refresh(image_text="assets/sprites/old.yaml", is_static=False, drawbox=None, ground_offset=0)

    driver.step("Open LPC Sprite Creator and select body layer")
    dlg = LpcSpriteCreatorDialog(assets_dir=assets_dir, default_dir=export_dir, parent=window)
    qtbot.addWidget(dlg)
    dlg.sprite_exported.connect(lambda p: section._on_sprite_exported(manifest_path=p))

    dlg._char_id_edit.setText("hero_lpc")
    dlg._model.set_selection(
        main_key="body",
        sub_layer="bodies",
        layer_path="body/bodies/male/light.png",
    )

    def _fake_lpcg_build(**kwargs: object) -> None:
        sheet_path = Path(str(kwargs["sheet_path"]))
        Image.new("RGBA", (832, 1344), (255, 0, 0, 255)).save(sheet_path)

    with (
        patch("pacdesigner.sprite_creator.exporter._run_lpcg_build", side_effect=_fake_lpcg_build),
        patch.object(QFileDialog, "getExistingDirectory", return_value=str(export_dir)),
        patch.object(QMessageBox, "information", return_value=QMessageBox.StandardButton.Ok),
    ):
        dlg._on_export_clicked()

    assert (export_dir / "hero_lpc.yaml").exists()
    assert (export_dir / "hero_lpc_sheet.png").exists()
    assert (export_dir / "hero_lpc_definition.yaml").exists()
    assert drawing.image == "assets/sprites/hero_lpc.yaml"
    assert section._image_edit.text() == "assets/sprites/hero_lpc.yaml"
