"""End-to-End tests for DSN-CUTSCENE-EDITOR: Cutscene authoring, sequencer, gizmos, and preview."""

from pathlib import Path

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.cutscene.sequencer_panel import CutsceneSequencerPanel
from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepParallel,
    CutsceneStepPlayAnimation,
    CutsceneStepSequential,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


def _trigger_add_step_menu(*, panel: CutsceneSequencerPanel, label: str) -> None:
    """Trigger a categorized '+ Add Step' QMenu action by its visible label."""
    root_menu = panel._add_btn.menu()
    assert root_menu is not None
    for category_action in root_menu.actions():
        submenu = category_action.menu()
        if submenu is None:
            continue
        for step_action in submenu.actions():
            if step_action.text() == label:
                step_action.trigger()
                return
    raise AssertionError(f"Step action {label!r} not found in Sequencer '+ Add Step' menu.")


def _ensure_hotspot_with_action(*, driver: DesignerAppDriver) -> tuple[HotspotModel, str]:
    """Return an existing or newly added scene hotspot together with its primary action verb."""
    ctx = driver.context
    if not ctx.scene.hotspots:
        ctx.scene.hotspots.append(
            HotspotModel(
                id="door",
                polygon=PixelPolygon(vertices=[PixelPoint(x=10, y=10), PixelPoint(x=40, y=10), PixelPoint(x=40, y=40)]),
                actions={"use": "ink:open_door"},
            )
        )
    hotspot = ctx.scene.hotspots[0]
    if not hotspot.actions:
        hotspot.actions["use"] = "ink:default"
    return hotspot, next(iter(hotspot.actions))


def _insert_steps_via_menu(*, panel: CutsceneSequencerPanel, labels: tuple[str, ...]) -> None:
    """Insert multiple steps sequentially via the '+ Add Step' categorized QMenu."""
    for label in labels:
        _trigger_add_step_menu(panel=panel, label=label)


def _assert_sequencer_validation_badges(*, sequencer: CutsceneSequencerPanel) -> None:
    """Assert inline validation badges on the first three top-level sequencer items."""
    for idx in range(3):
        item = sequencer._tree.topLevelItem(idx)
        assert item is not None
        assert item.text(1) in {"ERROR", "WARN"}


