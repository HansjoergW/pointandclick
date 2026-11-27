"""Audio subsystem models, channel definitions, and audio state representations."""

from enum import StrEnum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


class AudioBus(StrEnum):
    """Enumeration of standard audio mixer buses."""

    MASTER = "master"
    MUSIC = "music"
    AMBIENCE = "ambience"
    SFX = "sfx"
    UI = "ui"
    VOICE = "voice"


class AttenuationModel(StrEnum):
    """Available distance attenuation falloff curves."""

    LINEAR = "linear"
    SMOOTHSTEP = "smoothstep"
    EXPONENTIAL = "exponential"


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


class AudioEmitterModel(BaseModel):
    """Declarative configuration for a positional audio emitter."""

    id: str = Field(description="Unique emitter identifier.")
    file: str = Field(description="Relative path to audio file.")
    bus: AudioBus = Field(default=AudioBus.AMBIENCE, description="Audio mixer bus.")
    position: PixelPoint | None = Field(default=None, description="Static coordinate origin [x, y] in scene.")
    target_entity_id: str | None = Field(
        default=None, description="Optional ID of a scene drawing or character to attach to."
    )
    min_distance: int = Field(
        default=100, ge=0, description="Radius in virtual pixels within which the emitter is heard at 100% volume."
    )
    max_distance: int = Field(
        default=600, gt=0, description="Radius in virtual pixels beyond which the sound is attenuated to 0%."
    )
    volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Base emitter volume factor.")
    loop: bool = Field(default=True, description="Whether the emitter loops continuously.")
    enable_panning: bool = Field(default=True, description="Whether horizontal stereo panning is enabled.")
    attenuation_model: Literal["linear", "smoothstep", "exponential"] = Field(
        default="smoothstep", description="Attenuation falloff curve."
    )


class AudioEmitterStateModel(BaseModel):
    """Runtime tracking state for an active positional audio emitter."""

    config: AudioEmitterModel = Field(description="Declarative configuration of the emitter.")
    player_handle: Any = Field(default=None, description="Low-level audio driver playback handle.")
    current_position: Point | None = Field(default=None, description="Current resolved coordinates [x, y].")
    current_distance: float = Field(default=0.0, ge=0.0, description="Distance to active listener.")
    current_volume: float = Field(default=0.0, ge=0.0, le=1.0, description="Current effective volume multiplier.")
    current_pan: float = Field(default=0.0, ge=-1.0, le=1.0, description="Current effective stereo pan factor.")
    is_playing: bool = Field(default=False, description="Whether the emitter is actively playing.")


__all__ = [
    "ActiveTrackModel",
    "AttenuationModel",
    "AudioBus",
    "AudioChannelStateModel",
    "AudioEmitterModel",
    "AudioEmitterStateModel",
]
