"""End-to-End tests for UC-FW-008: Ink narrative branching, choices, tag events, and cutscenes."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    add_audio_to_sandbox,
    patch_scene_in_sandbox,
    write_ink_story_in_sandbox,
)


def _build_branching_ink_story() -> dict[str, Any]:
    """Build a compiled Ink v21 story with cutscene, choice, camera/audio, and deferred transition knots."""
    return {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {
                "npc_talk": [
                    "^Hello traveler.",
                    "\n",
                    "end",
                    None,
                ],
                "camera_and_audio_knot": [
                    "^Zooming in with sound cue. ",
                    "#",
                    "^EVENT: CAMERA_ZOOM(1.4, 0.0)",
                    "/#",
                    "#",
                    "^EVENT: PLAY_SFX(audio/emitter_hum.wav)",
                    "/#",
                    "\n",
                    "end",
                    None,
                ],
                "deferred_transition_knot": [
                    "^Stepping into the secondary room after this line. ",
                    "#",
                    "^EVENT: CAMERA_RESET(0.0)",
                    "/#",
                    "#",
                    "^EVENT: CHANGE_SCENE(scene_secondary)",
                    "/#",
                    "\n",
                    "end",
                    None,
                ],
                "remove_collectible_knot": [
                    "^You handed over the collectible. ",
                    "#",
                    "^EVENT: REMOVE_ITEM(item_collectible)",
                    "/#",
                    "\n",
                    "end",
                    None,
                ],
                "branching_choice": [
                    [
                        "^Choose your path:",
                        "\n",
                        "ev",
                        "str",
                        "^Take the key",
                        "/str",
                        "/ev",
                        {"*": ".^.c-0", "flg": 20},
                        "ev",
                        "str",
                        "^Leave it",
                        "/str",
                        "/ev",
                        {"*": ".^.c-1", "flg": 20},
                        {
                            "c-0": [
                                "\n",
                                "^You picked up the collectible. ",
                                "#",
                                "^EVENT: ADD_ITEM(item_collectible)",
                                "/#",
                                "\n",
                                "ev",
                                True,
                                "/ev",
                                {"VAR=": "branch_taken", "re": True},
                                "end",
                                {"#f": 5},
                            ],
                            "c-1": [
                                "\n",
                                "^You walked away.",
                                "\n",
                                "end",
                                {"#f": 5},
                            ],
                        },
                    ],
                    None,
                ],
                "global decl": [
                    "ev",
                    False,
                    {"VAR=": "branch_taken"},
                    False,
                    {"VAR=": "has_item_collectible"},
                    "/ev",
                    "end",
                    None,
                ],
            },
        ],
        "listDefs": {},
    }


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-008")
def test_cutscene_actionlist_and_ink_branching(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-008: Cutscene ActionList choreography, Ink choices, tag events, and deferred transitions."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=_build_branching_ink_story())

    def _add_choreography_cutscene(data: dict[str, Any]) -> None:
        data["hotspots"].append(
            {
                "id": "choreography_trigger",
                "name": "Choreography Trigger",
                "polygon": [[100, 120], [160, 120], [160, 180], [100, 180]],
                "actions": {"use": "cutscene:choreography_showcase"},
            }
        )
        data["cutscenes"]["choreography_showcase"] = [
            {"action": "pause_entity", "entity_id": "npc_character"},
            {"action": "camera_zoom", "zoom": 1.5, "duration": 0.0, "target_entity_id": "npc_character"},
            {"action": "wait", "duration": 0.15},
            {
                "action": "play_animation",
                "entity_id": "player",
                "animation": "idle_south",
                "loop": False,
                "wait": False,
            },
            {"action": "walk_to", "entity_id": "player", "target": "absolute", "position": [400, 55]},
            {"action": "return_to_origin", "entity_id": "player"},
            {"action": "camera_reset", "duration": 0.0},
            {"action": "resume_entity", "entity_id": "npc_character"},
        ]

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_add_choreography_cutscene)
    driver = create_driver()

    # Scenario A: Declarative Cutscene ActionList & Input Locking
    driver.step("Step 1: Click npc_character to trigger cutscene:talk_to_npc")
    driver.click_hotspot(hotspot_id="npc_character")
    assert driver.ui.is_cutscene_active is True

    driver.step("Step 2: Verify stray walkbox click is blocked while cutscene is active")
    pos_before = driver.player_position
    driver.click_world(x=100.0, y=50.0)
    driver.advance_frames(count=2)
    assert driver.ui.is_cutscene_active is True
    assert abs(driver.player_position.x - pos_before.x) < 10.0

    driver.step("Step 3: Advance until cutscene dialogue activates, click dialog to advance, and finish cutscene")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    driver.ui.click_dialog()
    driver.advance_until(predicate=lambda d: not d.ui.is_cutscene_active, timeout_s=5.0)
    assert driver.is_dialog_active is False

    driver.step("Step 4: Trigger choreography_showcase cutscene and verify zoom, wait, animation, return_to_origin")
    player_origin = driver.player_position
    driver.click_hotspot(hotspot_id="choreography_trigger")
    assert driver.ui.is_cutscene_active is True
    driver.advance_frames(count=2, dt=0.05)
    assert driver.get_camera_zoom() > 1.05
    assert driver.ui.is_cutscene_active is True

    driver.advance_until(predicate=lambda d: not d.ui.is_cutscene_active, timeout_s=8.0)
    driver.advance_frames(count=20, dt=0.05)
    assert driver.get_camera_zoom() == pytest.approx(1.0, abs=0.05)
    assert abs(driver.player_position.x - player_origin.x) <= 15.0


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-008")
def test_ink_branching_tag_events_and_deferred_transition(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-008: Ink branching choices, immediate camera/audio tag events, and deferred CHANGE_SCENE."""
    assets_dir, create_driver = gameplay_driver_factory
    add_audio_to_sandbox(assets_dir=assets_dir)
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=_build_branching_ink_story())
    driver = create_driver()

    driver.step("Step 1: Trigger branching_choice Ink knot and verify choice options")
    driver.ui.trigger_ink_knot(knot_name="branching_choice")
    assert driver.is_dialog_active is True
    assert driver.ui.dialog_choices == ["Take the key", "Leave it"]

    driver.step("Step 6: Verify invalid choice index is rejected cleanly")
    with pytest.raises(IndexError):
        driver.ui.choose_dialog_option(index=99)

    driver.step("Step 7: Choose option 0 through NarrativeCoordinator and verify ADD_ITEM tag event")
    driver.ui.choose_dialog_option(index=0)
    assert "item_collectible" in driver.inventory_items
    assert driver.is_dialog_active is True
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 7b: Select item_collectible and trigger REMOVE_ITEM knot to verify removal and selection reset")
    driver.ui.select_inventory_item(item_id="item_collectible")
    assert driver.ui.selected_inventory_item == "item_collectible"
    driver.ui.trigger_ink_knot(knot_name="remove_collectible_knot")
    assert "item_collectible" not in driver.inventory_items
    assert driver.ui.selected_inventory_item is None
    assert driver.is_dialog_active is True
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    # Scenario D: Immediate Ink Events (CAMERA_ZOOM, PLAY_SFX) & Deferred CHANGE_SCENE
    driver.step("Step 8: Trigger camera_and_audio_knot and verify immediate CAMERA_ZOOM and PLAY_SFX")
    driver.ui.trigger_ink_knot(knot_name="camera_and_audio_knot")
    driver.advance_frames(count=5, dt=0.05)
    assert driver.is_dialog_active is True
    assert driver.get_camera_zoom() > 1.1
    assert driver.platform.find_active_track(filename_substring="emitter_hum.wav") is not None
    driver.ui.click_dialog()
    assert driver.is_dialog_active is False

    driver.step("Step 9: Trigger deferred_transition_knot and verify CHANGE_SCENE defers until dialog click")
    driver.ui.trigger_ink_knot(knot_name="deferred_transition_knot")
    driver.advance_frames(count=20, dt=0.05)
    assert driver.is_dialog_active is True
    assert driver.get_camera_zoom() == pytest.approx(1.0, abs=0.05)
    assert driver.current_scene_id == "scene_primary"

    driver.step("Step 10: Click DefaultDialogUI to dismiss dialog and trigger deferred CHANGE_SCENE")
    driver.ui.click_dialog()
    driver.advance_frames(count=2)
    assert driver.is_dialog_active is False
    assert driver.current_scene_id == "scene_secondary"
