"""Audio subsystem package exports."""

from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import (
    ArcadeAudioDriver,
    AudioDriver,
    HeadlessAudioDriver,
)
from pacframework.core.audio.emitter import (
    AudioEmitterController,
    calculate_attenuation,
    calculate_stereo_pan,
)
from pacframework.core.audio.models import (
    ActiveTrackModel,
    AttenuationModel,
    AudioBus,
    AudioChannelStateModel,
    AudioEmitterModel,
    AudioEmitterStateModel,
)

__all__ = [
    "ActiveTrackModel",
    "ArcadeAudioDriver",
    "AttenuationModel",
    "AudioBus",
    "AudioChannelStateModel",
    "AudioDriver",
    "AudioEmitterController",
    "AudioEmitterModel",
    "AudioEmitterStateModel",
    "AudioManager",
    "HeadlessAudioDriver",
    "calculate_attenuation",
    "calculate_stereo_pan",
]
