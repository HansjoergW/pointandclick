"""End-to-End tests for UC-FW-008: Ink narrative branching, choices, tag events, and cutscenes."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import write_ink_story_in_sandbox


def _build_branching_ink_story() -> dict[str, Any]:
    """Build a minimal compiled Ink v21 story with cutscene knots and a branching choice knot."""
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
    """UC-FW-008: Cutscene ActionList input locking and Ink branching choices with tag events."""
    assets_dir, create_driver = gameplay_driver_factory
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=_build_branching_ink_story())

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

    driver.step("Step 3: Advance until cutscene dialogue activates, then advance until cutscene finishes")
    driver.advance_until(predicate=lambda d: d.is_dialog_active, timeout_s=5.0)
    driver.ui.advance_dialog()
    driver.advance_until(predicate=lambda d: not d.ui.is_cutscene_active, timeout_s=5.0)
    assert driver.is_dialog_active is False

    # Scenario B: Ink Branching Choices & Tag Event Dispatch
    driver.step("Step 4: Trigger branching_choice Ink knot and verify choice options")
    driver.ui.trigger_ink_knot(knot_name="branching_choice")
    assert driver.is_dialog_active is True
    assert driver.ui.dialog_choices == ["Take the key", "Leave it"]

    driver.step("Step 5: Verify invalid choice index is rejected cleanly")
    with pytest.raises(IndexError):
        driver.ui.choose_dialog_option(index=99)

    driver.step("Step 6: Choose option 0 and verify ADD_ITEM tag event updates inventory")
    driver.ui.choose_dialog_option(index=0)
    assert "item_collectible" in driver.inventory_items
    assert driver.is_dialog_active is True
    driver.ui.dismiss_dialog()
    assert driver.is_dialog_active is False
