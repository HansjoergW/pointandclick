"""Unit tests for CutsceneMutator scene cutscene and nested ActionList mutations."""

import pytest

from pacdesigner.state.cutscene_mutator import CutsceneMutator
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepSequential,
    CutsceneStepWait,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-001", hash="3a134")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-001", hash="c0160")
def test_cutscene_create_duplicate_delete_and_validation() -> None:
    """Verifies unique ID validation, creation, duplication, and deletion."""
    scene = SceneIO.create_empty_scene(scene_id="test_room")
    CutsceneMutator.create_cutscene(
        scene=scene,
        cutscene_id="intro",
        steps=[CutsceneStepWait(action="wait", duration=1.0)],
    )
    assert "intro" in scene.cutscenes
    assert len(scene.cutscenes["intro"]) == 1

    with pytest.raises(ValueError, match="already exists"):
        CutsceneMutator.create_cutscene(scene=scene, cutscene_id="intro")

    with pytest.raises(ValueError, match="Invalid cutscene ID"):
        CutsceneMutator.create_cutscene(scene=scene, cutscene_id="bad id!")

    CutsceneMutator.duplicate_cutscene(scene=scene, source_id="intro", new_id="intro_copy")
    assert "intro_copy" in scene.cutscenes
    assert scene.cutscenes["intro_copy"] is not scene.cutscenes["intro"]

    scene.initial_cutscene = "intro"
    removed = CutsceneMutator.delete_cutscene(scene=scene, cutscene_id="intro")
    assert len(removed) == 1
    assert "intro" not in scene.cutscenes
    assert scene.initial_cutscene is None


@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-001-C-004", hash="07abd")
def test_rename_cutscene_synchronizes_initial_and_hotspot_references() -> None:
    """Verifies renaming updates initial_cutscene and hotspot cutscene:<id> actions."""
    scene = SceneIO.create_empty_scene(scene_id="test_room")
    CutsceneMutator.create_cutscene(scene=scene, cutscene_id="old_scene_intro")
    scene.initial_cutscene = "old_scene_intro"
    scene.hotspots.append(
        HotspotModel(
            id="door",
            polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            actions={"use": "cutscene:old_scene_intro", "look": "ink:door_look"},
        )
    )

    updated = CutsceneMutator.rename_cutscene(scene=scene, old_id="old_scene_intro", new_id="new_intro")
    assert "new_intro" in scene.cutscenes
    assert "old_scene_intro" not in scene.cutscenes
    assert scene.initial_cutscene == "new_intro"
    assert scene.hotspots[0].actions["use"] == "cutscene:new_intro"
    assert scene.hotspots[0].actions["look"] == "ink:door_look"
    assert updated == {"door": {"use": "cutscene:old_scene_intro"}}


def test_nested_step_tree_insert_update_duplicate_move_remove() -> None:
    """Verifies arbitrary nesting operations via tuple[int, ...] StepPaths."""
    steps: list[CutsceneStepModel] = [
        CutsceneStepParallel(
            action="parallel",
            steps=[
                CutsceneStepSequential(
                    action="sequential",
                    steps=[CutsceneStepWait(action="wait", duration=0.5)],
                ),
                CutsceneStepPauseEntity(action="pause_entity", entity_id="npc"),
            ],
        )
    ]

    inserted = CutsceneMutator.insert_step(
        steps=steps,
        parent_path=(0, 0),
        index=1,
        step=CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="left"),
    )
    assert CutsceneMutator.get_step(steps=inserted, path=(0, 0, 1)).action == "face_entity"

    updated = CutsceneMutator.update_step(
        steps=inserted,
        path=(0, 0, 0),
        new_step=CutsceneStepWait(action="wait", duration=2.0),
    )
    wait_step = CutsceneMutator.get_step(steps=updated, path=(0, 0, 0))
    assert isinstance(wait_step, CutsceneStepWait)
    assert wait_step.duration == 2.0

    duplicated = CutsceneMutator.duplicate_step(steps=updated, path=(0, 0, 0))
    assert len(CutsceneMutator.get_step(steps=duplicated, path=(0, 0)).steps) == 3  # type: ignore[union-attr]

    moved = CutsceneMutator.move_step(
        steps=duplicated,
        source_path=(0, 1),
        target_parent_path=(),
        target_index=0,
    )
    assert moved[0].action == "pause_entity"

    removed = CutsceneMutator.remove_step(steps=moved, path=(0,))
    assert len(removed) == 1
    assert removed[0].action == "parallel"
