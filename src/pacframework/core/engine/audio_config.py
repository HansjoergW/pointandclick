"""Configuration models for engine audio buses and volume levels."""

from pydantic import BaseModel, Field


class AudioConfig(BaseModel):
    """Audio bus settings and volume levels."""

    master_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Master volume multiplier.")
    music_volume: float = Field(default=0.8, ge=0.0, le=1.0, description="Music bus volume multiplier.")
    ambience_volume: float = Field(default=0.7, ge=0.0, le=1.0, description="Ambience bus volume multiplier.")
    sfx_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="SFX bus volume multiplier.")
    ui_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="UI bus volume multiplier.")
    voice_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Voice bus volume multiplier.")
    ui_click_sound: str | None = Field(default=None, description="Optional relative path to default UI click sound.")
    puzzle_solved_sound: str | None = Field(
        default=None, description="Optional relative path to victory / puzzle solved jingle."
    )
    action_failed_sound: str | None = Field(
        default=None, description="Optional relative path to failure / cannot do jingle."
    )
    preload_sounds: list[str] = Field(
        default_factory=list, description="List of relative sound paths to preload on startup."
    )
    mute: bool = Field(default=False, description="Global master mute toggle.")


__all__ = ["AudioConfig"]