def _assert_yaml_roundtrip(*, ctx: DocumentContext, tmp_path: Path, verb: str) -> None:
    """Save and reload the active scene via SceneIO and verify cutscene references persist."""
    yaml_path = tmp_path / "room_cutscene_roundtrip.yaml"
    SceneIO.save_scene(scene=ctx.scene, target_path=yaml_path)
    reloaded = SceneIO.load_scene(path=yaml_path)
    assert reloaded.initial_cutscene == "opening"
    assert "opening" in reloaded.cutscenes
    assert reloaded.hotspots[0].actions[verb] == "cutscene:opening"


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_hierarchy_references_and_yaml_roundtrip(
    designer_driver: DesignerAppDriver,
    tmp_path: Path,
) -> None:
    """UC-DSN-015 Scenario A: Hierarchy lifecycle, Inspector references, rename sync & YAML round-trip."""
    driver = designer_driver
    ctx = driver.context
    tree_view = driver.window._tree_view

    driver.step("Step 1: Create cutscene 'intro' via Hierarchy UI and verify duplicate ID rejection")
    tree_view.create_cutscene(cutscene_id="intro")
    assert "intro" in ctx.scene.cutscenes
    with pytest.raises(ValueError, match="intro"):
        tree_view.create_cutscene(cutscene_id="intro")

    driver.step("Step 2: Set and clear initial_cutscene via PlayerInspector dropdown")
    ctx.set_selection(item_id="player")
    player_insp = driver.window._inspector_panel._current_widget
    assert isinstance(player_insp, PlayerInspector)
    idx = player_insp._initial_cutscene_combo.findData("intro")
    none_idx = player_insp._initial_cutscene_combo.findData(None)
    assert idx >= 0
    assert none_idx >= 0
    player_insp._initial_cutscene_combo.setCurrentIndex(idx)
    assert ctx.scene.initial_cutscene == "intro"
    player_insp._initial_cutscene_combo.setCurrentIndex(none_idx)
    assert ctx.scene.initial_cutscene is None
    player_insp._initial_cutscene_combo.setCurrentIndex(idx)
    assert ctx.scene.initial_cutscene == "intro"

    driver.step("Step 3: Assign cutscene:intro via HotspotInspector autocomplete editor")
    hotspot, verb = _ensure_hotspot_with_action(driver=driver)
    ctx.set_selection(item_id=f"hotspot:{hotspot.id}")
    hs_insp = driver.window._inspector_panel._current_widget
    assert isinstance(hs_insp, HotspotInspector)
    assert "cutscene:intro" in driver.get_hotspot_action_completer_items(verb=verb)
    action_edit = hs_insp._action_edits[verb]
    assert action_edit.completer() is not None
    action_edit.setText("cutscene:intro")
    action_edit.editingFinished.emit()
    assert hotspot.actions[verb] == "cutscene:intro"

    driver.step("Step 4: Rename 'intro' -> 'opening' and verify atomic reference sync + YAML round-trip")
    tree_view.rename_cutscene(old_id="intro", new_id="opening")
    assert "opening" in ctx.scene.cutscenes
    assert "intro" not in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "opening"
    assert hotspot.actions[verb] == "cutscene:opening"
    _assert_yaml_roundtrip(ctx=ctx, tmp_path=tmp_path, verb=verb)

    driver.step("Step 5: Duplicate and delete cutscene via Hierarchy UI with Undo verification")
    copy_id = tree_view.duplicate_cutscene(cutscene_id="opening")
    assert copy_id in ctx.scene.cutscenes
    tree_view.delete_cutscene(cutscene_id=copy_id)
    assert copy_id not in ctx.scene.cutscenes
    driver.undo()
    assert copy_id in ctx.scene.cutscenes
    driver.redo()
    assert copy_id not in ctx.scene.cutscenes


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-015")
def test_e2e_cutscene_sequencer_toolbar_nesting_undo_and_validation(
    designer_driver: DesignerAppDriver,
) -> None:
    """UC-DSN-015 Scenario B: Empty state, all Sequencer toolbar buttons, nesting, Undo/Redo & validation."""
    driver = designer_driver
    ctx = driver.context
    sequencer = driver.window._cutscene_sequencer

    driver.step("Step 1: Verify Sequencer empty-state prompt when no cutscene is selected")
    ctx.set_selection(item_id=None)
    assert sequencer._stack.currentWidget() is sequencer._empty_label

    driver.step("Step 2: Insert nested parallel/sequential blocks and leaf steps via '+ Add Step' menu")
    driver.window._tree_view.create_cutscene(cutscene_id="opening")
    ctx.set_selection(item_id="cutscene:opening")
    assert sequencer._stack.currentWidget() is sequencer._editor_container
    assert sequencer.current_cutscene_id == "opening"

    _insert_steps_via_menu(
        panel=sequencer,
        labels=("Parallel Block", "Sequential Block", "Walk To", "Start Dialog"),
    )
    steps = ctx.scene.cutscenes["opening"]
    assert len(steps) == 4
    assert isinstance(steps[0], CutsceneStepParallel)
    assert isinstance(steps[1], CutsceneStepSequential)

    driver.step("Step 3: Drive Up, Down, Into Block, Out of Block, Duplicate, and Delete toolbar buttons")
    sequencer.select_step(path=(3,))
    sequencer._move_up_btn.click()
    assert ctx.scene.cutscenes["opening"][2].action == "start_dialog"

    sequencer.select_step(path=(2,))
    sequencer._move_down_btn.click()
    assert ctx.scene.cutscenes["opening"][3].action == "start_dialog"

    sequencer.select_step(path=(2,))
    sequencer._indent_btn.click()
    seq_block = ctx.scene.cutscenes["opening"][1]
    assert isinstance(seq_block, CutsceneStepSequential)
    assert len(seq_block.steps) == 1
    assert seq_block.steps[0].action == "walk_to"

    sequencer.select_step(path=(1, 0))
    sequencer._outdent_btn.click()
    assert len(ctx.scene.cutscenes["opening"]) == 4
    assert ctx.scene.cutscenes["opening"][2].action == "walk_to"

    sequencer.select_step(path=(2,))
    sequencer._dup_btn.click()
    assert len(ctx.scene.cutscenes["opening"]) == 5

    sequencer.select_step(path=(3,))
    sequencer._del_btn.click()
    assert len(ctx.scene.cutscenes["opening"]) == 4

    driver.step("Step 4: Verify Undo and Redo on Sequencer structural mutations")
    driver.undo()
    assert len(ctx.scene.cutscenes["opening"]) == 5
    driver.redo()
    assert len(ctx.scene.cutscenes["opening"]) == 4

    driver.step("Step 5: Verify inline validation badges for broken entity, out-of-walkbox, and loop+wait")
    ctx.scene.cutscenes["validation_case"] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="missing_npc", position=PixelPoint(x=10, y=10)),
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=9999, y=9999)),
        CutsceneStepPlayAnimation.model_construct(
            action="play_animation",
            entity_id="player",
            animation="idle_south",
            loop=True,
            wait=True,
        ),
    ]
    ctx.set_selection(item_id="cutscene:validation_case")
    _assert_sequencer_validation_badges(sequencer=sequencer)
