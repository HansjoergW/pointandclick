"""Unit tests for presentation command base protocol and context."""

from unittest.mock import MagicMock

from pacframework.presentation.commands.base import CommandContext


def test_command_context_initialization() -> None:
    mock_view = MagicMock()
    mock_scene = MagicMock()
    mock_audio = MagicMock()
    mock_save = MagicMock()
    mock_interact = MagicMock()

    mock_bus = MagicMock()

    ctx = CommandContext(
        view=mock_view,
        event_bus=mock_bus,
        scene_coordinator=mock_scene,
        audio_coordinator=mock_audio,
        save_load_coordinator=mock_save,
        interaction_coordinator=mock_interact,
    )

    assert ctx.view is mock_view
    assert ctx.event_bus is mock_bus
    assert ctx.scene_coordinator is mock_scene
    assert ctx.audio_coordinator is mock_audio
    assert ctx.save_load_coordinator is mock_save
    assert ctx.interaction_coordinator is mock_interact
