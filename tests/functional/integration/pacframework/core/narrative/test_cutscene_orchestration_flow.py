"""Integration tests for Cutscene orchestration with entity movements, dialogues, and story flags."""

from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.events.bus import EventBus
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepModel,
    CutsceneStepStartDialog,
    CutsceneStepWalkTo,
)
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR
STORY_PATH = SUPPORT_RESOURCES_DIR / "story" / "main_story.json"


def test_cutscene_orchestration_flow():
    """Scenario: Multi-step cutscene moves entity, executes ink knot dialogue, and updates story state.

    Components:
        - CutsceneRunner
        - InkRunner
        - DefaultDialogUI
        - SceneManager
        - PlayerCharacterEntity
        - MovingEntity

    Given:
        - CutsceneRunner loaded with custom script defining walk and dialog steps.
        - SceneManager with player and NPC entities.

    When:
        - Cutscene is started.
        - Simulation loop steps forward through move arrival and dialogue advancement.

    Then:
        - NPC moves to destination coordinates.
        - DefaultDialogUI displays the scripted speaker and text lines.
        - Cutscene completes and clears active state.
    """
    ink_runner = InkRunner(json_file_path=STORY_PATH)
    dialog_ui = DefaultDialogUI()
    sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
    npc = PlayerCharacterEntity(position=Point(x=200.0, y=50.0), speed=100.0)
    sm.register_entity(entity_id="guide_npc", entity=npc)

    # EntityResolver adapter
    class SimpleResolver:
        def get_entity(self, entity_id: str):
            return sm.get_entity(entity_id=entity_id)

        def get_active_walkboxes(self):
            return None

    dialog_triggered = []

    def trigger_dialog(*, dialog_payload: str, speaker_name: str | None = None):
        if dialog_payload.startswith("ink:"):
            knot = dialog_payload[4:]
            text, _events = ink_runner.evaluate_knot(knot_name=knot)
            dialog_ui.show_dialog(text=text, speaker=speaker_name)
            dialog_triggered.append((text, speaker_name))
        else:
            dialog_ui.show_dialog(text=dialog_payload, speaker=speaker_name)
            dialog_triggered.append((dialog_payload, speaker_name))

    runner = CutsceneRunner(
        entity_resolver=SimpleResolver(),
        event_bus=EventBus(),
        dialog_trigger_fn=trigger_dialog,
        is_dialog_active_fn=lambda: dialog_ui.active,
    )

    steps: list[CutsceneStepModel] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="guide_npc", position=PixelPoint(x=250, y=50)),
        CutsceneStepStartDialog(action="start_dialog", speaker="Guide", dialog="ink:npc_talk"),
    ]

    # 1. Start cutscene
    runner.start_cutscene(cutscene_id="test_intro", steps=steps)
    assert runner.is_active() is True
    assert npc.is_moving is True

    # 2. Advance movement to arrival
    npc.update(delta_time=1.0)  # distance is 50px, speed is 100px/s -> arrives in 0.5s and invokes arrival callback
    assert npc.x == 250.0

    # 3. Next step: Dialogue triggered
    assert dialog_ui.active is True
    assert dialog_ui.speaker == "Guide"
    assert "Alter Mann" in dialog_ui.text or "Gasse" in dialog_ui.text

    # 4. Advance dialogue closing
    dialog_ui.active = False
    runner.update(delta_time=0.1)
    assert runner.is_active() is False
