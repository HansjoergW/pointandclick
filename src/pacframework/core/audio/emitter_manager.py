"""Positional audio emitter manager tracking emitter lifecycle and spatial updates."""

import logging
from collections.abc import Callable

from pacframework.core.audio.driver import AudioDriver
from pacframework.core.audio.emitter import AudioEmitterController
from pacframework.core.audio.models import AudioEmitterModel
from pacframework.core.navigation.geometry import Point

logger = logging.getLogger(__name__)


class AudioEmitterManager:
    """Manages scene-based positional audio emitter instances and spatial positioning."""

    def __init__(
        self,
        *,
        driver: AudioDriver,
        bus_volume_calculator: Callable[..., float],
    ) -> None:
        """Initialize the emitter manager.

        Args:
            driver: AudioDriver used by instantiated emitter controllers.
            bus_volume_calculator: Callable accepting keyword bus=AudioBus and returning effective volume.
        """
        self._driver: AudioDriver = driver
        self._bus_volume_calculator: Callable[..., float] = bus_volume_calculator
        self._emitters: dict[str, AudioEmitterController] = {}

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
            driver=self._driver,
            base_bus_volume_calculator=lambda *, bus: self._bus_volume_calculator(bus=bus),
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


__all__ = ["AudioEmitterManager"]
