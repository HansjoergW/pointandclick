"""E2E tests for LPC Sprite Creator integration in PacDesigner via live Inspector & Toolbar."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image
from PySide6.QtWidgets import QFileDialog, QMessageBox
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog
from pacdesigner.state.workspace_models import WorkspaceConfigModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


def _create_synthetic_lpc_assets(*, root: Path) -> Path:
    """Create a minimal synthetic LPC spritesheet asset tree for E2E testing."""
    assets_dir = root / "lpc_assets"
    body_dir = assets_dir / "body" / "bodies" / "male"
    body_dir.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (832, 1344), (255, 0, 0, 255)).save(body_dir / "light.png")
    (assets_dir / "CREDITS.csv").write_text(
        data=(
            "filename,notes,authors,licenses,urls\n"
            "body/bodies/male/light.png,,Stephen Challener,CC-BY-SA 3.0,https://example.org/body\n"
        ),
        encoding="utf-8",
    )
    return assets_dir


def _fake_lpcg_build(**kwargs: object) -> None:
    """Write a valid synthetic 832x1344 PNG spritesheet instead of invoking external lpcg-build."""
    sheet_path = Path(str(kwargs["sheet_path"]))
    Image.new("RGBA", (832, 1344), (255, 0, 0, 255)).save(sheet_path)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-007")
@pytest.mark.spec("F-DSN-LPC-SPRITE-CREATOR-001", "F-DSN-LPC-SPRITE-CREATOR-001-C-001")
def test_lpc_sprite_creator_e2e_export_and_assign(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """E2E: Configure LPC dir via Tools, open via Inspector Create Sprite, select via UI, export & assign."""
    driver = designer_driver
    assets_dir = _create_synthetic_lpc_assets(root=designer_sandbox)
    export_dir = designer_sandbox / "assets" / "sprites"
    export_dir.mkdir(parents=True, exist_ok=True)

    driver.step("Step 1: Verify default LPC dir fallback and configure custom dir via Tools menu")
    default_lpc_dir = Path(WorkspaceConfigModel().lpc_spritesheets_dir)
    assert driver.window.workspace_coordinator.get_lpc_spritesheets_dir() == default_lpc_dir
    driver.set_lpc_spritesheets_dir_via_tools(assets_dir=assets_dir)
    assert driver.window.workspace_coordinator.get_lpc_spritesheets_dir() == assets_dir

    driver.step("Step 2: Add animated drawable, select it in Hierarchy, and launch creator from Inspector button")
    drawing = AnimatedSpriteDrawingModel(
        id="hero",
        type="animated_sprite",
        image="assets/sprites/old.yaml",
        movement={"type": "stationary", "position": [100.0, 100.0]},
    )
    driver.context.scene.scenery.drawings.append(drawing)
    driver.context.scene_loaded.emit()
    driver.select_tree_item(item_id="hero")

    def _interact_and_export(dlg: LpcSpriteCreatorDialog) -> None:
        dlg._char_id_edit.setText("hero_lpc")
        driver.select_lpc_main_layer(dlg=dlg, label_prefix="body")
        driver.select_lpc_sub_layer(dlg=dlg, sub_prefix="bodies")
        driver.select_lpc_asset(dlg=dlg, layer_path="body::bodies::male::light")
        with (
            patch("pacdesigner.sprite_creator.exporter._run_lpcg_build", side_effect=_fake_lpcg_build),
            patch.object(QFileDialog, "getExistingDirectory", return_value=str(export_dir)),
            patch.object(QMessageBox, "information", return_value=QMessageBox.StandardButton.Ok),
        ):
            driver.click_lpc_dialog_button(dlg=dlg, button_text="Export Sprite")

    inspector_image_text = driver.open_lpc_creator_via_inspector(on_dialog=_interact_and_export)

    driver.step("Step 3: Verify exported artifacts and automatic assignment to active animated drawable")
    assert (export_dir / "hero_lpc.yaml").exists()
    assert (export_dir / "hero_lpc_sheet.png").exists()
    assert (export_dir / "hero_lpc_definition.yaml").exists()
    credits_csv = export_dir / "hero_lpc_credits.csv"
    credits_txt = export_dir / "hero_lpc_credits.txt"
    assert credits_csv.is_file()
    assert credits_txt.is_file()
    assert "Stephen Challener" in credits_csv.read_text(encoding="utf-8")
    assert "LPC Credits for hero_lpc" in credits_txt.read_text(encoding="utf-8")
    assert drawing.image == "assets/sprites/hero_lpc.yaml"
    assert inspector_image_text == "assets/sprites/hero_lpc.yaml"

    driver.step("Step 4: Verify toolbar button also launches LPC Sprite Creator")
    toolbar_opened: list[Path] = []
    driver.open_lpc_creator_via_toolbar(on_dialog=lambda dlg: toolbar_opened.append(dlg._assets_dir))
    assert toolbar_opened == [assets_dir]
