"""End-to-End tests for DSN-LPC-SPRITE-CREATOR 4-column UI, filtering, preview, and definition loading."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PIL import Image
from PySide6.QtWidgets import QFileDialog, QMessageBox
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog
from pacdesigner.sprite_creator.layer_model import LPC_Z_ORDER_LAYERS


def _create_rich_lpc_assets(*, root: Path) -> Path:
    """Create a synthetic LPC asset tree with male/female/skeleton body, extended & standard torso, and unisex hair."""
    assets_dir = root / "lpc_assets"
    standard_specs = [
        assets_dir / "body" / "bodies" / "male" / "light.png",
        assets_dir / "body" / "bodies" / "female" / "light.png",
        assets_dir / "body" / "bodies" / "skeleton" / "bone.png",
        assets_dir / "torso" / "clothes" / "male" / "shirt_standard_only.png",
        assets_dir / "torso" / "clothes" / "female" / "blouse_red.png",
        assets_dir / "hair" / "short" / "adult" / "brown.png",
    ]
    for path in standard_specs:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", (832, 1344), (120, 180, 220, 255)).save(path)

    extended_path = assets_dir / "torso" / "clothes" / "male" / "tunic_extended.png"
    extended_path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (832, 2944), (180, 120, 220, 255)).save(extended_path)
    return assets_dir


def _fake_lpcg_build(**kwargs: object) -> None:
    """Write a valid synthetic 832x1344 PNG spritesheet instead of invoking external lpcg-build."""
    sheet_path = Path(str(kwargs["sheet_path"]))
    Image.new("RGBA", (832, 1344), (255, 0, 0, 255)).save(sheet_path)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-007")
def test_lpc_4column_ui_filtering_and_live_preview(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-007 Scenario B: 4-column Z-order UI, skeleton/body/extended filtering, and 2.0 FPS turntable preview."""
    driver = designer_driver
    assets_dir = _create_rich_lpc_assets(root=designer_sandbox)
    driver.set_lpc_spritesheets_dir_via_tools(assets_dir=assets_dir)

    def _verify_4column_dialog(dlg: LpcSpriteCreatorDialog) -> None:
        driver.step(
            "Step 1: Verify Column 1 Z-order layers, Column 2 sub-layers/<Not Selected>, Column 3 <Not Selected>"
        )
        assert dlg._main_list.count() == len(LPC_Z_ORDER_LAYERS)
        driver.select_lpc_main_layer(dlg=dlg, label_prefix="body")
        sub_labels = [dlg._sub_list.item(i).text() for i in range(dlg._sub_list.count())]
        assert any("bodies" in label and "<Not Selected>" in label for label in sub_labels)
        assert dlg._asset_list.item(0).text() == "<Not Selected>"

        driver.step("Step 2: Select skeleton body variant and verify body-type, unisex hair, and Extended filtering")
        dlg._body_type_combo.setCurrentText("male")
        driver.select_lpc_asset(dlg=dlg, layer_path="body::bodies::skeleton::bone")
        assert any("body (1)" in dlg._main_list.item(i).text() for i in range(dlg._main_list.count()))
        assert any("bone" in dlg._sub_list.item(i).text() for i in range(dlg._sub_list.count()))

        driver.select_lpc_main_layer(dlg=dlg, label_prefix="torso")
        driver.select_lpc_sub_layer(dlg=dlg, sub_prefix="clothes")
        torso_std = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
        assert any("shirt_standard_only" in t for t in torso_std)
        assert any("tunic_extended" in t for t in torso_std)
        assert not any("blouse_red" in t for t in torso_std)

        dlg._anim_mode_combo.setCurrentIndex(1)
        torso_ext = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
        assert any("tunic_extended" in t for t in torso_ext)
        assert not any("shirt_standard_only" in t for t in torso_ext)

        dlg._anim_mode_combo.setCurrentIndex(0)
        dlg._body_type_combo.setCurrentText("female")
        torso_female = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
        assert any("blouse_red" in t for t in torso_female)
        assert not any("shirt_standard_only" in t for t in torso_female)

        driver.select_lpc_main_layer(dlg=dlg, label_prefix="hair")
        dlg._search_edit.setText("brown")
        hair_items = [dlg._asset_list.item(i).text() for i in range(dlg._asset_list.count())]
        assert any("brown" in t for t in hair_items)

        driver.step("Step 3: Verify Column 4 live preview defaults to 2.0 FPS turntable loop and responds to controls")
        assert dlg._preview._current_anim == "loop"
        loop_spec = dlg._preview._animations["loop"]
        assert loop_spec["fps"] == pytest.approx(2.0, abs=0.01)
        assert loop_spec["frames"] == [[0, 10], [0, 11], [0, 8], [0, 9]]

        dlg._anim_mode_combo.setCurrentIndex(1)
        assert dlg._preview._anim_combo.count() > 5
        dlg._preview._anim_combo.setCurrentText("walk_south")
        assert dlg._preview._current_anim == "walk_south"
        dlg._preview._play_btn.click()
        assert dlg._preview._playing is False
        dlg._preview._zoom_combo.setCurrentText("3x")
        assert dlg._preview._zoom == 3

    driver.open_lpc_creator_via_tools(on_dialog=_verify_4column_dialog)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-007")
