"""Audio manager orchestrating audio buses, fading, looping, and ducking."""

import logging
from collections.abc import Sequence
from pathlib import Path

from pacframework.core.audio.driver import ArcadeAudioDriver, AudioDriver, HeadlessAudioDriver
from pacframework.core.audio.emitter import AudioEmitterController
from pacframework.core.audio.emitter_manager import AudioEmitterManager
from pacframework.core.audio.fade_controller import AudioFadeController
from pacframework.core.audio.models import (
    ActiveTrackModel,
    AudioBus,
    AudioChannelStateModel,
    AudioEmitterModel,
)
from pacframework.core.navigation.geometry import Point

logger = logging.getLogger(__name__)


class AudioManager:
    """Central engine audio service managing channels, crossfading, ducking, and playback."""

    def __init__(
        self,
        *,
        driver: AudioDriver | None = None,
        master_volume: float = 1.0,
        music_volume: float = 1.0,
        ambience_volume: float = 1.0,
        sfx_volume: float = 1.0,
        ui_volume: float = 1.0,
        voice_volume: float = 1.0,
        muted: bool = False,
    ) -> None:
        """Initialize the AudioManager with specified driver and initial bus volumes.

        Args:
            driver: Optional custom AudioDriver. If None, defaults to ArcadeAudioDriver or HeadlessAudioDriver.
            master_volume: Initial master volume factor.
            music_volume: Initial music volume factor.
            ambience_volume: Initial ambience volume factor.
            sfx_volume: Initial SFX volume factor.
            ui_volume: Initial UI volume factor.
            voice_volume: Initial Voice volume factor.
            muted: Global mute flag.
        """
        if driver is not None:
            self.driver: AudioDriver = driver
        else:
            try:
                self.driver = ArcadeAudioDriver()
            except Exception:
                self.driver = HeadlessAudioDriver()

        self._channels: dict[AudioBus, AudioChannelStateModel] = {
            AudioBus.MASTER: AudioChannelStateModel(bus=AudioBus.MASTER, volume=master_volume, muted=muted),
            AudioBus.MUSIC: AudioChannelStateModel(bus=AudioBus.MUSIC, volume=music_volume),
            AudioBus.AMBIENCE: AudioChannelStateModel(bus=AudioBus.AMBIENCE, volume=ambience_volume),
            AudioBus.SFX: AudioChannelStateModel(bus=AudioBus.SFX, volume=sfx_volume),
            AudioBus.UI: AudioChannelStateModel(bus=AudioBus.UI, volume=ui_volume),
            AudioBus.VOICE: AudioChannelStateModel(bus=AudioBus.VOICE, volume=voice_volume),
        }

        self._fade_controller = AudioFadeController(
            driver=self.driver,
            bus_volume_calculator=lambda *, bus: self.calculate_bus_volume(bus=bus),
        )
        self._emitter_tracker = AudioEmitterManager(
            driver=self.driver,
            bus_volume_calculator=lambda *, bus: self.calculate_bus_volume(bus=bus),
        )

    @property
    def current_music(self) -> ActiveTrackModel | None:
        """Return currently active music track model."""
        return self._fade_controller.current_music

    @property
    def current_ambience(self) -> ActiveTrackModel | None:
        """Return currently active ambience track model."""
        return self._fade_controller.current_ambience

    @property
    def _is_ducked(self) -> bool:
        """Return ducking state from fade controller."""
        return self._fade_controller.is_ducked

    @property
    def _fading_out_tracks(self) -> list[ActiveTrackModel]:
        """Return currently fading out tracks from fade controller."""
        return self._fade_controller._fading_out_tracks

    def preload_sound(self, *, file_path: Path | str) -> None:
        """Preload a sound asset ahead of time into audio driver cache.

        Args:
            file_path: Path to sound file.
        """
        self.driver.preload_sound(file_path=Path(file_path))

    def preload_sounds(self, *, file_paths: Sequence[Path | str]) -> None:
        """Batch preload sound assets ahead of time into audio driver cache.

        Args:
            file_paths: Sequence of sound file paths to preload.
        """
        paths = [Path(p) for p in file_paths]
        self.driver.preload_sounds(file_paths=paths)

    def get_channel_state(self, *, bus: AudioBus) -> AudioChannelStateModel:
        """Get the channel state object for a bus.

        Args:
            bus: Audio bus enum.

        Returns:
            The AudioChannelStateModel for the bus.
        """
        return self._channels[bus]

    def set_channel_volume(self, *, bus: AudioBus | str, volume: float) -> None:
        """Set base volume for a specific bus.

        Args:
            bus: AudioBus or string name of the bus.
            volume: Volume level between 0.0 and 1.0.
        """
        bus_enum = AudioBus(bus) if isinstance(bus, str) else bus
        self._channels[bus_enum].volume = max(0.0, min(1.0, volume))
        self._fade_controller.update_playing_volumes()

    def set_channel_muted(self, *, bus: AudioBus | str, muted: bool) -> None:
        """Set mute flag for a specific bus.

        Args:
            bus: AudioBus or string name.
            muted: Whether to mute this channel.
        """
        bus_enum = AudioBus(bus) if isinstance(bus, str) else bus
        self._channels[bus_enum].muted = muted
        self._fade_controller.update_playing_volumes()

    def calculate_bus_volume(self, *, bus: AudioBus) -> float:
        """Calculate effective bus volume combining Master and Channel volumes.

        Args:
            bus: The target AudioBus.

        Returns:
            Calculated volume factor (0.0 to 1.0).
        """
        master_eff = self._channels[AudioBus.MASTER].effective_volume
        channel_eff = self._channels[bus].effective_volume
        return master_eff * channel_eff

    def play_music(
        self,
        *,
        file_path: Path | str,
        loop: bool = True,
        volume: float = 1.0,
        fade_in_sec: float = 0.0,
        crossfade_sec: float = 0.0,
    ) -> None:
        """Play or crossfade background music.

        Args:
            file_path: Audio file path.
            loop: Whether the track loops.
            volume: Base track volume multiplier.
            fade_in_sec: Fade-in duration in seconds.
            crossfade_sec: If existing music is playing, duration to crossfade.
        """
        self._fade_controller.play_music(
            file_path=file_path,
            loop=loop,
            volume=volume,
            fade_in_sec=fade_in_sec,
            crossfade_sec=crossfade_sec,
        )

    def stop_music(self, *, fade_out_sec: float = 0.0) -> None:
        """Stop current background music with optional fade-out.

        Args:
            fade_out_sec: Duration of fade out in seconds.
        """
        self._fade_controller.stop_music(fade_out_sec=fade_out_sec)

    def play_ambience(
        self,
        *,
        file_path: Path | str,
        loop: bool = True,
        volume: float = 1.0,
        fade_in_sec: float = 0.0,
    ) -> None:
        """Play background ambience loop.

        Args:
            file_path: Audio file path.
            loop: Whether the track loops.
            volume: Base track volume multiplier.
            fade_in_sec: Fade-in duration in seconds.
        """
        self._fade_controller.play_ambience(
            file_path=file_path,
            loop=loop,
            volume=volume,
            fade_in_sec=fade_in_sec,
        )

    def stop_ambience(self, *, fade_out_sec: float = 0.0) -> None:
        """Stop current background ambience.

        Args:
            fade_out_sec: Duration of fade out in seconds.
        """
        self._fade_controller.stop_ambience(fade_out_sec=fade_out_sec)

    def play_sfx(self, *, file_path: Path | str, volume: float = 1.0) -> None:
        """Play one-shot SFX sound.

        Args:
            file_path: Sound file path.
            volume: Sound volume factor.
        """
        bus_vol = self.calculate_bus_volume(bus=AudioBus.SFX)
        self.driver.play(file_path=Path(file_path), volume=bus_vol * volume, loop=False)

    def play_ui(self, *, file_path: Path | str, volume: float = 1.0) -> None:
        """Play one-shot UI feedback sound.

        Args:
            file_path: Sound file path.
            volume: Sound volume factor.
        """
        bus_vol = self.calculate_bus_volume(bus=AudioBus.UI)
        self.driver.play(file_path=Path(file_path), volume=bus_vol * volume, loop=False)

    def play_voice(self, *, file_path: Path | str, volume: float = 1.0) -> None:
        """Play voice audio clip and trigger ducking.

        Args:
            file_path: Sound file path.
            volume: Sound volume factor.
        """
        bus_vol = self.calculate_bus_volume(bus=AudioBus.VOICE)
        self.driver.play(file_path=Path(file_path), volume=bus_vol * volume, loop=False)
        self.set_ducking(ducked=True)

    def set_ducking(self, *, ducked: bool) -> None:
        """Enable or disable background music audio ducking.

        Args:
            ducked: True to duck BGM, False to restore normal volume.
        """
        self._fade_controller.set_ducking(ducked=ducked)

    def trigger_ducking(self, *, multiplier: float = 0.4, duration_sec: float = 2.0) -> None:
        """Temporarily duck background music for a defined duration.

        Args:
            multiplier: Target volume multiplier when ducked (0.0 to 1.0).
            duration_sec: Duration in seconds to stay ducked before auto-restoring.
        """
        self._fade_controller.trigger_ducking(multiplier=multiplier, duration_sec=duration_sec)

    def update(self, *, dt: float) -> None:
        """Per-frame update method to advance fading and ducking animations.

        Args:
            dt: Delta time in seconds since last frame.
        """
        self._fade_controller.update(dt=dt)

    def register_emitter(self, *, emitter: AudioEmitterModel) -> AudioEmitterController:
        """Register and start tracking a positional audio emitter.

        Args:
            emitter: Declarative AudioEmitterModel.

        Returns:
            The newly created AudioEmitterController instance.
        """
        return self._emitter_tracker.register_emitter(emitter=emitter)

    def unregister_emitter(self, *, emitter_id: str) -> None:
        """Stop and unregister an audio emitter by ID.

        Args:
            emitter_id: Unique emitter identifier.
        """
        self._emitter_tracker.unregister_emitter(emitter_id=emitter_id)

    def clear_emitters(self) -> None:
        """Stop and clear all active scene audio emitters."""
        self._emitter_tracker.clear_emitters()

    def get_emitter(self, *, emitter_id: str) -> AudioEmitterController | None:
        """Get an active AudioEmitterController by its identifier.

        Args:
            emitter_id: Unique emitter identifier.

        Returns:
            AudioEmitterController instance or None if not registered.
        """
        return self._emitter_tracker.get_emitter(emitter_id=emitter_id)

    def get_all_emitters(self) -> list[AudioEmitterController]:
        """Return list of all registered positional audio emitters.

        Returns:
            List of AudioEmitterController instances.
        """
        return self._emitter_tracker.get_all_emitters()

    def update_emitters(
        self,
        *,
        listener_position: Point,
        camera_center_x: float,
        half_viewport_width: float,
        entity_positions: dict[str, Point] | None = None,
    ) -> None:
        """Update runtime attenuation and panning for all registered emitters.

        Args:
            listener_position: Current world coordinates of listener (player character).
            camera_center_x: Horizontal center of the camera viewport in world space.
            half_viewport_width: Half-width of the design viewport for stereo panning normalization.
            entity_positions: Optional dictionary mapping entity IDs to current world Point coordinates.
        """
        self._emitter_tracker.update_emitters(
            listener_position=listener_position,
            camera_center_x=camera_center_x,
            half_viewport_width=half_viewport_width,
            entity_positions=entity_positions,
        )


__all__ = ["AudioManager"]
