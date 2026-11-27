"""Positional audio emitter implementation with distance attenuation and stereo panning."""

import math
from typing import Any

from pacframework.core.audio.driver import AudioDriver
from pacframework.core.audio.models import AudioEmitterModel, AudioEmitterStateModel
from pacframework.core.navigation.geometry import Point


def calculate_attenuation(
    *,
    distance: float,
    min_distance: float,
    max_distance: float,
    attenuation_model: str = "smoothstep",
) -> float:
    """Calculate distance attenuation volume multiplier.

    Args:
        distance: Current Euclidean distance between listener and emitter.
        min_distance: Distance within which volume is 100% (1.0).
        max_distance: Distance beyond which volume is 0% (0.0).
        attenuation_model: Falloff model ('linear', 'smoothstep', 'exponential').

    Returns:
        Volume factor between 0.0 and 1.0.
    """
    if max_distance <= min_distance:
        return 0.0
    if distance <= min_distance:
        return 1.0
    if distance >= max_distance:
        return 0.0

    t = (distance - min_distance) / (max_distance - min_distance)
    t = max(0.0, min(1.0, t))

    if attenuation_model == "linear":
        return 1.0 - t
    elif attenuation_model == "exponential":
        return (1.0 - t) ** 2
    else:
        # Default: smoothstep (3t^2 - 2t^3 Hermite interpolation)
        return 1.0 - (3.0 * (t**2) - 2.0 * (t**3))


def calculate_stereo_pan(
    *,
    emitter_x: float,
    camera_center_x: float,
    half_viewport_width: float,
) -> float:
    """Calculate stereo pan based on horizontal distance to camera center.

    Args:
        emitter_x: Horizontal X coordinate of the emitter in world space.
        camera_center_x: Horizontal X coordinate of the camera/listener viewport center.
        half_viewport_width: Half width of the viewport/virtual design screen.

    Returns:
        Stereo pan factor between -1.0 (hard left) and +1.0 (hard right).
    """
    if half_viewport_width <= 0:
        return 0.0

    offset_x = emitter_x - camera_center_x
    pan = offset_x / half_viewport_width
    return max(-1.0, min(1.0, pan))


class AudioEmitterController:
    """Positional audio emitter instance updating runtime volume and panning."""

    def __init__(
        self,
        *,
        config: AudioEmitterModel,
        driver: AudioDriver,
        base_bus_volume_calculator: Any,
    ) -> None:
        """Initialize an active positional audio emitter.

        Args:
            config: Declarative model configuration.
            driver: Low-level audio driver.
            base_bus_volume_calculator: Callable returning current effective bus volume.
        """
        self.config: AudioEmitterModel = config
        self.driver: AudioDriver = driver
        self._calculate_bus_volume = base_bus_volume_calculator
        self.state = AudioEmitterStateModel(config=config)

    @property
    def id(self) -> str:
        """Return emitter unique identifier."""
        return self.config.id

    @property
    def is_playing(self) -> bool:
        """Return whether audio is actively playing."""
        return self.state.is_playing

    def play(self) -> None:
        """Start audio playback if not already playing."""
        if self.state.is_playing and self.state.player_handle is not None:
            return

        handle = self.driver.play(
            file_path=self.config.file,  # type: ignore[arg-type]
            volume=0.0,
            loop=self.config.loop,
        )
        self.state.player_handle = handle
        self.state.is_playing = True

    def stop(self) -> None:
        """Stop active playback and clean up handle."""
        if self.state.player_handle is not None:
            self.driver.stop(handle=self.state.player_handle)
            self.state.player_handle = None
        self.state.is_playing = False
        self.state.current_volume = 0.0

    def update(
        self,
        *,
        emitter_position: Point | None,
        listener_position: Point,
        camera_center_x: float,
        half_viewport_width: float,
    ) -> None:
        """Update distance attenuation and stereo pan.

        Args:
            emitter_position: Current resolved position of the emitter in world space.
            listener_position: Current position of the listener (e.g. player character).
            camera_center_x: Current horizontal center of the active camera/viewport.
            half_viewport_width: Half of the virtual screen width for panning normalization.
        """
        resolved_pos = (
            emitter_position
            if emitter_position is not None
            else (self.config.position.to_point() if self.config.position is not None else None)
        )
        self.state.current_position = resolved_pos

        if resolved_pos is None:
            if self.state.player_handle is not None:
                self.driver.set_volume(handle=self.state.player_handle, volume=0.0)
            self.state.current_volume = 0.0
            return

        # Start playback on first update if not yet started
        if not self.state.is_playing:
            self.play()

        # Calculate distance
        dx = resolved_pos.x - listener_position.x
        dy = resolved_pos.y - listener_position.y
        distance = math.hypot(dx, dy)
        self.state.current_distance = distance

        # Attenuation factor
        attenuation_factor = calculate_attenuation(
            distance=distance,
            min_distance=self.config.min_distance,
            max_distance=self.config.max_distance,
            attenuation_model=self.config.attenuation_model,
        )

        bus_volume = self._calculate_bus_volume(bus=self.config.bus)
        effective_volume = bus_volume * self.config.volume * attenuation_factor
        effective_volume = max(0.0, min(1.0, effective_volume))
        self.state.current_volume = effective_volume

        # Panning
        if self.config.enable_panning:
            pan = calculate_stereo_pan(
                emitter_x=resolved_pos.x,
                camera_center_x=camera_center_x,
                half_viewport_width=half_viewport_width,
            )
        else:
            pan = 0.0
        self.state.current_pan = pan

        # Update driver handle
        if self.state.player_handle is not None:
            self.driver.set_volume(handle=self.state.player_handle, volume=effective_volume)
            self.driver.set_pan(handle=self.state.player_handle, pan=pan)


__all__ = [
    "AudioEmitterController",
    "calculate_attenuation",
    "calculate_stereo_pan",
]
