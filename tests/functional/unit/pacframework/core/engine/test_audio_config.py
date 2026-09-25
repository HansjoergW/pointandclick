"""Unit tests for AudioConfig defaults, volume ranges, and attributes."""

import pytest
from pydantic import ValidationError

from pacframework.core.engine.audio_config import AudioConfig


def test_audio_config_defaults() -> None:
    """Verifies standard default volume levels and buses."""
    cfg = AudioConfig()

    assert cfg.master_volume == 1.0
    assert cfg.music_volume == 0.8
    assert cfg.ambience_volume == 0.7
    assert cfg.sfx_volume == 1.0
    assert cfg.ui_volume == 1.0
    assert cfg.voice_volume == 1.0
    assert cfg.mute is False
    assert cfg.preload_sounds == []


def test_audio_config_valid_bounds() -> None:
    """Verifies volume bounding between 0.0 and 1.0."""
    cfg = AudioConfig(
        master_volume=0.0,
        music_volume=1.0,
        ambience_volume=0.5,
        sfx_volume=0.2,
        ui_volume=0.3,
        voice_volume=0.9,
        mute=True,
    )

    assert cfg.master_volume == 0.0
    assert cfg.music_volume == 1.0
    assert cfg.mute is True


def test_audio_config_invalid_bounds() -> None:
    """Verifies validation errors for volumes exceeding [0.0, 1.0]."""
    with pytest.raises(ValidationError):
        AudioConfig(master_volume=-0.1)

    with pytest.raises(ValidationError):
        AudioConfig(music_volume=1.1)
