"""End-to-End tests for DSN-INSPECTOR Part B: drawables, drawbox, components, movement sections, and audio."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.movement.registry import default_movement_inspector_registry
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def _verify_static_transform_and_reset(*, driver: DesignerAppDriver, static_d: StaticImageDrawingModel) -> None:
    """Verify unified Position/Size editing, aspect-ratio lock, and Reset 1:1 Native Undo."""
    driver.edit_drawing_transform_in_inspector(pos_x=110, pos_y=42, width=160, lock_aspect=True)
    assert static_d.position.x == 110
    assert static_d.position.y == 42
    assert static_d.width == 160
    assert static_d.height == 90
    driver.edit_drawing_transform_in_inspector(reset_native=True)
    assert static_d.width is None
    assert static_d.height is None
    driver.undo()
    assert static_d.width == 160
    assert static_d.height == 90


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-013", hash="c8283")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-001-C-003", hash="23b62")
def test_inspector_drawing_visual_drawbox_obstacle_hotspot_and_perspective(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-003 Scenario D: Unified transform controls, aspect lock, Reset 1:1, obstacle, hotspot, perspective."""
    driver = designer_driver

    driver.step(
        "Step 1: Add static drawing via AddDrawingDialog and edit unified Position/Size + visual/obstacle fields"
    )
    driver.add_drawing_via_tree_context_menu(
        drawing_id="lamp_static",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    static_d = driver.context.get_drawing(drawing_id="lamp_static")
    assert isinstance(static_d, StaticImageDrawingModel)

    driver.select_tree_item(item_id="lamp_static")
    assert driver.get_active_inspector_class_name() == "DrawingInspector"
    _verify_static_transform_and_reset(driver=driver, static_d=static_d)

    labels = driver.edit_drawing_visual_and_obstacle(
        anchor_offset_y=12,
        elevation=18,
        blocks_movement=True,
        obstacle_depth=18,
        obstacle_width=44,
    )
    assert labels["id"] == "lamp_static"
    assert static_d.anchor_offset_y == 12
    assert static_d.elevation == 18
    assert static_d.blocks_movement is True
    assert static_d.obstacle_depth_y == 18
    assert static_d.obstacle_width == 44

    driver.step("Step 2: Attach embedded hotspot via '+ Add Component' menu and edit without polygon boundary")
    driver.trigger_add_component_action(action_text_contains="Hotspot")
    assert static_d.hotspot is not None
    driver.edit_drawing_hotspot_component(name="Bright Lamp", look_text="A bright lamp.")
    assert static_d.hotspot.name == "Bright Lamp"

    driver.step("Step 3: Configure DrawingPerspectiveSection 3-mode selector with global notice & Undo/Redo")
    driver.select_tree_item(item_id="environment")
    driver.edit_scene_perspective_in_inspector(enabled=True, y_near=100, scale_near=1.5, y_far=350, scale_far=0.6)

    anim_d = driver.context.scene.scenery.drawings[0]
    assert isinstance(anim_d, AnimatedSpriteDrawingModel)
    assert anim_d.id is not None
    driver.select_tree_item(item_id=anim_d.id)
    w_draw = driver.get_active_inspector_widget()
    assert isinstance(w_draw, DrawingInspector)
    assert w_draw._perspective_section._mode_combo.currentData() == "inherit"
    assert "Inheriting scene perspective" in w_draw._perspective_section._info_label.text()

    driver.edit_drawing_perspective(enabled=True, y_near=40, scale_near=1.2, y_far=300, scale_far=0.5)
    assert anim_d.perspective_scaling is not None
    assert anim_d.perspective_scaling.y_near == 40
    assert anim_d.perspective_scaling.scale_far == pytest.approx(0.5, abs=0.02)
    assert "Overrides scene global" in w_draw._perspective_section._info_label.text()

    driver.edit_drawing_perspective(enabled=False, mode="disabled")
    assert anim_d.perspective_scaling is None
    assert anim_d.is_inheriting_perspective is False
    assert "disabled" in w_draw._perspective_section._info_label.text().lower()
    driver.undo()
    assert anim_d.perspective_scaling is not None
    assert anim_d.is_inheriting_perspective is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
def test_inspector_drawing_audio_emitter_and_movement_sections(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003 Scenario E: Patrol/Ellipse movement editing, DrawingAudioSection lifecycle, and :audio focus."""
    driver = designer_driver

    drawing = driver.context.scene.scenery.drawings[0]
    assert isinstance(drawing, AnimatedSpriteDrawingModel)
    assert drawing.id is not None

    driver.step("Step 1: Verify MovementInspectorRegistry and edit PatrolMovementSection via live Qt widgets")
    assert "patrol" in default_movement_inspector_registry._factories
    assert "ellipse" in default_movement_inspector_registry._factories
    driver.select_tree_item(item_id=drawing.id)
    w = driver.get_active_inspector_widget()
    assert isinstance(w, DrawingInspector)
    assert not w._movement_box.isHidden()

    assert isinstance(drawing.movement, PatrolMovementConfig)
    wp_before = len(drawing.movement.waypoints)
    driver.edit_patrol_movement_in_inspector(mode="loop", add_waypoint=True)
    assert drawing.movement.mode == "loop"
    assert len(drawing.movement.waypoints) == wp_before + 1

    driver.step("Step 2: Attach, edit, focus (:audio), and remove DrawingAudioSection with atomic Undo")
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
    audio_w = driver.get_active_inspector_widget()
    assert isinstance(audio_w, DrawingInspector)
    assert not audio_w._audio_section.isHidden()

    driver.detach_drawing_audio_emitter()
    assert driver.context.get_drawing_audio_emitter(drawing_id=drawing.id) is None
    driver.undo()
    assert driver.context.get_drawing_audio_emitter(drawing_id=drawing.id) is not None

    driver.step("Step 3: Load scene with ellipse drawing and edit EllipseMovementSection via live Qt spinners")
    _verify_ellipse_movement_section(driver=driver)


def _verify_ellipse_movement_section(*, driver: DesignerAppDriver) -> None:
    """Load an ellipse-movement scene and edit EllipseMovementSection via live Qt spinners."""
    assert driver.context.project_root is not None
    ellipse_bundle = driver.context.project_root / "assets" / "scenes" / "room_ellipse"
    ellipse_bundle.mkdir(parents=True, exist_ok=True)
    ellipse_scene = ellipse_bundle / "scene.yaml"
    ellipse_scene.write_text(
        "id: room_ellipse\n"
        "name: Ellipse Room\n"
        "scenery:\n"
        "  background_image: assets/backgrounds/room_test.png\n"
        "  drawings:\n"
        "    - id: bird_1\n"
        "      type: animated_sprite\n"
        "      image: assets/sprites/manifests/barrel_manifest.yaml\n"
        "      movement:\n"
        "        type: ellipse\n"
        "        center: [160, 90]\n"
        "        radius_x: 40\n"
        "        radius_y: 20\n"
        "player:\n"
        "  start_point: [50, 50]\n"
        "  walkboxes:\n  - id: main\n    polygon: [[10, 10], [100, 10], [100, 100], [10, 100]]\n"
        "hotspots: []\n",
        encoding="utf-8",
    )
    driver.context.load_scene(path=ellipse_scene)
    ellipse_d = driver.context.get_drawing(drawing_id="bird_1")
    assert ellipse_d is not None
    driver.select_tree_item(item_id="bird_1")
    driver.edit_ellipse_movement_in_inspector(
        center_x=240,
        center_y=180,
        radius_x=75,
        radius_y=35,
        drift=6,
    )
    assert isinstance(ellipse_d.movement, EllipseMovementConfig)
    assert ellipse_d.movement.center.x == 240
    assert ellipse_d.movement.center.y == 180
    assert ellipse_d.movement.radius_x == 75
    assert ellipse_d.movement.radius_y == 35
    assert ellipse_d.movement.elevation_drift == 6


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-011", hash="3e1d5")
def test_inspector_drawing_draw_shadow_default_false_and_undo(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003: DrawingInspector Render drop shadow defaults inherited (False) and commits atomic undo/redo."""
    driver = designer_driver

    driver.step("Step 1: Add animated drawing and verify draw_shadow defaults to None (effective False)")
    _verify_ellipse_movement_section(driver=driver)
    bird = driver.context.get_drawing(drawing_id="bird_1")
    assert bird is not None
    assert isinstance(bird, AnimatedSpriteDrawingModel)
    assert bird.draw_shadow is None

    driver.step("Step 2: Toggle Render drop shadow checkbox via DrawingInspector and verify Undo/Redo")
    driver.set_drawing_draw_shadow(enabled=True)
    assert bird.draw_shadow is True
    driver.undo()
    assert bird.draw_shadow is None
    driver.redo()
    assert bird.draw_shadow is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-012", hash="88d6f")
def test_inspector_drawing_manifest_defaults_override_reset_and_save(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-003: DrawingVisualSection inherits manifest defaults, overrides, resets, and saves cleanly."""
    import yaml

    from pacdesigner.state.scene_io import SceneIO

    driver = designer_driver
    assert driver.context.project_root is not None
    manifest_dir = driver.context.project_root / "assets" / "shared" / "sprites" / "bird"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    (manifest_dir / "bird.yaml").write_text(
        "sprite_id: bird\n"
        "image: bird.png\n"
        "frame_size:\n  width: 32\n  height: 32\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 8\n  elevation: 55\n",
        encoding="utf-8",
        newline="\n",
    )

    driver.step("Step 1: Load animated drawing referencing manifest with defaults and verify (Inherited) state")
    _verify_ellipse_movement_section(driver=driver)
    bird = driver.context.get_drawing(drawing_id="bird_1")
    assert isinstance(bird, AnimatedSpriteDrawingModel)
    bird.image = "shared/sprites/bird/bird.yaml"
    driver.select_tree_item(item_id="player")
    driver.select_tree_item(item_id="bird_1")
    assert driver.get_drawing_visual_display_state() == (True, 8, 55, "(Inherited)", "(Inherited)", "(Inherited)")

    driver.step("Step 2: Override draw_shadow=False and elevation=0, verify YAML persists explicit overrides only")
    driver.set_drawing_draw_shadow(enabled=False)
    driver.edit_drawing_vertical_offsets(elevation=0)
    assert driver.get_drawing_visual_display_state() == (False, 8, 0, "(Override)", "(Inherited)", "(Override)")

    out_yaml = driver.context.project_root / "test_drawing_overrides.yaml"
    SceneIO.save_scene(scene=driver.context.scene, target_path=out_yaml)
    saved_bird = next(
        d for d in yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["scenery"]["drawings"] if d["id"] == "bird_1"
    )
    assert saved_bird["draw_shadow"] is False
    assert saved_bird["elevation"] == 0
    assert "anchor_offset_y" not in saved_bird

    driver.step("Step 3: Click Reset buttons to restore None inheritance and verify undo/redo and clean YAML")
    driver.reset_drawing_visual_override(field="draw_shadow")
    driver.reset_drawing_visual_override(field="elevation")
    assert (bird.draw_shadow, bird.elevation) == (None, None)
    assert driver.get_drawing_visual_display_state() == (True, 8, 55, "(Inherited)", "(Inherited)", "(Inherited)")

    SceneIO.save_scene(scene=driver.context.scene, target_path=out_yaml)
    saved_after = next(
        d for d in yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["scenery"]["drawings"] if d["id"] == "bird_1"
    )
    assert "draw_shadow" not in saved_after
    assert "elevation" not in saved_after

    driver.undo()
    assert bird.elevation == 0


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-003", hash="b0cfa")
def test_inspector_drawing_obstacle_live_preview_undo_and_static_elevation(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-003: Verify obstacle undo/redo and static_image ground anchor invariance under elevation."""
    driver = designer_driver

    driver.step("Step 1: Add static drawing and configure drawbox, elevation, and obstacle footprint")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="crate_elev",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    static_d = driver.context.get_drawing(drawing_id="crate_elev")
    assert isinstance(static_d, StaticImageDrawingModel)

    driver.select_tree_item(item_id="crate_elev")
    driver.edit_drawing_transform_in_inspector(pos_x=70, pos_y=42, width=100, height=100, lock_aspect=False)
    driver.edit_drawing_visual_and_obstacle(
        anchor_offset_y=12,
        elevation=24,
        blocks_movement=True,
        obstacle_depth=22,
        obstacle_width=48,
    )

    driver.step("Step 2: Verify ground anchor ignores elevation and obstacle width supports atomic Undo/Redo")
    assert driver.get_drawable_ground_y(drawing_id="crate_elev") == pytest.approx(42.0)
    driver.undo()
    assert static_d.obstacle_width is None
    driver.redo()
    assert static_d.obstacle_width == 48


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-004", hash="46ff9")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-005", hash="91210")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-006", hash="d7742")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-008", hash="4c83f")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-003", hash="56cce")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-004", hash="46a53")
def test_inspector_embedded_hotspot_actions_metadata_and_undo(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-003: Author embedded Hotspot metadata and actions with autocomplete and Undo/Redo."""
    import yaml

    from pacdesigner.state.scene_io import SceneIO
    from pacframework.core.navigation.pixel_geometry import PixelPoint

    driver = designer_driver

    driver.step("Step 1: Add drawing with embedded Hotspot and edit full metadata")
    driver.add_drawing_via_tree_context_menu(
        drawing_id="sign_prop",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    driver.select_tree_item(item_id="sign_prop")
    driver.trigger_add_component_action(action_text_contains="Hotspot")
    driver.edit_hotspot_metadata_in_inspector(
        name="Wooden Sign",
        name_key="scene.sign.name",
        walk_to_enabled=True,
        walk_to=(120, 60),
        enabled=False,
        visible_if="has_lantern",
    )
    drawing = driver.context.get_drawing(drawing_id="sign_prop")
    assert drawing is not None
    assert drawing.hotspot is not None
    assert (drawing.hotspot.name, drawing.hotspot.name_key, drawing.hotspot.enabled, drawing.hotspot.visible_if) == (
        "Wooden Sign",
        "scene.sign.name",
        False,
        "has_lantern",
    )
    assert drawing.hotspot.walk_to == PixelPoint(x=120, y=60)

    driver.step("Step 2: Add/edit/remove actions with QCompleter suggestions and verify Undo/Redo + YAML save")
    driver.add_hotspot_action_in_inspector(verb="look", payload="ink:inspect_sign")
    assert "ink:" in driver.get_hotspot_action_completer_items(verb="look")
    assert drawing.hotspot.actions["look"] == "ink:inspect_sign"

    driver.remove_hotspot_action_in_inspector(verb="look")
    assert "look" not in drawing.hotspot.actions
    driver.undo()
    assert drawing.hotspot.actions["look"] == "ink:inspect_sign"

    driver.edit_hotspot_metadata_in_inspector(walk_to_enabled=False, visible_if="")
    assert drawing.hotspot.walk_to is None
    assert drawing.hotspot.visible_if is None

    assert driver.context.project_root is not None
    out_yaml = driver.context.project_root / "test_embedded_hotspot_actions.yaml"
    SceneIO.save_scene(scene=driver.context.scene, target_path=out_yaml)
    saved_d = next(
        d for d in yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["scenery"]["drawings"] if d["id"] == "sign_prop"
    )
    assert saved_d["hotspot"]["actions"]["look"] == "ink:inspect_sign"
    assert "walk_to" not in saved_d["hotspot"]
    assert "visible_if" not in saved_d["hotspot"]
