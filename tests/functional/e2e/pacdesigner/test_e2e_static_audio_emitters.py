"""End-to-End tests for UC-DSN-016: Static Positional Audio Emitters Authoring."""

from __future__ import annotations

import pytest
from PySide6.QtCore import Qt
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.scene.models import SceneAudioConfig


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-016")
def test_e2e_static_audio_emitter_hierarchy_and_deletion_lifecycle(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-016 Scenario A1: Hierarchy isolation, GuidePane toggles, and Add/Delete undo/redo lifecycles."""
    driver = designer_driver

    driver.step("Step 1: Seed entity-attached emitter and add static emitter via Environment -> Audio context menu")
    driver.context.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="attached_snd",
                file="assets/audio/sfx/chirp.wav",
                bus=AudioBus.SFX,
                target_entity_id="some_drawing",
            )
        ]
    )
    driver.context.scene_structure_changed.emit()

    assert "Add Audio Emitter" in driver.get_tree_context_menu_actions(item_id="audio")
    driver.add_static_audio_emitter_via_tree_context_menu()

    assert driver.get_tree_child_labels(parent_item_id="audio") == ["emitter_1"]
    assert driver.context.selected_item_id == "audio_emitter:emitter_1"
    created = driver.context.get_static_audio_emitter(emitter_id="emitter_1")
    assert created is not None
    assert created.file == ""
    assert (created.min_distance, created.max_distance, created.bus) == (100, 600, AudioBus.AMBIENCE)
    w, h = driver.context.target_dimensions
    assert created.position is not None
    assert (created.position.x, created.position.y) == (round(w / 2.0), round(h / 2.0))

    driver.step("Step 2: Verify Environment -> Audio has [-][-] and emitter child toggles COL_GUIDE only")
    assert driver.has_tree_checkbox(item_id="audio", column="game") is False
    assert driver.has_tree_checkbox(item_id="audio", column="guide") is False
    assert driver.has_tree_checkbox(item_id="audio_emitter:emitter_1", column="game") is False
    assert driver.has_tree_checkbox(item_id="audio_emitter:emitter_1", column="guide") is True
    driver.toggle_hierarchy_visibility(item_id="audio_emitter:emitter_1", column="guide", checked=False)
    assert driver.get_tree_checkbox_state(item_id="audio_emitter:emitter_1", column="guide") is False

    driver.step("Step 3: Verify deletion via Inspector Remove, Del key, tree context menu, and undo/redo")
    driver.click_remove_static_audio_emitter_in_inspector()
    assert driver.context.list_static_audio_emitters() == []
    assert driver.context.selected_item_id is None
    driver.undo()
    assert [e.id for e in driver.context.list_static_audio_emitters()] == ["emitter_1"]

    driver.select_tree_item(item_id="audio_emitter:emitter_1")
    driver.delete_selected_tree_item_via_del_key()
    assert driver.context.list_static_audio_emitters() == []
    driver.undo()
    driver.delete_static_audio_emitter_via_tree_context_menu(emitter_id="emitter_1")
    assert driver.context.list_static_audio_emitters() == []
    driver.undo()
    assert [e.id for e in driver.context.list_static_audio_emitters()] == ["emitter_1"]
    driver.redo()
    assert driver.context.list_static_audio_emitters() == []


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-016")
def test_e2e_static_audio_emitter_inspector_validation_and_editing(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-016 Scenario A2: StaticAudioEmitterInspector ID uniqueness, rename continuity, clamping, and playback."""
    driver = designer_driver

    driver.step("Step 1: Add static emitter alongside an entity-attached emitter and hide its GuidePane toggle")
    driver.context.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="attached_snd",
                file="assets/audio/sfx/chirp.wav",
                bus=AudioBus.SFX,
                target_entity_id="some_drawing",
            )
        ]
    )
    driver.context.scene_structure_changed.emit()
    driver.add_static_audio_emitter_via_tree_context_menu()
    driver.toggle_hierarchy_visibility(item_id="audio_emitter:emitter_1", column="guide", checked=False)
    assert driver.get_active_inspector_class_name() == "StaticAudioEmitterInspector"

    driver.step("Step 2: Reject empty/duplicate IDs and preserve selection + GuidePane visibility on valid rename")
    driver.edit_static_audio_emitter_id_in_inspector(new_id="   ")
    assert driver.get_static_audio_emitter_inspector_values()["id"] == "emitter_1"
    driver.edit_static_audio_emitter_id_in_inspector(new_id="attached_snd")
    assert driver.get_static_audio_emitter_inspector_values()["id"] == "emitter_1"

    driver.edit_static_audio_emitter_id_in_inspector(new_id="fountain_loop")
    assert driver.context.selected_item_id == "audio_emitter:fountain_loop"
    assert driver.get_tree_child_labels(parent_item_id="audio") == ["fountain_loop"]
    assert driver.get_tree_checkbox_state(item_id="audio_emitter:fountain_loop", column="guide") is False

    driver.step("Step 3: Edit position, clamp distances, and update playback properties")
    driver.edit_static_audio_emitter_position_and_distances(x=420, y=210, min_distance=250, max_distance=120)
    driver.edit_static_audio_emitter_playback(
        bus=AudioBus.SFX.value,
        volume=0.65,
        attenuation_model="exponential",
        loop=False,
        enable_panning=False,
        audio_file="assets/audio/ambience/fountain.wav",
    )
    edited = driver.context.get_static_audio_emitter(emitter_id="fountain_loop")
    assert edited is not None
    assert edited.position is not None
    assert (edited.position.x, edited.position.y) == (420, 210)
    assert (edited.min_distance, edited.max_distance) == (250, 250)
    assert (edited.bus, edited.attenuation_model, edited.loop, edited.enable_panning) == (
        AudioBus.SFX,
        "exponential",
        False,
        False,
    )
    assert edited.volume == pytest.approx(0.65, abs=1e-2)
    assert edited.file == "assets/audio/ambience/fountain.wav"

    driver.undo()
    reverted = driver.context.get_static_audio_emitter(emitter_id="fountain_loop")
    assert reverted is not None
    assert reverted.enable_panning is True
    driver.redo()
    redone = driver.context.get_static_audio_emitter(emitter_id="fountain_loop")
    assert redone is not None
    assert redone.enable_panning is False


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-016")
def test_e2e_static_audio_emitter_canvas_guides_drag_nudge_and_sync(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-016 Scenario B: GuidePane rings, EditorPane handle independence, drag, nudge, and Inspector sync."""
    driver = designer_driver

    driver.step("Step 1: Add static audio emitter and verify GuidePane & EditorPane rendering")
    driver.add_static_audio_emitter_via_tree_context_menu()
    driver.edit_static_audio_emitter_position_and_distances(x=320, y=180, min_distance=60, max_distance=180)

    guide_on_img = driver.render_pane_to_image(pane_name="guide_pane")
    assert driver.count_non_transparent_pixels(image=guide_on_img) > 0

    driver.step("Step 2: Disable emitter GuidePane toggle and verify GuidePane hides it while EditorPane still renders")
    driver.toggle_hierarchy_visibility(item_id="audio_emitter:emitter_1", column="guide", checked=False)
    guide_off_img = driver.render_pane_to_image(pane_name="guide_pane")
    assert driver.count_non_transparent_pixels(image=guide_off_img) < driver.count_non_transparent_pixels(
        image=guide_on_img
    )
    edit_img = driver.render_pane_to_image(pane_name="editor_pane")
    assert driver.count_non_transparent_pixels(image=edit_img) > 0

    driver.step("Step 3: Drag position handle on EditorPane and verify atomic commit + Inspector/GuidePane sync")
    driver.drag_canvas_world(start_x=320.0, start_y=180.0, end_x=360.0, end_y=210.0)
    moved = driver.context.get_static_audio_emitter(emitter_id="emitter_1")
    assert moved is not None
    assert moved.position is not None
    assert abs(moved.position.x - 360) <= 1.0
    assert abs(moved.position.y - 210) <= 1.0
    vals = driver.get_static_audio_emitter_inspector_values()
    assert vals["x"] == moved.position.x
    assert vals["y"] == moved.position.y

    driver.undo()
    undone = driver.context.get_static_audio_emitter(emitter_id="emitter_1")
    assert undone is not None
    assert undone.position is not None
    assert (undone.position.x, undone.position.y) == (320, 180)

    driver.step("Step 4: Arrow-key nudge (1px and 5px Shift) with Inspector sync, undo, and Inspector-to-Canvas sync")
    driver.nudge_canvas(key=Qt.Key.Key_Right, shift=False)
    driver.nudge_canvas(key=Qt.Key.Key_Up, shift=True)
    nudged = driver.context.get_static_audio_emitter(emitter_id="emitter_1")
    assert nudged is not None
    assert nudged.position is not None
    assert (nudged.position.x, nudged.position.y) == (321, 185)
    nudged_vals = driver.get_static_audio_emitter_inspector_values()
    assert (nudged_vals["x"], nudged_vals["y"]) == (321, 185)
    driver.undo()
    assert driver.get_static_audio_emitter_inspector_values()["y"] == 180

    driver.edit_static_audio_emitter_position_and_distances(x=500, y=260, min_distance=90, max_distance=300)
    elem_state = driver.get_static_audio_emitter_element_state(emitter_id="emitter_1")
    assert elem_state is not None
    assert elem_state["min_distance"] == pytest.approx(90.0, abs=0.5)
    assert elem_state["max_distance"] == pytest.approx(300.0, abs=0.5)
    assert abs(float(elem_state["x"]) - 500.0) <= 1.0
    assert abs(float(elem_state["y"]) - 260.0) <= 1.0
