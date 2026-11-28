"""End-to-End tests for DSN-INSPECTOR Part A: context switching, polygon table, environment, entrances, and layers."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.scene.models import SceneAudioConfig, SceneAudioTrackModel, SceneryLayerModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_context_switching_walkbox_and_polygon_detail(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario A: InspectorPanel switching, in-place refresh, and CoordinateListWidget."""
    driver = designer_driver

    driver.step("Step 1: Verify empty placeholder and dynamic form mounting across selections")
    assert "Select an entity" in driver.get_empty_inspector_placeholder_text()
    driver.select_tree_item(item_id="walkbox")
    assert driver.get_active_inspector_class_name() == "WalkboxInspector"
    walkbox_inspector_ref = driver.get_active_inspector_widget()

    driver.step("Step 2: Verify spinbox instance preservation on in-place coordinate updates")
    spin_ids_before = driver.get_coordinate_list_spinbox_ids()
    driver.edit_coordinate_row_in_inspector(row=0, x=25, y=30)
    assert driver.get_active_inspector_widget() is walkbox_inspector_ref
    assert driver.get_coordinate_list_spinbox_ids() == spin_ids_before
    assert driver.get_walkbox_coordinates()[0] == (25.0, 30.0)

    driver.step("Step 3: Canvas vertex selection highlights row; add, reorder, and delete points")
    driver.context.vertex_selected.emit(2)
    assert driver.get_selected_coordinate_list_row() == 2

    driver.add_polygon_point_in_inspector()
    assert len(driver.get_walkbox_coordinates()) == 5
    before_move = driver.get_walkbox_coordinates()
    driver.move_polygon_point_up_in_inspector(row=1)
    assert driver.get_walkbox_coordinates()[0] == before_move[1]
    driver.delete_polygon_point_in_inspector(row=4)
    assert len(driver.get_walkbox_coordinates()) == 4

    hs_id = driver.context.scene.hotspots[0].id
    driver.select_tree_item(item_id=f"hotspot:{hs_id}")
    assert driver.get_active_inspector_class_name() == "HotspotInspector"
    drawing_id = driver.context.scene.scenery.drawings[0].id
    assert drawing_id is not None
    driver.select_tree_item(item_id=drawing_id)
    assert driver.get_active_inspector_class_name() == "DrawingInspector"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_hotspot_environment_world_bounds_and_audio(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario B: Hotspot, Environment/WorldBounds, and AudioInspector with Undo/Redo."""
    driver = designer_driver

    driver.step("Step 1: Edit hotspot name & walk_to in HotspotInspector with Undo/Redo")
    hs = driver.context.scene.hotspots[0]
    driver.select_tree_item(item_id=f"hotspot:{hs.id}")
    driver.edit_hotspot_in_inspector(name="Tavern Gate", walk_to_x=140, walk_to_y=95)
    assert hs.name == "Tavern Gate"
    assert hs.walk_to is not None
    assert (hs.walk_to.x, hs.walk_to.y) == (140, 95)
    driver.undo()
    assert hs.walk_to.y != 95

    driver.step("Step 2: Edit world_bounds in EnvironmentInspector with Undo/Redo")
    driver.select_tree_item(item_id="background")
    assert driver.get_active_inspector_class_name() == "EnvironmentInspector"
    driver.edit_world_bounds_in_inspector(width=2560, height=1200)
    assert driver.context.scene.scenery.world_bounds is not None
    assert driver.context.scene.scenery.world_bounds.width == 2560
    assert driver.context.scene.scenery.world_bounds.height == 1200
    driver.undo()
    assert driver.context.scene.scenery.world_bounds is None or driver.context.scene.scenery.world_bounds.height != 1200

    driver.step("Step 3: Edit BGM volume, loop, and fade-in in AudioInspector")
    driver.context.scene.audio = SceneAudioConfig(music=SceneAudioTrackModel(file="assets/audio/bgm.ogg"))
    driver.select_tree_item(item_id="audio")
    assert driver.get_active_inspector_class_name() == "AudioInspector"
    driver.edit_audio_in_inspector(music_volume=0.45, music_loop=False, fade_in=1.5)
    assert driver.context.scene.audio is not None
    music = driver.context.scene.audio.music
    assert music is not None
    assert music.volume == pytest.approx(0.45, abs=0.02)
    assert music.loop is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-012")
def test_inspector_entrances_and_parallax_layer_editing(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-012 Scenario C: EntrancesInspector, EntranceDetailInspector, and LayerInspector."""
    driver = designer_driver

    driver.step("Step 1: Add entrance in EntrancesInspector and edit via EntranceDetailInspector")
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

    driver.step("Step 2: Select parallax layer and edit z_index & scroll_factor_x in LayerInspector")
    driver.context.scene.scenery.layers.append(SceneryLayerModel(id="far_bg", image="", z_index=-10))
    driver.context.scene_structure_changed.emit()
    driver.select_tree_item(item_id="layer:far_bg")
    assert driver.get_active_inspector_class_name() == "LayerInspector"
    driver.edit_layer_in_inspector(z_index=-25, scroll_x=0.35)
    layer = next(ly for ly in driver.context.scene.scenery.layers if ly.id == "far_bg")
    assert layer.z_index == -25
    assert layer.scroll_factor_x == pytest.approx(0.35, abs=0.02)
    driver.undo()
    layer_after = next(ly for ly in driver.context.scene.scenery.layers if ly.id == "far_bg")
    assert layer_after.scroll_factor_x != pytest.approx(0.35, abs=0.02)
