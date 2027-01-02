"""Unit tests for cutscene QUndoCommands, Hierarchy Cutscenes node, and Inspector integration."""

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.commands.cutscene_commands import (
    CreateCutsceneCommand,
    DeleteCutsceneCommand,
    DuplicateCutsceneCommand,
    RenameCutsceneCommand,
    UpdateCutsceneStepsCommand,
    UpdateHotspotActionCommand,
    UpdateInitialCutsceneCommand,
)
from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.narrative.cutscenes.models import CutsceneStepWait
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-001", hash="3a134")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-001", hash="a39cc")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-004", hash="07abd")
def test_cutscene_commands_undo_redo_and_reference_sync(qtbot: QtBot) -> None:
    """Verifies create, rename, duplicate, step update, and delete commands with full undo/redo."""
    scene = SceneIO.create_empty_scene(scene_id="room_cutscene")
    scene.hotspots.append(
        HotspotModel(
            id="gate",
            polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=20, y=0), PixelPoint(x=20, y=20)]),
            actions={"use": "cutscene:intro"},
        )
    )
    ctx = DocumentContext(scene=scene)
    model = SceneTreeModel(context=ctx)

    ctx.push_command(command=CreateCutsceneCommand(context=ctx, cutscene_id="intro"))
    assert "intro" in ctx.scene.cutscenes
    assert model.find_index_by_id(item_id="cutscene:intro").isValid()

    ctx.push_command(command=UpdateInitialCutsceneCommand(context=ctx, cutscene_id="intro"))
    assert ctx.scene.initial_cutscene == "intro"

    ctx.push_command(command=RenameCutsceneCommand(context=ctx, old_id="intro", new_id="opening"))
    assert "opening" in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "opening"
    assert ctx.scene.hotspots[0].actions["use"] == "cutscene:opening"

    ctx.undo_stack.undo()
    assert "intro" in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "intro"
    assert ctx.scene.hotspots[0].actions["use"] == "cutscene:intro"
    ctx.undo_stack.redo()

    ctx.push_command(
        command=UpdateCutsceneStepsCommand(
            context=ctx,
            cutscene_id="opening",
            new_steps=[CutsceneStepWait(action="wait", duration=1.5)],
        )
    )
    assert len(ctx.scene.cutscenes["opening"]) == 1
    ctx.undo_stack.undo()
    assert len(ctx.scene.cutscenes["opening"]) == 0

    ctx.push_command(command=DuplicateCutsceneCommand(context=ctx, source_id="opening", new_id="opening_2"))
    assert "opening_2" in ctx.scene.cutscenes

    ctx.push_command(command=DeleteCutsceneCommand(context=ctx, cutscene_id="opening"))
    assert "opening" not in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene is None

    ctx.undo_stack.undo()
    assert "opening" in ctx.scene.cutscenes
    assert ctx.scene.initial_cutscene == "opening"


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-002", hash="654c3")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-003", hash="bc08c")
def test_player_initial_cutscene_and_hotspot_cutscene_suggestions(qtbot: QtBot) -> None:
    """Verifies PlayerInspector initial_cutscene dropdown and HotspotInspector cutscene:<id> suggestions."""
    scene = SceneIO.create_empty_scene(scene_id="room_insp")
    scene.cutscenes["arrival"] = [CutsceneStepWait(action="wait", duration=0.5)]
    scene.hotspots.append(
        HotspotModel(
            id="bell",
            polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            actions={"use": "ink:ring"},
        )
    )
    ctx = DocumentContext(scene=scene)

    player_insp = PlayerInspector(context=ctx)
    qtbot.addWidget(player_insp)
    idx = player_insp._initial_cutscene_combo.findData("arrival")
    assert idx >= 0
    player_insp._initial_cutscene_combo.setCurrentIndex(idx)
    assert ctx.scene.initial_cutscene == "arrival"

    hs_insp = HotspotInspector(hotspot_id="bell", context=ctx)
    qtbot.addWidget(hs_insp)
    from pacdesigner.inspector.hotspot.action_suggestions import HotspotActionSuggestionProvider

    assert "cutscene:arrival" in HotspotActionSuggestionProvider.build_payload_suggestions(context=ctx)

    ctx.push_command(
        command=UpdateHotspotActionCommand(
            context=ctx,
            hotspot_id="bell",
            verb="use",
            action_value="cutscene:arrival",
        )
    )
    assert ctx.scene.hotspots[0].actions["use"] == "cutscene:arrival"
    ctx.undo_stack.undo()
    assert ctx.scene.hotspots[0].actions["use"] == "ink:ring"