def test_lpc_tools_config_definition_reload_and_manifest(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-007 Scenario C: Tools dir persistence, UI Export canonical LPC coords, and UI Load Definition."""
    driver = designer_driver
    assets_dir = _create_rich_lpc_assets(root=designer_sandbox)
    export_dir = designer_sandbox / "assets" / "shared" / "sprites"
    export_dir.mkdir(parents=True, exist_ok=True)

    driver.step("Step 1: Configure LPC spritesheets dir via Tools action and verify persistence across sessions")
    driver.set_lpc_spritesheets_dir_via_tools(assets_dir=assets_dir)
    assert driver.window.workspace_coordinator.get_lpc_spritesheets_dir() == assets_dir
    driver.close_window()

    reopened = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        assert reopened.window.workspace_coordinator.get_lpc_spritesheets_dir() == assets_dir

        driver.step("Step 2: Export sprite via real Export Sprite button and verify canonical LPC row/col manifest")

        def _select_and_export(dlg: LpcSpriteCreatorDialog) -> None:
            dlg._char_id_edit.setText("guard_01")
            reopened.select_lpc_main_layer(dlg=dlg, label_prefix="body")
            reopened.select_lpc_sub_layer(dlg=dlg, sub_prefix="bodies")
            reopened.select_lpc_asset(dlg=dlg, layer_path="body::bodies::male::light")
            with (
                patch("pacdesigner.sprite_creator.exporter._run_lpcg_build", side_effect=_fake_lpcg_build),
                patch.object(QFileDialog, "getExistingDirectory", return_value=str(export_dir)) as mock_dir,
                patch.object(QMessageBox, "information", return_value=QMessageBox.StandardButton.Ok),
            ):
                reopened.click_lpc_dialog_button(dlg=dlg, button_text="Export Sprite")
                assert mock_dir.call_args.args[2] == str(export_dir)

        reopened.open_lpc_creator_via_tools(on_dialog=_select_and_export)

        manifest = yaml.safe_load((export_dir / "guard_01.yaml").read_text(encoding="utf-8"))
        anims = manifest["animations"]
        assert anims["idle_north"]["frames"] == [[0, 8]]
        assert anims["idle_west"]["frames"] == [[0, 9]]
        assert anims["idle_south"]["frames"] == [[0, 10]]
        assert anims["idle_east"]["frames"] == [[0, 11]]
        assert anims["walk_south"]["frames"][0] == [0, 10]
        assert anims["walk_east"]["frames"][0] == [0, 11]
        assert anims["loop"]["frames"] == [[0, 10], [0, 11], [0, 8], [0, 9]]
        assert anims["loop"]["fps"] == pytest.approx(2.0, abs=0.01)
        for direction in ("north", "west", "south", "east"):
            assert f"wait_{direction}" in anims

        driver.step("Step 3: Click real Load Definition... button in fresh dialog and verify UI lists populate")
        def_path = export_dir / "guard_01_definition.yaml"

        def _load_and_verify_ui(dlg: LpcSpriteCreatorDialog) -> None:
            with patch.object(QFileDialog, "getOpenFileName", return_value=(str(def_path), "")):
                reopened.click_lpc_dialog_button(dlg=dlg, button_text="Load Definition...")
            assert dlg._char_id_edit.text() == "guard_01"
            assert any("body (1)" in dlg._main_list.item(i).text() for i in range(dlg._main_list.count()))
            reopened.select_lpc_main_layer(dlg=dlg, label_prefix="body")
            assert any("light" in dlg._sub_list.item(i).text() for i in range(dlg._sub_list.count()))

        reopened.open_lpc_creator_via_tools(on_dialog=_load_and_verify_ui)
    finally:
        reopened.close_window()
