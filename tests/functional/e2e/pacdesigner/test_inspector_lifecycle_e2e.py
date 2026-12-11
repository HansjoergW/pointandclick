"""End-to-End tests for DSN-INSPECTOR lifecycle: environment, player, entrances, components, and focus."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.inspector.environment.audio_inspector import AudioInspector
from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
from pacdesigner.inspector.movement.registry import default_movement_inspector_registry
from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.inspector.player.player_inspector import PlayerInspector


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-003")
@pytest.mark.feature("F-DSN-INSPECTOR-004", hash="f7401")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-004", hash="37f74")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-005", hash="ad331")
@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-007", hash="b7d1a")
@pytest.mark.feature("F-DSN-INSPECTOR-008", hash="b391b")
@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
def test_e2e_inspector_lifecycle_and_editing(designer_driver: DesignerAppDriver) -> None:
    """Verify UC-DSN-003: Live UI Inspector switching, Player/Entrances editing, and Component Undo/Redo."""
    driver = designer_driver

    driver.step("Step 1: Verify MovementInspectorRegistry and Environment background/foreground")
    assert "patrol" in default_movement_inspector_registry._factories
    assert "ellipse" in default_movement_inspector_registry._factories

    driver.select_tree_item(item_id="background")
    env_w = driver.get_active_inspector_widget()
    assert isinstance(env_w, EnvironmentInspector)
    assert env_w._target_layer == "background"
    assert env_w._dims_label.text() != "N/A"

    driver.select_tree_item(item_id="foreground")
    fg_w = driver.get_active_inspector_widget()
    assert isinstance(fg_w, EnvironmentInspector)
    assert fg_w._target_layer == "foreground"

    driver.step("Step 2: Verify AudioInspector, PlayerInspector edits, and EntrancesInspector add/delete")
    driver.select_tree_item(item_id="audio")
    audio_w = driver.get_active_inspector_widget()
    assert isinstance(audio_w, AudioInspector)
    assert audio_w._music_group is not None
    assert audio_w._ambience_group is not None

    driver.select_tree_item(item_id="player")
    player_w = driver.get_active_inspector_widget()
    assert isinstance(player_w, PlayerInspector)
    driver.edit_player_in_inspector(
        start_x=180,
        start_y=120,
        perspective_enabled=True,
        y_near=60,
        scale_near=1.15,
        y_far=380,
        scale_far=0.55,
    )
    assert driver.context.scene.player is not None
    assert driver.context.scene.player.start_point is not None
    assert driver.context.scene.player.start_point.x == 180
    assert driver.context.scene.player.start_point.y == 120
    assert driver.context.scene.player.perspective_scaling is not None

    driver.select_tree_item(item_id="entrances")
    ent_w = driver.get_active_inspector_widget()
    assert isinstance(ent_w, EntrancesInspector)
    driver.add_entrance_in_inspector(entrance_id="east_arch")
    assert driver.context.scene.player.entrances is not None
    assert "east_arch" in driver.context.scene.player.entrances
    driver.undo()
    assert "east_arch" not in (driver.context.scene.player.entrances or {})
    driver.redo()
    assert "east_arch" in (driver.context.scene.player.entrances or {})

    driver.step("Step 3: DrawingInspector :obstacle focus anchor and '+ Add Component' + Undo/Redo")
    _verify_drawing_component_lifecycle(driver=driver)


def _verify_drawing_component_lifecycle(*, driver: DesignerAppDriver) -> None:
    """Add fresh drawing, attach Obstacle/Hotspot via '+ Add Component', focus :obstacle, and verify Undo/Redo."""
    driver.add_drawing_via_tree_context_menu(
        drawing_id="crate_fresh",
        image_path="assets/backgrounds/room_test.png",
        drawing_type="static_img_object",
    )
    drawing = driver.context.get_drawing(drawing_id="crate_fresh")
    assert drawing is not None
    driver.select_tree_item(item_id="crate_fresh")
    draw_w = driver.get_active_inspector_widget()
    assert isinstance(draw_w, DrawingInspector)
    assert draw_w._drawing_id == "crate_fresh"

    driver.trigger_add_component_action(action_text_contains="Obstacle")
    assert drawing.blocks_movement is True
    driver.select_tree_item(item_id="crate_fresh:obstacle")
    obs_w = driver.get_active_inspector_widget()
    assert isinstance(obs_w, DrawingInspector)
    assert not obs_w._obstacle_box.isHidden()

    initial_hotspot = drawing.hotspot
    assert initial_hotspot is None
    driver.trigger_add_component_action(action_text_contains="Hotspot")
    assert drawing.hotspot is not None
    driver.undo()
    assert drawing.hotspot == initial_hotspot
    driver.redo()
    assert drawing.hotspot is not None
