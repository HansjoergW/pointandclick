"""Unit tests for UpdateDrawingAudioCommand."""

from __future__ import annotations

import pytest

from pacdesigner.commands.drawing_audio_commands import UpdateDrawingAudioCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.scene.models import SceneAudioConfig


@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-002", hash="2467e")
def test_update_drawing_audio_command_redo_and_undo() -> None:
    """Verify UpdateDrawingAudioCommand mutates and restores bound AudioEmitterModel with signals."""
    context = DocumentContext()
    old_emitter = AudioEmitterModel(
        id="bat_audio",
        file="assets/audio/sfx/bat_old.wav",
        bus=AudioBus.SFX,
        target_entity_id="bat_patrol",
        min_distance=100,
        max_distance=500,
        volume=0.8,
        loop=True,
        enable_panning=True,
        attenuation_model="smoothstep",
    )
    new_emitter = old_emitter.model_copy(
        update={
            "id": "bat_chirp",
            "file": "assets/audio/sfx/bat_new.wav",
            "bus": AudioBus.AMBIENCE,
            "min_distance": 150,
            "max_distance": 750,
            "volume": 0.5,
            "loop": False,
            "enable_panning": False,
            "attenuation_model": "linear",
        }
    )
    context.scene.audio = SceneAudioConfig(emitters=[old_emitter])

    drawing_signals: list[str] = []
    env_signals: list[bool] = []
    context.drawing_changed.connect(lambda d_id: drawing_signals.append(d_id))
    context.environment_changed.connect(lambda: env_signals.append(True))

    cmd = UpdateDrawingAudioCommand(
        context=context,
        drawing_id="bat_patrol",
        old_emitter=old_emitter,
        new_emitter=new_emitter,
    )
    cmd.redo()

    current = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert current is not None
    assert current.id == "bat_chirp"
    assert current.file == "assets/audio/sfx/bat_new.wav"
    assert current.bus == AudioBus.AMBIENCE
    assert current.min_distance == 150
    assert current.max_distance == 750
    assert current.volume == 0.5
    assert current.loop is False
    assert current.enable_panning is False
    assert current.attenuation_model == "linear"
    assert drawing_signals == ["bat_patrol"]
    assert len(env_signals) == 1

    cmd.undo()
    reverted = context.get_drawing_audio_emitter(drawing_id="bat_patrol")
    assert reverted is not None
    assert reverted.id == "bat_audio"
    assert reverted.file == "assets/audio/sfx/bat_old.wav"
    assert reverted.bus == AudioBus.SFX
    assert reverted.min_distance == 100
    assert reverted.max_distance == 500
    assert reverted.volume == 0.8
    assert reverted.loop is True
    assert reverted.enable_panning is True
    assert reverted.attenuation_model == "smoothstep"
    assert drawing_signals == ["bat_patrol", "bat_patrol"]
    assert len(env_signals) == 2


def test_update_drawing_audio_command_missing_audio_noop() -> None:
    """Verify UpdateDrawingAudioCommand exits safely when scene audio or emitter is absent."""
    context = DocumentContext()
    context.scene.audio = None
    emitter = AudioEmitterModel(id="missing", file="", target_entity_id="ghost")
    cmd = UpdateDrawingAudioCommand(
        context=context,
        drawing_id="ghost",
        old_emitter=emitter,
        new_emitter=emitter,
    )
    cmd.redo()
    cmd.undo()
    assert context.get_drawing_audio_emitter(drawing_id="ghost") is None
