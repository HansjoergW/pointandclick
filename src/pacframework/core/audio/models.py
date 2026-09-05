"""Audio subsystem models, channel definitions, and audio state representations."""

from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class AudioBus(StrEnum):
    """Enumeration of standard audio mixer buses."""

    MASTER = "master"
    MUSIC = "music"
    AMBIENCE = "ambience"
    SFX = "sfx"
    UI = "ui"
    VOICE = "voice"


class AudioChannelStateModel(BaseModel):
    """Runtime state representation of an audio channel/bus."""

    bus: AudioBus = Field(description="The audio bus identifier.")
    volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Base channel volume (0.0 to 1.0).")
    muted: bool = Field(default=False, description="Whether the channel is muted.")

    @property
    def effective_volume(self) -> float:
        """Calculate effective volume taking mute state into account."""
        return 0.0 if self.muted else self.volume


class ActiveTrackModel(BaseModel):
    """Metadata and runtime track state for active music or ambience."""

    file_path: Path = Field(description="Path to the audio file.")
    bus: AudioBus = Field(description="Bus this track is playing on.")
    loop: bool = Field(default=True, description="Whether the track is looping.")
    base_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Track-specific base volume multiplier.")
    fade_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Current fading multiplier (0.0 to 1.0).")
    fade_target: float = Field(default=1.0, ge=0.0, le=1.0, description="Target volume factor for fading.")
    fade_speed: float = Field(default=0.0, ge=0.0, description="Change in volume factor per second.")
    is_fading: bool = Field(default=False, description="Whether the track is currently fading.")
    stop_on_fade_out: bool = Field(default=False, description="Whether to stop track when fade reaches 0.0.")
    player_handle: Any = Field(default=None, description="Low-level audio player handle or reference.")


__all__ = ["ActiveTrackModel", "AudioBus", "AudioChannelStateModel"]
