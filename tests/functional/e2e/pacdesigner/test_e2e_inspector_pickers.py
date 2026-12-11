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
