"""Unit tests for CutsceneSequencerModel tree projection, step factories, and validation."""

import pytest

from pacdesigner.cutscene.sequencer_model import (
    STEP_CATEGORIES,
    CutsceneSequencerModel,
    create_default_step,
    validate_cutscene_steps,
)
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPlayAnimation,
    CutsceneStepSequential,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-002", hash="152ed")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-001", hash="4273e")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-002", hash="8755a")
def test_sequencer_model_nested_projection_and_step_factories() -> None:
    """Verifies arbitrary parallel/sequential tree projection and all categorized step factories."""
    scene = SceneIO.create_empty_scene(scene_id="seq_room")
    for actions in STEP_CATEGORIES.values():
        for action_key, _ in actions:
            step = create_default_step(action=action_key)
            assert step.action == action_key

    steps: list[CutsceneStepModel] = [
        CutsceneStepParallel(
            action="parallel",
            steps=[
                CutsceneStepSequential(
                    action="sequential",
                    steps=[CutsceneStepWait(action="wait", duration=0.5)],
                ),
                CutsceneStepPlayAnimation(
                    action="play_animation", entity_id="player", animation="wave", loop=False, wait=True
                ),
            ],
        )
    ]
    nodes = CutsceneSequencerModel.build_nodes(scene=scene, steps=steps)
    assert len(nodes) == 1
    assert nodes[0].path == (0,)
    assert nodes[0].is_composite is True
    assert nodes[0].children[0].path == (0, 0)
    assert nodes[0].children[0].children[0].path == (0, 0, 0)
    assert "0.50s" in nodes[0].children[0].children[0].label


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-002-C-004", hash="bfaa8")
def test_validate_cutscene_steps_flags_broken_entities_and_out_of_walkbox() -> None:
    """Verifies inline validation detects missing entities and walk_to targets outside Walkbox."""
    scene = SceneIO.create_empty_scene(scene_id="val_room")
    scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=200, y=0),
            PixelPoint(x=200, y=200),
            PixelPoint(x=0, y=200),
        ]
    )
    steps: list[CutsceneStepModel] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="ghost_npc", position=PixelPoint(x=50, y=50)),
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=500, y=500)),
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=50, y=50)),
    ]
    issues = validate_cutscene_steps(scene=scene, steps=steps)
    assert (0,) in issues
    assert any(i.severity == "error" and "ghost_npc" in i.message for i in issues[0,])
    assert (1,) in issues
    assert any(i.severity == "warning" and "outside Walkbox" in i.message for i in issues[1,])
    assert (2,) not in issues
