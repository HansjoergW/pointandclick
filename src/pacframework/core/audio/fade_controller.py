"""Audio fading and ducking controller for music and ambience tracks."""

import logging
from collections.abc import Callable
from pathlib import Path

from pacframework.core.audio.driver import AudioDriver
from pacframework.core.audio.models import ActiveTrackModel, AudioBus

logger = logging.getLogger(__name__)


class AudioFadeController:
    """Manages active music/ambience tracks, crossfades, volume fading, and ducking state."""

    def __init__(
        self,
        *,
        driver: AudioDriver,
        bus_volume_calculator: Callable[..., float],
    ) -> None:
        """Initialize the AudioFadeController.

        Args:
            driver: Low-level audio driver.
            bus_volume_calculator: Callable accepting keyword bus=AudioBus and returning effective volume factor.
        """
        self._driver: AudioDriver = driver
        self._bus_volume_calculator: Callable[..., float] = bus_volume_calculator

        self.current_music: ActiveTrackModel | None = None
        self.current_ambience: ActiveTrackModel | None = None
        self._fading_out_tracks: list[ActiveTrackModel] = []

        # Audio ducking state
        self._is_ducked: bool = False
        self._duck_factor: float = 0.3  # Target multiplier when ducked
        self._duck_speed: float = 2.0  # Speed per second to transition ducking
        self._current_duck_multiplier: float = 1.0
        self._duck_timer: float = 0.0  # Optional auto-unduck countdown timer

    @property
    def is_ducked(self) -> bool:
        """Return whether audio ducking is currently active."""
        return self._is_ducked

    @property
    def current_duck_multiplier(self) -> float:
        """Return the current ducking multiplier applied to music."""
        return self._current_duck_multiplier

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
                self.update_playing_volumes()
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
                self._driver.stop(handle=self.current_music.player_handle)
            self.current_music = None

        initial_fade = 0.0 if effective_fade > 0.0 else 1.0
        bus_vol = self._bus_volume_calculator(bus=AudioBus.MUSIC)
        duck_vol = self._current_duck_multiplier
        calc_vol = bus_vol * volume * initial_fade * duck_vol

        handle = self._driver.play(file_path=path, volume=calc_vol, loop=loop)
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
            self._driver.stop(handle=self.current_music.player_handle)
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
                self.update_playing_volumes()
            return

        if self.current_ambience:
            if fade_in_sec > 0.0:
                self.current_ambience.is_fading = True
                self.current_ambience.fade_target = 0.0
                self.current_ambience.fade_speed = 1.0 / fade_in_sec
                self.current_ambience.stop_on_fade_out = True
                self._fading_out_tracks.append(self.current_ambience)
            else:
                self._driver.stop(handle=self.current_ambience.player_handle)
            self.current_ambience = None

        initial_fade = 0.0 if fade_in_sec > 0.0 else 1.0
        bus_vol = self._bus_volume_calculator(bus=AudioBus.AMBIENCE)
        calc_vol = bus_vol * volume * initial_fade

        handle = self._driver.play(file_path=path, volume=calc_vol, loop=loop)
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
            self._driver.stop(handle=self.current_ambience.player_handle)
            self.current_ambience = None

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
                self._driver.stop(handle=track.player_handle)
            else:
                remaining_fading.append(track)
        self._fading_out_tracks = remaining_fading

        # Apply updated volume levels
        self.update_playing_volumes()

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

    def update_playing_volumes(self) -> None:
        """Recalculate and push current volumes to active player handles."""
        # Update current music
        if self.current_music and self.current_music.player_handle is not None:
            bus_vol = self._bus_volume_calculator(bus=AudioBus.MUSIC)
            track_vol = self.current_music.base_volume * self.current_music.fade_volume
            final_vol = bus_vol * track_vol * self._current_duck_multiplier
            self._driver.set_volume(handle=self.current_music.player_handle, volume=final_vol)

        # Update current ambience
        if self.current_ambience and self.current_ambience.player_handle is not None:
            bus_vol = self._bus_volume_calculator(bus=AudioBus.AMBIENCE)
            final_vol = bus_vol * self.current_ambience.base_volume * self.current_ambience.fade_volume
            self._driver.set_volume(handle=self.current_ambience.player_handle, volume=final_vol)

        # Update fading out tracks
        for track in self._fading_out_tracks:
            if track.player_handle is not None:
                bus_vol = self._bus_volume_calculator(bus=track.bus)
                duck = self._current_duck_multiplier if track.bus == AudioBus.MUSIC else 1.0
                final_vol = bus_vol * track.base_volume * track.fade_volume * duck
                self._driver.set_volume(handle=track.player_handle, volume=final_vol)


__all__ = ["AudioFadeController"]
