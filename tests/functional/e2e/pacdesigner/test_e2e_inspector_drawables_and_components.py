"""End-to-End tests for DSN-INSPECTOR Part B: drawables, components, audio emitter, perspective, and pickers."""

from unittest.mock import patch

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.movement.registry import default_movement_inspector_registry
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_drawing_visual_obstacle_hotspot_and_perspective(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario D: Drawing visual, drawbox aspect, obstacle, hotspot, and perspective scaling."""
    driver = designer_driver

    driver.step("Step 1: Add a static drawing with drawbox and verify visual & obstacle editing")
    static_d = StaticImageDrawingModel(
        id="lamp_static",
        image="assets/backgrounds/room_test.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
    )
    driver.context.scene.scenery.drawings.append(static_d)
    driver.context.scene_structure_changed.emit()

    driver.select_tree_item(item_id="lamp_static")
    assert driver.get_active_inspector_class_name() == "DrawingInspector"
    labels = driver.edit_drawing_visual_and_obstacle(
        ground_offset=-12,
        blocks_movement=True,
        obstacle_depth=18,
        obstacle_width=44,
    )
    assert labels["id"] == "lamp_static"
    assert static_d.ground_offset == -12
    assert static_d.blocks_movement is True
    assert static_d.obstacle_depth_y == 18
    assert static_d.obstacle_width == 44

    driver.step("Step 2: Attach and edit embedded hotspot component without polygon boundary")
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)
    w._on_add_component(component_type="hotspot")
    assert static_d.hotspot is not None
    driver.edit_drawing_hotspot_component(name="Bright Lamp", look_text="A bright lamp.")
    assert static_d.hotspot.name == "Bright Lamp"

    driver.step("Step 3: Configure DrawingPerspectiveSection on animated drawing with Undo/Redo")
    anim_d = driver.context.scene.scenery.drawings[0]
    assert isinstance(anim_d, AnimatedSpriteDrawingModel)
    assert anim_d.id is not None
    driver.select_tree_item(item_id=anim_d.id)
    driver.edit_drawing_perspective(enabled=True, y_near=40, scale_near=1.2, y_far=300, scale_far=0.5)
    assert anim_d.perspective_scaling is not None
    assert anim_d.perspective_scaling.y_near == 40
    assert anim_d.perspective_scaling.scale_far == pytest.approx(0.5, abs=0.02)
    driver.undo()
    assert anim_d.perspective_scaling is None or anim_d.perspective_scaling.scale_far != pytest.approx(0.5)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_drawing_audio_emitter_and_movement_registry(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario E: DrawingAudioSection lifecycle/two-tier undo, :audio focus, and movement registry."""
    driver = designer_driver

    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None

    driver.step("Step 1: Verify MovementInspectorRegistry resolves patrol & ellipse sections dynamically")
    assert "patrol" in default_movement_inspector_registry._factories
    assert "ellipse" in default_movement_inspector_registry._factories

    driver.select_tree_item(item_id=drawing.id)
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)
    assert not w._movement_box.isHidden()

    driver.step("Step 2: Attach, edit, and focus DrawingAudioSection with atomic Undo/Redo")
    driver.attach_and_edit_drawing_audio_emitter(
        emitter_id="sfx_barrel",
        min_dist=60,
        max_dist=320,
        volume=0.75,
        attenuation="exponential",
        loop=False,
        panning=False,
    )
    emitter = driver.context.get_drawing_audio_emitter(drawing_id=drawing.id)
    assert emitter is not None
    assert emitter.id == "sfx_barrel"
    assert emitter.min_distance == 60
    assert emitter.max_distance == 320
    assert emitter.attenuation_model == "exponential"
    assert emitter.loop is False
    assert emitter.enable_panning is False

    driver.select_tree_item(item_id=f"{drawing.id}:audio")
    assert driver.get_active_inspector_class_name() == "DrawingInspector"

    driver.detach_drawing_audio_emitter()
    assert driver.context.get_drawing_audio_emitter(drawing_id=drawing.id) is None
    driver.undo()
    assert driver.context.get_drawing_audio_emitter(drawing_id=drawing.id) is not None

    driver.step("Step 3: Switch drawing movement to ellipse and verify EllipseMovementSection mounts")
    assert isinstance(drawing, AnimatedSpriteDrawingModel)
    drawing.movement = EllipseMovementConfig(center=PixelPoint(x=50, y=50), radius_x=30, radius_y=15)
    driver.context.drawing_changed.emit(drawing.id)
    w_after = driver.get_active_inspector_widget()
    assert isinstance(w_after, DrawingInspector)
    assert not w_after._movement_box.isHidden()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_scoped_asset_audio_and_spritesheet_pickers(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario F: ScopedAssetPicker, AudioPreviewPicker, SpriteSheetPicker, and Create Sprite button."""
    driver = designer_driver

    driver.step("Step 1: Verify ScopedAssetPicker, AudioPreviewPicker, and SpriteSheetPicker scoping & previews")
    picker_info = driver.inspect_scoped_pickers()
    assert "room_test.png" in picker_info["bg_items"]  # type: ignore[operator]
    assert picker_info["has_audio_play"] is True
    assert any("barrel_manifest.yaml" in s for s in picker_info["sprite_items"])  # type: ignore[arg-type]
    assert picker_info["has_sprite_preview"] is True

    driver.step("Step 2: Verify Create Sprite button on animated DrawingInspector launches LpcSpriteCreatorDialog")
    drawing = driver.context.scene.scenery.drawings[0]
    assert drawing.id is not None
    driver.select_tree_item(item_id=drawing.id)
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)
    with patch("pacdesigner.sprite_creator.dialog.LpcSpriteCreatorDialog") as mock_dlg_cls:
        mock_dlg_cls.return_value.exec.return_value = 0
        w._visual_section._create_sprite_btn.click()
        mock_dlg_cls.assert_called_once()
