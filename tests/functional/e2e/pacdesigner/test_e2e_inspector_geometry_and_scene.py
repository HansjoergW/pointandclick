"""End-to-End tests for DSN-INSPECTOR Part A: context switching, polygon table, environment, entrances, and layers."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


def _verify_walkbox_min_vertex_guard(*, driver: DesignerAppDriver) -> None:
    """Delete vertices down to 3 and confirm the min-vertex guard disables further deletion."""
    while len(driver.get_walkbox_coordinates()) > 3:
        assert driver.delete_walkbox_vertex_in_inspector(index=len(driver.get_walkbox_coordinates()) - 1) is True
    assert len(driver.get_walkbox_coordinates()) == 3
    assert driver.delete_walkbox_vertex_in_inspector(index=0) is False
    driver.undo()
    assert len(driver.get_walkbox_coordinates()) == 4


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_context_switching_walkbox_and_polygon_detail(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario A: InspectorPanel switching, in-place refresh, real vertex click sync, and min-vertex."""
    driver = designer_driver

    driver.step("Step 1: Verify empty placeholder and dynamic form mounting across selections")
    assert "Select an entity" in driver.get_empty_inspector_placeholder_text()
    driver.select_tree_item(item_id="walkbox:main")
    assert driver.get_active_inspector_class_name() == "WalkboxInspector"
    walkbox_inspector_ref = driver.get_active_inspector_widget()

    driver.step("Step 2: Verify spinbox instance preservation on in-place coordinate edits & Undo")
    spin_ids_before = driver.get_coordinate_list_spinbox_ids()
    original_v0 = driver.get_walkbox_coordinates()[0]
    driver.edit_coordinate_row_in_inspector(row=0, x=25, y=30)
    assert driver.get_active_inspector_widget() is walkbox_inspector_ref
    assert driver.get_coordinate_list_spinbox_ids() == spin_ids_before
    assert driver.get_walkbox_coordinates()[0] == (25.0, 30.0)
    driver.undo()
    driver.undo()
    assert driver.get_walkbox_coordinates()[0] == original_v0

    driver.step("Step 3: Real EditorPane vertex click syncs CoordinateListWidget; add, reorder, delete & min-vertex")
    driver.select_vertices(indices=[2])
    assert driver.get_selected_coordinate_list_row() == 2

    driver.add_polygon_point_in_inspector()
    assert len(driver.get_walkbox_coordinates()) == 5
    before_move = driver.get_walkbox_coordinates()
    driver.move_polygon_point_up_in_inspector(row=1)
    assert driver.get_walkbox_coordinates()[0] == before_move[1]
    driver.delete_polygon_point_in_inspector(row=4)
    assert len(driver.get_walkbox_coordinates()) == 4
    _verify_walkbox_min_vertex_guard(driver=driver)


