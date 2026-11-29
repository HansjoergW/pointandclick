"""Unit tests for HotspotActionRegistry and built-in action handlers."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import CutsceneStartRequestedEvent
from pacframework.core.narrative.cutscenes.models import CutsceneStepPauseEntity
from pacframework.core.registries.hotspot_action import (
    HotspotActionContext,
    HotspotActionRegistry,
    hotspot_action_registry,
)


class DummyHotspotContext:
    """Mock context implementing HotspotActionContext protocol."""

    def __init__(self) -> None:
        self.scene_manager = MagicMock()
        self.audio = MagicMock()
        self.config = MagicMock()
        self.config.assets_dir = MagicMock()
        self.config.assets_dir.__truediv__.side_effect = lambda path: f"assets/{path}"
        self.event_bus = MagicMock()

        # Current scene mock
        self.step_mock = CutsceneStepPauseEntity(action="pause_entity", entity_id="player")
        self.scene_mock = MagicMock()
        self.scene_mock.cutscenes = {"intro_seq": [self.step_mock]}
        self.scene_manager.current_scene = self.scene_mock


def test_hotspot_action_context_protocol_conformance() -> None:
    """Verifies that DummyHotspotContext satisfies runtime-checkable HotspotActionContext."""
    ctx = DummyHotspotContext()
    assert isinstance(ctx, HotspotActionContext)


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-003-C-003", hash="d0632")
def test_custom_registry_registration_and_dispatch() -> None:
    """Verifies custom prefix registration, stripping, and execution."""
    registry = HotspotActionRegistry(name="test_registry")
    received: list[dict[str, object]] = []

    @registry.register(prefix="custom:")
    def handle_custom(
        *,
        action_arg: str,
        full_payload: str,
        context: object,
        speaker_name: str | None = None,
        **kwargs: object,
    ) -> None:
        received.append(
            {
                "action_arg": action_arg,
                "full_payload": full_payload,
                "context": context,
                "speaker_name": speaker_name,
            }
        )

    ctx = DummyHotspotContext()
    assert registry.has(prefix="custom:")
    assert "custom:" in registry.list_prefixes()

    success = registry.dispatch(action_payload="custom:my_argument", context=ctx, speaker_name="Narrator")
    assert success is True
    assert len(received) == 1
    assert received[0]["action_arg"] == "my_argument"
    assert received[0]["full_payload"] == "custom:my_argument"
    assert received[0]["speaker_name"] == "Narrator"


def test_default_fallback_handler() -> None:
    """Verifies fallback handler execution when no prefix matches."""
    registry = HotspotActionRegistry(name="test_registry")
    fallback_received: list[str] = []

    def custom_default(
        *,
        full_payload: str,
        action_arg: str,
        context: object,
        speaker_name: str | None = None,
        **kwargs: object,
    ) -> None:
        fallback_received.append(full_payload)

    registry.set_default_handler(handler=custom_default)
    ctx = DummyHotspotContext()

    success = registry.dispatch(action_payload="Just a normal dialog text", context=ctx)
    assert success is True
    assert fallback_received == ["Just a normal dialog text"]


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-003-C-002", hash="b4594")
def test_builtin_cutscene_handler_success() -> None:
    """Verifies built-in cutscene handler triggers CutsceneStartRequestedEvent."""
    ctx = DummyHotspotContext()
    success = hotspot_action_registry.dispatch(
        action_payload="cutscene:intro_seq",
        context=ctx,
    )
    assert success is True
    ctx.event_bus.publish.assert_called_once_with(
        event=CutsceneStartRequestedEvent(
            cutscene_id="intro_seq",
            steps=[ctx.step_mock],
        )
    )


def test_builtin_cutscene_handler_not_found() -> None:
    """Verifies built-in cutscene handler logs warning when cutscene is missing."""
    ctx = DummyHotspotContext()
    ctx.scene_mock.cutscenes = {}
    success = hotspot_action_registry.dispatch(
        action_payload="cutscene:unknown_cutscene",
        context=ctx,
    )
    assert success is True
    ctx.event_bus.publish.assert_not_called()


def test_builtin_ink_handler() -> None:
    """Verifies built-in ink handler publishes TriggerDialogRequestedEvent."""
    from pacframework.core.events import TriggerDialogRequestedEvent

    ctx = DummyHotspotContext()

    success = hotspot_action_registry.dispatch(
        action_payload="ink:tavern_dialogue",
        context=ctx,
        speaker_name="OldMan",
    )
    assert success is True
    ctx.event_bus.publish.assert_called_once_with(
        event=TriggerDialogRequestedEvent(
            dialog_payload="ink:tavern_dialogue",
            speaker_name="OldMan",
        )
    )


def test_builtin_change_scene_handler() -> None:
    """Verifies built-in change_scene handler publishes SceneChangeRequestedEvent."""
    from pacframework.core.events import SceneChangeRequestedEvent

    ctx = DummyHotspotContext()

    success = hotspot_action_registry.dispatch(
        action_payload="change_scene:room_tavern",
        context=ctx,
    )
    assert success is True
    ctx.event_bus.publish.assert_called_once_with(event=SceneChangeRequestedEvent(target_scene="room_tavern"))


def test_builtin_audio_handlers() -> None:
    """Verifies built-in audio handler dispatches play_sound, play_music, stop_music, play_ui."""
    ctx = DummyHotspotContext()

    # play_sound
    hotspot_action_registry.dispatch(action_payload="audio:play_sound:sfx/click.wav", context=ctx)
    ctx.audio.play_sfx.assert_called_once_with(file_path="assets/sfx/click.wav")

    # play_music
    hotspot_action_registry.dispatch(action_payload="audio:play_music:music/theme.ogg", context=ctx)
    ctx.audio.play_music.assert_called_once_with(
        file_path="assets/music/theme.ogg",
        loop=True,
        crossfade_sec=1.0,
    )

    # stop_music
    hotspot_action_registry.dispatch(action_payload="audio:stop_music", context=ctx)
    ctx.audio.stop_music.assert_called_once_with(fade_out_sec=1.0)

    # play_ui
    hotspot_action_registry.dispatch(action_payload="audio:play_ui:ui/hover.wav", context=ctx)
    ctx.audio.play_ui.assert_called_once_with(file_path="assets/ui/hover.wav")


def test_builtin_default_dialog_fallback() -> None:
    """Verifies built-in default fallback publishes TriggerDialogRequestedEvent."""
    from pacframework.core.events import TriggerDialogRequestedEvent

    ctx = DummyHotspotContext()
    success = hotspot_action_registry.dispatch(
        action_payload="The door is tightly locked.",
        context=ctx,
        speaker_name="Door",
    )
    assert success is True
    ctx.event_bus.publish.assert_called_once_with(
        event=TriggerDialogRequestedEvent(
            dialog_payload="The door is tightly locked.",
            speaker_name="Door",
        )
    )
