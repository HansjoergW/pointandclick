"""Audio manager orchestrating audio buses, fading, looping, and ducking."""

import logging
from collections.abc import Sequence
from pathlib import Path

from pacframework.core.audio.driver import ArcadeAudioDriver, AudioDriver, HeadlessAudioDriver
from pacframework.core.audio.emitter import AudioEmitterController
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

        self.current_music: ActiveTrackModel | None = None
        self.current_ambience: ActiveTrackModel | None = None
        self._fading_out_tracks: list[ActiveTrackModel] = []
        self._emitters: dict[str, AudioEmitterController] = {}

        # Audio ducking state
        self._is_ducked: bool = False
        self._duck_factor: float = 0.3  # Target multiplier when ducked
        self._duck_speed: float = 2.0  # Speed per second to transition ducking
        self._current_duck_multiplier: float = 1.0
        self._duck_timer: float = 0.0  # Optional auto-unduck countdown timer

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
        self._update_playing_volumes()

    def set_channel_muted(self, *, bus: AudioBus | str, muted: bool) -> None:
        """Set mute flag for a specific bus.

        Args:
            bus: AudioBus or string name.
            muted: Whether to mute this channel.
        """
        bus_enum = AudioBus(bus) if isinstance(bus, str) else bus
        self._channels[bus_enum].muted = muted
        self._update_playing_volumes()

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
        path = Path(file_path)
        resolved_path = path.resolve()

        # If already playing this exact track and not fading out, smoothly adjust volume if changed
        if (
            self.current_music
            and self.current_music.file_path.resolve() == resolved_path
            and not self.current_music.stop_on_fade_out
        ):
            if abs(self.current_music.base_volume - volume) > 0.01:
                self.current_music.base_volume = volume
                self._update_playing_volumes()
            return

        effective_fade = crossfade_sec if crossfade_sec > 0.0 else fade_in_sec

        # Fade out current music if exists
        if self.current_music:
            if effective_fade > 0.0:
                self.current_music.is_fading = True
                self.current_music.fade_target = 0.0
                self.current_music.fade_speed = 1.0 / effective_fade
                self.current_music.stop_on_fade_out = True
                self._fading_out_tracks.append(self.current_music)
            else:
                self.driver.stop(handle=self.current_music.player_handle)
            self.current_music = None

        initial_fade = 0.0 if effective_fade > 0.0 else 1.0
        bus_vol = self.calculate_bus_volume(bus=AudioBus.MUSIC)
        duck_vol = self._current_duck_multiplier
        calc_vol = bus_vol * volume * initial_fade * duck_vol

        handle = self.driver.play(file_path=path, volume=calc_vol, loop=loop)
        track = ActiveTrackModel(
            file_path=path,
            bus=AudioBus.MUSIC,
            loop=loop,
            base_volume=volume,
            fade_volume=initial_fade,
            fade_target=1.0,
            fade_speed=1.0 / effective_fade if effective_fade > 0.0 else 0.0,
            is_fading=effective_fade > 0.0,
            stop_on_fade_out=False,
            player_handle=handle,
        )
        self.current_music = track

    def stop_music(self, *, fade_out_sec: float = 0.0) -> None:
        """Stop current background music with optional fade-out.

        Args:
            fade_out_sec: Duration of fade out in seconds.
        """
        if not self.current_music:
            return

        if fade_out_sec > 0.0:
            self.current_music.is_fading = True
            self.current_music.fade_target = 0.0
            self.current_music.fade_speed = 1.0 / fade_out_sec
            self.current_music.stop_on_fade_out = True
            self._fading_out_tracks.append(self.current_music)
            self.current_music = None
        else:
            self.driver.stop(handle=self.current_music.player_handle)
            self.current_music = None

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
        path = Path(file_path)
        resolved_path = path.resolve()
        if (
            self.current_ambience
            and self.current_ambience.file_path.resolve() == resolved_path
            and not self.current_ambience.stop_on_fade_out
        ):
            if abs(self.current_ambience.base_volume - volume) > 0.01:
                self.current_ambience.base_volume = volume
                self._update_playing_volumes()
            return

        if self.current_ambience:
            if fade_in_sec > 0.0:
                self.current_ambience.is_fading = True
                self.current_ambience.fade_target = 0.0
                self.current_ambience.fade_speed = 1.0 / fade_in_sec
                self.current_ambience.stop_on_fade_out = True
                self._fading_out_tracks.append(self.current_ambience)
            else:
                self.driver.stop(handle=self.current_ambience.player_handle)
            self.current_ambience = None

        initial_fade = 0.0 if fade_in_sec > 0.0 else 1.0
        bus_vol = self.calculate_bus_volume(bus=AudioBus.AMBIENCE)
        calc_vol = bus_vol * volume * initial_fade

        handle = self.driver.play(file_path=path, volume=calc_vol, loop=loop)
        track = ActiveTrackModel(
            file_path=path,
            bus=AudioBus.AMBIENCE,
            loop=loop,
            base_volume=volume,
            fade_volume=initial_fade,
            fade_target=1.0,
            fade_speed=1.0 / fade_in_sec if fade_in_sec > 0.0 else 0.0,
            is_fading=fade_in_sec > 0.0,
            stop_on_fade_out=False,
            player_handle=handle,
        )
        self.current_ambience = track

    def stop_ambience(self, *, fade_out_sec: float = 0.0) -> None:
        """Stop current background ambience.

        Args:
            fade_out_sec: Duration of fade out in seconds.
        """
        if not self.current_ambience:
            return

        if fade_out_sec > 0.0:
            self.current_ambience.is_fading = True
            self.current_ambience.fade_target = 0.0
            self.current_ambience.fade_speed = 1.0 / fade_out_sec
            self.current_ambience.stop_on_fade_out = True
            self._fading_out_tracks.append(self.current_ambience)
            self.current_ambience = None
        else:
            self.driver.stop(handle=self.current_ambience.player_handle)
            self.current_ambience = None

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
        self._is_ducked = ducked
        if not ducked:
            self._duck_timer = 0.0

    def trigger_ducking(self, *, multiplier: float = 0.4, duration_sec: float = 2.0) -> None:
        """Temporarily duck background music for a defined duration.

        Args:
            multiplier: Target volume multiplier when ducked (0.0 to 1.0).
            duration_sec: Duration in seconds to stay ducked before auto-restoring.
        """
        self._duck_factor = max(0.0, min(1.0, multiplier))
        self._is_ducked = True
        self._duck_timer = max(self._duck_timer, duration_sec)

    def update(self, *, dt: float) -> None:
        """Per-frame update method to advance fading and ducking animations.

        Args:
            dt: Delta time in seconds since last frame.
        """
        if dt <= 0.0:
            return

        # Update timed ducking countdown
        if self._duck_timer > 0.0:
            self._duck_timer -= dt
            if self._duck_timer <= 0.0:
                self._duck_timer = 0.0
                self._is_ducked = False

        # Update ducking factor
        target_duck = self._duck_factor if self._is_ducked else 1.0
        if self._current_duck_multiplier != target_duck:
            if self._current_duck_multiplier < target_duck:
                self._current_duck_multiplier = min(target_duck, self._current_duck_multiplier + self._duck_speed * dt)
            else:
                self._current_duck_multiplier = max(target_duck, self._current_duck_multiplier - self._duck_speed * dt)

        # Update active music
        if self.current_music:
            self._update_track_fade(track=self.current_music, dt=dt)

        # Update active ambience
        if self.current_ambience:
            self._update_track_fade(track=self.current_ambience, dt=dt)

        # Update fading out tracks
        remaining_fading: list[ActiveTrackModel] = []
        for track in self._fading_out_tracks:
            self._update_track_fade(track=track, dt=dt)
            if track.fade_volume <= 0.0 and track.stop_on_fade_out:
                self.driver.stop(handle=track.player_handle)
            else:
                remaining_fading.append(track)
        self._fading_out_tracks = remaining_fading

        # Apply updated volume levels
        self._update_playing_volumes()

    def _update_track_fade(self, *, track: ActiveTrackModel, dt: float) -> None:
        """Advance fading for a specific track."""
        if not track.is_fading or track.fade_speed <= 0.0:
            return

        if track.fade_volume < track.fade_target:
            track.fade_volume = min(track.fade_target, track.fade_volume + track.fade_speed * dt)
            if track.fade_volume >= track.fade_target:
                track.is_fading = False
        elif track.fade_volume > track.fade_target:
            track.fade_volume = max(track.fade_target, track.fade_volume - track.fade_speed * dt)
            if track.fade_volume <= track.fade_target:
                track.is_fading = False

    def _update_playing_volumes(self) -> None:
        """Recalculate and push current volumes to active player handles."""
        # Update current music
        if self.current_music and self.current_music.player_handle is not None:
            bus_vol = self.calculate_bus_volume(bus=AudioBus.MUSIC)
            track_vol = self.current_music.base_volume * self.current_music.fade_volume
            final_vol = bus_vol * track_vol * self._current_duck_multiplier
            self.driver.set_volume(handle=self.current_music.player_handle, volume=final_vol)

        # Update current ambience
        if self.current_ambience and self.current_ambience.player_handle is not None:
            bus_vol = self.calculate_bus_volume(bus=AudioBus.AMBIENCE)
            final_vol = bus_vol * self.current_ambience.base_volume * self.current_ambience.fade_volume
            self.driver.set_volume(handle=self.current_ambience.player_handle, volume=final_vol)

        # Update fading out tracks
        for track in self._fading_out_tracks:
            if track.player_handle is not None:
                bus_vol = self.calculate_bus_volume(bus=track.bus)
                duck = self._current_duck_multiplier if track.bus == AudioBus.MUSIC else 1.0
                final_vol = bus_vol * track.base_volume * track.fade_volume * duck
                self.driver.set_volume(handle=track.player_handle, volume=final_vol)

    def register_emitter(self, *, emitter: AudioEmitterModel) -> AudioEmitterController:
        """Register and start tracking a positional audio emitter.

        Args:
            emitter: Declarative AudioEmitterModel.

        Returns:
            The newly created AudioEmitterController instance.
        """
        if emitter.id in self._emitters:
            self.unregister_emitter(emitter_id=emitter.id)

        inst = AudioEmitterController(
            config=emitter,
            driver=self.driver,
            base_bus_volume_calculator=lambda bus: self.calculate_bus_volume(bus=bus),
        )
        self._emitters[emitter.id] = inst
        return inst

    def unregister_emitter(self, *, emitter_id: str) -> None:
        """Stop and unregister an audio emitter by ID.

        Args:
            emitter_id: Unique emitter identifier.
        """
        if emitter_id in self._emitters:
            self._emitters[emitter_id].stop()
            del self._emitters[emitter_id]

    def clear_emitters(self) -> None:
        """Stop and clear all active scene audio emitters."""
        for emitter in list(self._emitters.values()):
            emitter.stop()
        self._emitters.clear()

    def get_emitter(self, *, emitter_id: str) -> AudioEmitterController | None:
        """Get an active AudioEmitterController by its identifier.

        Args:
            emitter_id: Unique emitter identifier.

        Returns:
            AudioEmitterController instance or None if not registered.
        """
        return self._emitters.get(emitter_id)

    def get_all_emitters(self) -> list[AudioEmitterController]:
        """Return list of all registered positional audio emitters.

        Returns:
            List of AudioEmitterController instances.
        """
        return list(self._emitters.values())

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
        positions = entity_positions or {}
        for emitter in self._emitters.values():
            resolved_pos = None
            if emitter.config.target_entity_id and emitter.config.target_entity_id in positions:
                resolved_pos = positions[emitter.config.target_entity_id]

            emitter.update(
                emitter_position=resolved_pos,
                listener_position=listener_position,
                camera_center_x=camera_center_x,
                half_viewport_width=half_viewport_width,
            )


__all__ = ["AudioManager"]