def _verify_global_perspective_and_player_modes(*, driver: DesignerAppDriver) -> None:
    """Configure Scene Global Perspective Scaling and verify PlayerInspector 3-mode selector & info notices."""
    from pacdesigner.inspector.player.player_inspector import PlayerInspector

    driver.edit_scene_perspective_in_inspector(enabled=True, y_near=80, scale_near=1.5, y_far=360, scale_far=0.6)
    assert driver.context.scene.scenery.perspective_scaling is not None
    assert driver.context.scene.scenery.perspective_scaling.y_near == 80
    driver.undo()
    assert driver.context.scene.scenery.perspective_scaling is not None
    driver.redo()
    assert driver.context.scene.scenery.perspective_scaling.scale_far == pytest.approx(0.6, abs=0.02)

    driver.select_tree_item(item_id="player")
    player_w = driver.get_active_inspector_widget()
    assert isinstance(player_w, PlayerInspector)
    assert player_w._perspective_mode_combo.currentData() == "inherit"
    assert "Inheriting scene perspective" in player_w._perspective_info_label.text()
    driver.edit_player_in_inspector(perspective_mode="custom", y_near=60, scale_near=1.2)
    assert "Overrides scene global" in player_w._perspective_info_label.text()
    driver.edit_player_in_inspector(perspective_mode="disabled")
    assert driver.context.scene.player.is_inheriting_perspective is False
    assert "disabled" in player_w._perspective_info_label.text().lower()
    driver.undo()
    assert driver.context.scene.player.perspective_scaling is not None


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_hotspot_environment_world_bounds_and_audio(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario B: Hotspot polygon & fields, Environment/WorldBounds, and AudioInspector BGM + Ambience."""
    driver = designer_driver

    driver.step("Step 1: Edit hotspot name, walk_to, and polygon coordinate list in HotspotInspector with Undo")
    hs = driver.context.scene.hotspots[0]
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    assert driver.get_active_inspector_class_name() == "HotspotInspector"
    driver.edit_hotspot_in_inspector(name="Tavern Gate", walk_to_x=140, walk_to_y=95)
    assert hs.name == "Tavern Gate"
    assert hs.walk_to is not None
    assert (hs.walk_to.x, hs.walk_to.y) == (140, 95)
    assert hs.polygon is not None
    initial_poly_len = len(hs.polygon.vertices)
    driver.add_polygon_point_in_inspector()
    assert len(hs.polygon.vertices) == initial_poly_len + 1
    driver.undo()
    assert len(hs.polygon.vertices) == initial_poly_len

    driver.step(
        "Step 2: Edit world_bounds in SceneEnvironmentInspector with toggle + Undo/Redo, verify Background clean"
    )
    driver.select_tree_item(item_id="background")
    assert driver.get_active_inspector_class_name() == "EnvironmentInspector"
    driver.select_tree_item(item_id="environment")
    assert driver.get_active_inspector_class_name() == "SceneEnvironmentInspector"
    driver.edit_world_bounds_in_inspector(width=2560, height=1200)
    assert driver.context.scene.scenery.world_bounds is not None
    assert driver.context.scene.scenery.world_bounds.width == 2560
    assert driver.context.scene.scenery.world_bounds.height == 1200
    driver.toggle_custom_world_bounds_in_inspector(enabled=False)
    assert driver.context.scene.scenery.world_bounds is None
    driver.undo()
    assert driver.context.scene.scenery.world_bounds is not None
    assert driver.context.scene.scenery.world_bounds.width == 2560
    assert driver.context.scene.scenery.world_bounds.height == 1200

    driver.step("Step 2b: Configure Scene Global Perspective Scaling and verify PlayerInspector 3-mode notice")
    _verify_global_perspective_and_player_modes(driver=driver)

    driver.step("Step 3: Edit BGM and Ambience volume, loop, and fade-in in AudioInspector")
    driver.select_tree_item(item_id="audio")
    assert driver.get_active_inspector_class_name() == "AudioInspector"
    driver.browse_audio_from_inspector(channel="music")
    driver.browse_audio_from_inspector(channel="ambience")
    driver.edit_audio_in_inspector(
        music_volume=0.45,
        music_loop=False,
        fade_in=1.5,
        ambience_volume=0.35,
        ambience_fade=2.0,
    )
    assert driver.context.scene.audio is not None
    music = driver.context.scene.audio.music
    ambience = driver.context.scene.audio.ambience
    assert music is not None
    assert music.volume == pytest.approx(0.45, abs=0.02)
    assert music.loop is False
    assert music.fade_in_sec == pytest.approx(1.5, abs=0.02)
    assert ambience is not None
    assert ambience.volume == pytest.approx(0.35, abs=0.02)
    assert ambience.fade_in_sec == pytest.approx(2.0, abs=0.02)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_entrances_and_parallax_layer_editing(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario C: EntrancesInspector, EntranceDetailInspector, and all LayerInspector fields."""
    driver = designer_driver

    driver.step("Step 1: Add entrance in EntrancesInspector and edit via EntranceDetailInspector with Undo")
    driver.select_tree_item(item_id="entrances")
    assert driver.get_active_inspector_class_name() == "EntrancesInspector"
    driver.add_entrance_in_inspector(entrance_id="gate")
    assert driver.context.scene.player is not None
    assert driver.context.scene.player.entrances is not None
    assert "gate" in driver.context.scene.player.entrances

    driver.select_tree_item(item_id="entrance:gate")
    assert driver.get_active_inspector_class_name() == "EntranceDetailInspector"
    id_text = driver.edit_entrance_detail_in_inspector(x=220, y=130, direction="left")
    assert "gate" in id_text
    assert driver.context.scene.player.entrances["gate"].position.x == 220
    assert driver.context.scene.player.entrances["gate"].direction == "left"
    driver.undo()
    assert driver.context.scene.player.entrances["gate"].direction != "left"

    driver.step("Step 2: Add parallax layer via QMenu and edit all LayerInspector fields + Scale/Keep Aspect Ratio")
    driver.add_layer_via_tree_context_menu()
    layer_id = driver.context.scene.scenery.layers[-1].id
    driver.select_tree_item(item_id=f"layer:{layer_id}")
    assert driver.get_active_inspector_class_name() == "LayerInspector"
    driver.edit_layer_in_inspector(
        z_index=-25,
        scroll_x=0.35,
        scroll_y=0.5,
        offset_x=12,
        offset_y=-8,
        keep_aspect_ratio=True,
        scale_x=2.0,
        repeat_x=True,
        repeat_y=False,
    )
    layer = next(ly for ly in driver.context.scene.scenery.layers if ly.id == layer_id)
    assert layer.z_index == -25
    assert layer.scroll_factor_x == pytest.approx(0.35, abs=0.02)
    assert layer.scroll_factor_y == pytest.approx(0.5, abs=0.02)
    assert layer.offset_x == 12
    assert layer.offset_y == -8
    assert layer.scale_x == pytest.approx(2.0, abs=0.02)
    assert layer.scale_y == pytest.approx(2.0, abs=0.02)
    assert layer.repeat_x is True
    assert layer.repeat_y is False
    driver.undo()
    layer_after = next(ly for ly in driver.context.scene.scenery.layers if ly.id == layer_id)
    assert layer_after.repeat_x is False
    driver.undo()
    layer_unscaled = next(ly for ly in driver.context.scene.scenery.layers if ly.id == layer_id)
    assert layer_unscaled.scale_x == pytest.approx(1.0, abs=0.02)
    assert layer_unscaled.scale_y == pytest.approx(1.0, abs=0.02)


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-005", hash="379ce")
def test_inspector_player_draw_shadow_default_false_and_undo(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012: PlayerInspector Render drop shadow defaults inherited (False) and supports atomic undo/redo."""
    driver = designer_driver

    driver.step("Step 1: Select player in hierarchy tree and verify draw_shadow defaults to None")
    driver.select_tree_item(item_id="player")
    assert driver.get_active_inspector_class_name() == "PlayerInspector"
    assert driver.context.scene.player.draw_shadow is None

    driver.step("Step 2: Toggle Render drop shadow in PlayerInspector and verify Undo/Redo")
    driver.edit_player_in_inspector(draw_shadow=True)
    assert driver.context.scene.player.draw_shadow is True
    driver.undo()
    assert driver.context.scene.player.draw_shadow is None
    driver.redo()
    assert driver.context.scene.player.draw_shadow is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-006", hash="2c2fd")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-007", hash="3e8f2")
def test_inspector_player_offsets_and_manifest_inherit_override_reset(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012: PlayerInspector edits anchor_offset_y/elevation and inherits/resets manifest defaults."""
    import yaml

    from pacdesigner.state.scene_io import SceneIO

    driver = designer_driver
    assert driver.context.project_root is not None
    player_dir = driver.context.project_root / "assets" / "shared" / "sprites" / "player"
    player_dir.mkdir(parents=True, exist_ok=True)
    (player_dir / "player.yaml").write_text(
        "sprite_id: player\n"
        "image: player.png\n"
        "frame_size:\n  width: 64\n  height: 64\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 10\n  elevation: 20\n",
        encoding="utf-8",
        newline="\n",
    )

    driver.step("Step 1: Select player and verify inherited manifest defaults are displayed")
    driver.select_tree_item(item_id="player")
    assert driver.get_player_visual_display_state() == (True, 10, 20, "(Inherited)", "(Inherited)", "(Inherited)")

    driver.step("Step 2: Override draw_shadow, anchor_offset_y, and elevation and verify YAML persistence")
    driver.edit_player_in_inspector(draw_shadow=False, anchor_offset_y=0, elevation=35)
    assert driver.get_player_visual_display_state() == (False, 0, 35, "(Override)", "(Override)", "(Override)")

    out_yaml = driver.context.project_root / "test_player_overrides.yaml"
    SceneIO.save_scene(scene=driver.context.scene, target_path=out_yaml)
    saved_player = yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["player"]
    assert saved_player["draw_shadow"] is False
    assert saved_player["anchor_offset_y"] == 0
    assert saved_player["elevation"] == 35

    driver.step("Step 3: Reset all three overrides to inherited and verify undo/redo and clean YAML")
    driver.reset_player_visual_override(field="draw_shadow")
    driver.reset_player_visual_override(field="anchor_offset_y")
    driver.reset_player_visual_override(field="elevation")
    assert (
        driver.context.scene.player.draw_shadow,
        driver.context.scene.player.anchor_offset_y,
        driver.context.scene.player.elevation,
    ) == (None, None, None)
    assert driver.get_player_visual_display_state() == (True, 10, 20, "(Inherited)", "(Inherited)", "(Inherited)")

    SceneIO.save_scene(scene=driver.context.scene, target_path=out_yaml)
    saved_after = yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["player"]
    assert "draw_shadow" not in saved_after
    assert "anchor_offset_y" not in saved_after
    assert "elevation" not in saved_after

    driver.undo()
    assert driver.context.scene.player.elevation == 35
    driver.redo()
    assert driver.context.scene.player.elevation is None


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-004", hash="46ff9")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-005", hash="91210")
@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-006", hash="d7742")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-003", hash="56cce")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-004", hash="46a53")
def test_inspector_standalone_hotspot_actions_metadata_and_undo(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-012: Author standalone Hotspot metadata and actions CRUD with autocomplete and Undo/Redo."""
    driver = designer_driver

    driver.step("Step 1: Select standalone Hotspot and edit name_key, walk_to toggle, enabled, and visible_if")
    hs = driver.context.scene.hotspots[0]
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    driver.edit_hotspot_metadata_in_inspector(
        name="Tavern Door",
        name_key="scene.door.name",
        walk_to_enabled=False,
        enabled=False,
        visible_if="!door_sealed",
    )
    assert (hs.name, hs.name_key, hs.walk_to, hs.enabled, hs.visible_if) == (
        "Tavern Door",
        "scene.door.name",
        None,
        False,
        "!door_sealed",
    )

    driver.step("Step 2: Add, edit, and remove actions with payload autocomplete and verify Undo/Redo")
    driver.add_hotspot_action_in_inspector(verb="use", payload="change_scene:room_alley")
    assert "change_scene:" in driver.get_hotspot_action_completer_items(verb="use")
    assert hs.actions["use"] == "change_scene:room_alley"

    driver.remove_hotspot_action_in_inspector(verb="use")
    assert "use" not in hs.actions

    driver.undo()
    assert hs.actions["use"] == "change_scene:room_alley"
    driver.redo()
    assert "use" not in hs.actions
