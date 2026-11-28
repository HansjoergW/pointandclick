"""End-to-End tests for DSN-LPC-SPRITE-CREATOR 4-column UI, filtering, preview, and definition loading."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PIL import Image
from PySide6.QtWidgets import QFileDialog, QMessageBox
from pytestqt.qtbot import QtBot
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.sprite_creator.layer_model import LPC_Z_ORDER_LAYERS


def _create_rich_lpc_assets(root: Path) -> Path:
    """Create a synthetic LPC asset tree with male/female/skeleton body, torso, and unisex hair."""
    assets_dir = root / "lpc_assets"
    specs = [
        assets_dir / "body" / "bodies" / "male" / "light.png",
        assets_dir / "body" / "bodies" / "female" / "light.png",
        assets_dir / "body" / "bodies" / "skeleton" / "bone.png",
        assets_dir / "torso" / "clothes" / "male" / "shirt_blue.png",
        assets_dir / "torso" / "clothes" / "female" / "blouse_red.png",
        assets_dir / "hair" / "short" / "adult" / "brown.png",
    ]
    for path in specs:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", (832, 1344), (120, 180, 220, 255)).save(path)
    return assets_dir


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-007")
def test_lpc_4column_ui_filtering_and_live_preview(
    designer_driver: DesignerAppDriver, qtbot: QtBot, tmp_path: Path
) -> None:
    """UC-DSN-007 Scenario B: 4-column Z-order UI, body/search/anim filtering, and live preview."""
    driver = designer_driver
    assets_dir = _create_rich_lpc_assets(tmp_path)
    dlg = driver.create_lpc_dialog(assets_dir=assets_dir, default_dir=tmp_path)
    qtbot.addWidget(dlg)

    driver.step("Step 1: Verify Column 1 Z-order layers, Column 2 sub-layers, and Column 3 <Not Selected>")
    assert dlg._main_list.count() == len(LPC_Z_ORDER_LAYERS)
    driver.select_lpc_main_layer(dlg=dlg, label_prefix="body")
    assert dlg._sub_list.count() >= 1
    assert dlg._asset_list.item(0).text() == "<Not Selected>"

    driver.step("Step 2: Select skeleton body variant and verify body-type & unisex hair filtering")
    dlg._body_type_combo.setCurrentText("male")
    driver.select_lpc_asset(dlg=dlg, layer_path="body::bodies::male::light")
    assert any("body (1)" in dlg._main_list.item(i).text() for i in range(dlg._main_list.count()))

    driver.select_lpc_main_layer(dlg=dlg, label_prefix="torso")
    driver.select_lpc_sub_layer(dlg=dlg, sub_prefix="clothes")
    torso_items_male = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
    assert any("shirt_blue" in t for t in torso_items_male)
    assert not any("blouse_red" in t for t in torso_items_male)

    dlg._body_type_combo.setCurrentText("female")
    torso_items_female = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
    assert any("blouse_red" in t for t in torso_items_female)
    assert not any("shirt_blue" in t for t in torso_items_female)

    driver.select_lpc_main_layer(dlg=dlg, label_prefix="hair")
    dlg._search_edit.setText("brown")
    hair_items = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
    assert any("brown" in t for t in hair_items)

    driver.step("Step 3: Verify Column 4 live preview defaults to loop and responds to controls")
    assert dlg._preview._current_anim == "loop"
    dlg._anim_mode_combo.setCurrentIndex(1)
    assert dlg._preview._anim_combo.count() > 5
    dlg._preview._anim_combo.setCurrentText("walk_south")
    assert dlg._preview._current_anim == "walk_south"
    dlg._preview._play_btn.click()
    assert dlg._preview._playing is False
    dlg._preview._zoom_combo.setCurrentText("3x")
    assert dlg._preview._zoom == 3


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-007")
def test_lpc_tools_config_definition_reload_and_manifest(
    designer_driver: DesignerAppDriver, qtbot: QtBot, tmp_path: Path
) -> None:
    """UC-DSN-007 Scenario C: Tools dir config, manifest animations, and Load Definition reload."""
    driver = designer_driver
    assets_dir = _create_rich_lpc_assets(tmp_path)
    export_dir = tmp_path / "assets" / "sprites"
    export_dir.mkdir(parents=True, exist_ok=True)

    driver.step("Step 1: Configure LPC spritesheets directory via Tools action")
    with patch.object(QFileDialog, "getExistingDirectory", return_value=str(assets_dir)):
        driver.window._set_lpc_spritesheets_dir_action.trigger()
    assert driver.window.workspace_coordinator.get_lpc_spritesheets_dir() == assets_dir

    driver.step("Step 2: Export sprite and verify canonical animations in <id>.yaml")
    dlg = driver.create_lpc_dialog(assets_dir=assets_dir, default_dir=export_dir)
    qtbot.addWidget(dlg)
    dlg._char_id_edit.setText("guard_01")
    dlg._model.set_selection(main_key="body", sub_layer="bodies", layer_path="body::bodies::male::light")

    def _fake_lpcg_build(**kwargs: object) -> None:
        sheet_path = Path(str(kwargs["sheet_path"]))
        Image.new("RGBA", (832, 1344), (255, 0, 0, 255)).save(sheet_path)

    with (
        patch("pacdesigner.sprite_creator.exporter._run_lpcg_build", side_effect=_fake_lpcg_build),
        patch.object(QFileDialog, "getExistingDirectory", return_value=str(export_dir)) as mock_dir,
        patch.object(QMessageBox, "information", return_value=QMessageBox.StandardButton.Ok),
    ):
        dlg._on_export_clicked()
        assert mock_dir.call_args.args[2] == str(export_dir)

    manifest = yaml.safe_load((export_dir / "guard_01.yaml").read_text(encoding="utf-8"))
    anims = manifest["animations"]
    for direction in ("north", "west", "south", "east"):
        assert f"idle_{direction}" in anims
        assert f"walk_{direction}" in anims
        assert f"wait_{direction}" in anims
    assert "loop" in anims

    driver.step("Step 3: Load Definition into a fresh dialog and verify restored selections")
    dlg2 = driver.create_lpc_dialog(assets_dir=assets_dir, default_dir=export_dir)
    qtbot.addWidget(dlg2)
    def_path = export_dir / "guard_01_definition.yaml"
    with patch.object(QFileDialog, "getOpenFileName", return_value=(str(def_path), "")):
        dlg2._on_load_clicked()
    assert dlg2._char_id_edit.text() == "guard_01"
    assert dlg2._model.get_selection(main_key="body", sub_layer="bodies") == "body::bodies::male::light"
