"""Tests for dialog pacing and deferred scene transitions."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import AssetConfig, PACGameConfig
from pacframework.presentation.views.gameplay_view import PACGameplayView


class TestDialogEventPacing:
    """Verify that disruptive narrative events like CHANGE_SCENE are deferred on active dialogue."""

    @pytest.fixture
    def gameplay_view(self, tmp_path: Path) -> PACGameplayView:
        config = PACGameConfig(
            assets=AssetConfig(assets_dir=tmp_path / "assets"),
        )
        mock_inv = MagicMock()
        view = GameEnvironmentBuilder.create(config=config).with_inventory(inventory=mock_inv).build()
        view.scene_manager = MagicMock()
        view.context.ink_runner = MagicMock()
        view.ink_runner = view.context.ink_runner
        return view

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-004-C-003", hash="d5681")
    def test_dialog_with_change_scene_defers_scene_change_until_advance(self, gameplay_view: PACGameplayView) -> None:
        """Scenario: Deferred scene change when Ink dialogue knot contains dialogue text.

        Components:
            - PACGameplayView
            - NarrativeCoordinator
            - SceneCoordinator

        Given:
            - Active gameplay view with mocked narrative knot returning text and CHANGE_SCENE.

        When:
            - Dialogue knot is triggered and subsequently advanced by user input.

        Then:
            - Scene change is deferred until dialogue is advanced and closed.
        """
        gameplay_view.scene_coordinator.change_scene = MagicMock()
        gameplay_view.ink_runner.evaluate_knot.return_value = (
            "The lock clicks loudly.",
            [("CHANGE_SCENE", "room_inside"), ("PLAY_SOUND", "assets/audio/click.wav")],
        )

        gameplay_view.narrative_coordinator.trigger_dialog_or_knot(dialog_payload="ink:unlock_door")

        dialog_ui = gameplay_view.narrative_coordinator.dialog_ui
        assert dialog_ui is not None

        # Dialog should be active and showing text
        assert dialog_ui.active is True
        assert dialog_ui.text == "The lock clicks loudly."

        # Scene change must NOT have executed yet
        assert gameplay_view.scene_coordinator.change_scene.call_count == 0

        # Advance / close dialog
        dialog_ui.advance()

        # Dialog should now be closed and scene change executed
        assert dialog_ui.active is False
        assert gameplay_view.scene_coordinator.change_scene.call_count == 1
        assert gameplay_view.scene_coordinator.change_scene.call_args.kwargs["target_scene"] == "room_inside"

    def test_knot_with_only_change_scene_executes_immediately(self, gameplay_view: PACGameplayView) -> None:
        """Scenario: Immediate scene change execution for non-textual knots.

        Components:
            - PACGameplayView
            - NarrativeCoordinator
            - SceneCoordinator

        Given:
            - Active gameplay view with knot returning empty text and CHANGE_SCENE.

        When:
            - Dialogue knot is triggered.

        Then:
            - Scene change executes immediately without opening dialogue UI.
        """
        gameplay_view.scene_coordinator.change_scene = MagicMock()
        gameplay_view.ink_runner.evaluate_knot.return_value = (
            "",
            [("CHANGE_SCENE", "room_inside")],
        )

        gameplay_view.narrative_coordinator.trigger_dialog_or_knot(dialog_payload="ink:enter_door")

        dialog_ui = gameplay_view.narrative_coordinator.dialog_ui
        assert dialog_ui is not None
        assert dialog_ui.active is False
        assert gameplay_view.scene_coordinator.change_scene.call_count == 1
        assert gameplay_view.scene_coordinator.change_scene.call_args.kwargs["target_scene"] == "room_inside"
