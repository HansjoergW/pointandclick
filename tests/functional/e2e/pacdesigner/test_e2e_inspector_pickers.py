"""End-to-End tests for DSN-INSPECTOR pickers: ScopedAssetPicker, AudioPreviewPicker, SpriteSheetPicker, LPC."""

from unittest.mock import patch

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_live_scoped_asset_audio_and_spritesheet_pickers(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario F: Open all scoped pickers via live Inspector Browse buttons & LPC export assignment."""
    driver = designer_driver

    driver.step("Step 1: Open ScopedAssetPicker from EnvironmentInspector Browse button and verify thumbnails")
    driver.select_tree_item(item_id="background")
    bg_result = driver.browse_scoped_asset_from_inspector(select_contains="room_test.png")
    bg_items = bg_result["items"]
    assert isinstance(bg_items, list)
    assert "room_test.png" in bg_items
    assert bg_result["has_icons"] is True

    driver.step("Step 2: Open AudioPreviewPicker from AudioInspector Browse button and click Play")
    driver.select_tree_item(item_id="audio")
    audio_result = driver.browse_audio_from_inspector(channel="music")
    assert audio_result["has_play_btn"] is True

    driver.step("Step 3: Open SpriteSheetPicker from DrawingInspector Browse button and exercise AnimationPreview")
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    driver.select_tree_item(item_id=drawing.id)
    sprite_result = driver.browse_spritesheet_from_inspector(select_contains="barrel_manifest.yaml")
    sprite_items = sprite_result["items"]
    assert isinstance(sprite_items, list)
    assert any("barrel_manifest.yaml" in s for s in sprite_items)
    assert sprite_result["has_preview"] is True

    driver.step("Step 4: Click Create Sprite on DrawingInspector and verify LpcSpriteCreatorDialog auto-assignment")
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)

    def _simulate_lpc_export(dlg: LpcSpriteCreatorDialog) -> int:
        assert driver.context.project_root is not None
        exported = driver.context.project_root / "assets" / "sprites" / "hero_created.yaml"
        dlg.sprite_exported.emit(exported)
        dlg.accept()
        return int(LpcSpriteCreatorDialog.DialogCode.Accepted)

    with patch.object(LpcSpriteCreatorDialog, "exec", new=_simulate_lpc_export):
        driver.click_inspector_button(text_contains="Create Sprite")

    assert drawing.image == "assets/sprites/hero_created.yaml"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_object_sheet_picker_and_atomic_undo(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario G: Object-Sheet expansion in ScopedAssetPicker, backing suppression, and atomic Undo/Redo."""
    import yaml
    from PySide6.QtGui import QColor, QImage

    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    driver = designer_driver
    assert driver.context.project_root is not None
    objects_dir = driver.context.project_root / "assets" / "objects"
    objects_dir.mkdir(parents=True, exist_ok=True)

    # Create backing Object Sheet PNG, standalone PNG, and Object-Sheet Manifest
    sheet_img = QImage(64, 48, QImage.Format.Format_ARGB32)
    sheet_img.fill(QColor(200, 100, 40))
    sheet_img.save(str(objects_dir / "shop_sheet.png"))
    sheet_img.save(str(objects_dir / "standalone_prop.png"))
    (objects_dir / "shop_sheet.yaml").write_text(
        yaml.safe_dump(
            {
                "sheet_id": "shop_props",
                "image": "shop_sheet.png",
                "objects": {"barrel": {"x": 4, "y": 4, "width": 24, "height": 18}},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    driver.step("Step 1: Add static_img_object drawing using Object-Sheet item via AddDrawingDialog")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="shop_barrel",
        drawing_type="static_img_object",
        browse_select_contains="barrel",
    )
    created = driver.context.get_drawing(drawing_id="shop_barrel")
    assert isinstance(created, StaticImageDrawingModel)
    assert created.image == "assets/objects/shop_sheet.yaml"
    assert created.object_id == "barrel"

    driver.step("Step 2: Select drawing and switch to standalone image via ScopedAssetPicker, verifying suppression")
    driver.select_tree_item(item_id="shop_barrel")
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)
    assert w._visual_section._object_id_edit.text() == "barrel"

    picker_res = driver.browse_scoped_asset_from_inspector(select_contains="standalone_prop.png")
    items = picker_res["items"]
    assert isinstance(items, list)
    assert not any("shop_sheet.png" in item for item in items)
    assert any("barrel" in item and "shop_props" in item for item in items)

    updated = driver.context.get_drawing(drawing_id="shop_barrel")
    assert isinstance(updated, StaticImageDrawingModel)
    assert updated.image == "assets/objects/standalone_prop.png"
    assert updated.object_id is None

    driver.step("Step 3: Undo & Redo atomic (image, object_id) transition via live Undo/Redo actions")
    driver.undo()
    reverted = driver.context.get_drawing(drawing_id="shop_barrel")
    assert isinstance(reverted, StaticImageDrawingModel)
    assert reverted.image == "assets/objects/shop_sheet.yaml"
    assert reverted.object_id == "barrel"

    driver.redo()
    redone = driver.context.get_drawing(drawing_id="shop_barrel")
    assert isinstance(redone, StaticImageDrawingModel)
    assert redone.image == "assets/objects/standalone_prop.png"
    assert redone.object_id is None
