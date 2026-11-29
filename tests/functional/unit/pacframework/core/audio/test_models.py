"""Unit tests for core.audio.models audio representations and data structures."""

from pathlib import Path

import pytest

from pacframework.core.audio.models import (
    ActiveTrackModel,
    AttenuationModel,
    AudioBus,
    AudioChannelStateModel,
    AudioEmitterModel,
    AudioEmitterStateModel,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


def test_audio_bus_and_attenuation_enums() -> None:
    """Verifies audio bus identifiers and falloff types."""
    assert AudioBus.MASTER == "master"
    assert AudioBus.MUSIC == "music"
    assert AudioBus.SFX == "sfx"
    assert AttenuationModel.SMOOTHSTEP == "smoothstep"


def test_audio_channel_state_effective_volume() -> None:
    """Verifies effective volume calculation with mute toggle."""
    channel = AudioChannelStateModel(bus=AudioBus.MUSIC, volume=0.8, muted=False)
    assert channel.effective_volume == 0.8

    channel.muted = True
    assert channel.effective_volume == 0.0


def test_active_track_model_defaults() -> None:
    """Verifies ActiveTrackModel instantiation and fields."""
    track = ActiveTrackModel(
        file_path=Path("audio/music/main.ogg"),
        bus=AudioBus.MUSIC,
    )
    assert track.loop is True
    assert track.base_volume == 1.0
    assert track.fade_volume == 1.0
    assert track.is_fading is False


@pytest.mark.feature("F-FW-AUDIO-003", hash="5e146")
@pytest.mark.constraint("F-FW-AUDIO-003-C-001", hash="88731")
def test_audio_emitter_and_state_models() -> None:
    """Verifies declarative emitter and runtime state model bindings."""
    emitter = AudioEmitterModel(
        id="fountain",
        file="audio/ambience/water.ogg",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=150, y=200),
        min_distance=50,
        max_distance=400,
    )
    assert emitter.id == "fountain"
    assert emitter.loop is True
    assert emitter.attenuation_model == "smoothstep"

    state = AudioEmitterStateModel(
        config=emitter,
        current_position=Point(x=150, y=200),
        current_distance=75.0,
        current_volume=0.9,
        current_pan=-0.2,
        is_playing=True,
    )
    assert state.is_playing is True
    assert state.current_distance == 75.0
