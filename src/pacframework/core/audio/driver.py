"""Audio driver abstraction protocol and headless mock driver for testing."""

import contextlib
import logging
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Protocol

logger = logging.getLogger(__name__)


class AudioDriver(Protocol):
    """Protocol defining the interface for low-level audio playback engines."""

    def play(self, *, file_path: Path, volume: float, loop: bool) -> Any:
        """Play a sound file and return a low-level playback handle or object.

        Args:
            file_path: Path to the sound file.
            volume: Playback volume (0.0 to 1.0).
            loop: Whether the sound should loop.

        Returns:
            Handle or player instance for active playback control.
        """
        ...

    def stop(self, *, handle: Any) -> None:
        """Stop an active playback handle.

        Args:
            handle: Low-level player handle returned by play().
        """
        ...

    def set_volume(self, *, handle: Any, volume: float) -> None:
        """Update volume on an active playback handle.

        Args:
            handle: Low-level player handle.
            volume: New volume factor (0.0 to 1.0).
        """
        ...

    def set_pan(self, *, handle: Any, pan: float) -> None:
        """Update stereo pan on an active playback handle.

        Args:
            handle: Low-level player handle.
            pan: Stereo pan factor (-1.0 to 1.0).
        """
        ...

    def preload_sound(self, *, file_path: Path) -> None:
        """Preload a sound into memory/cache ahead of time.

        Args:
            file_path: Path to sound file.
        """
        ...

    def preload_sounds(self, *, file_paths: Sequence[Path]) -> None:
        """Batch preload sounds into memory/cache ahead of time.

        Args:
            file_paths: Sequence of sound file paths to preload.
        """
        ...


class HeadlessAudioDriver:
    """Headless / Null audio driver for testing environments without sound hardware."""

    def __init__(self) -> None:
        """Initialize the HeadlessAudioDriver."""
        self._next_handle_id: int = 1
        self.active_handles: dict[int, dict[str, Any]] = {}
        self.played_history: list[dict[str, Any]] = []
        self.preloaded_sounds: list[Path] = []

    def play(self, *, file_path: Path, volume: float, loop: bool) -> Any:
        """Record synthetic playback without playing physical audio.

        Args:
            file_path: Path to sound file.
            volume: Initial volume.
            loop: Loop flag.

        Returns:
            Integer handle identifier.
        """
        handle_id = self._next_handle_id
        self._next_handle_id += 1
        record = {
            "handle_id": handle_id,
            "file_path": file_path,
            "volume": volume,
            "loop": loop,
            "stopped": False,
        }
        self.active_handles[handle_id] = record
        self.played_history.append(record)
        return handle_id

    def stop(self, *, handle: Any) -> None:
        """Mark synthetic handle as stopped.

        Args:
            handle: Integer handle identifier.
        """
        if handle in self.active_handles:
            self.active_handles[handle]["stopped"] = True
            del self.active_handles[handle]

    def set_volume(self, *, handle: Any, volume: float) -> None:
        """Update synthetic handle volume.

        Args:
            handle: Integer handle identifier.
            volume: New volume level.
        """
        if handle in self.active_handles:
            self.active_handles[handle]["volume"] = volume

    def set_pan(self, *, handle: Any, pan: float) -> None:
        """Update synthetic handle stereo pan.

        Args:
            handle: Integer handle identifier.
            pan: Stereo pan level (-1.0 to 1.0).
        """
        if handle in self.active_handles:
            self.active_handles[handle]["pan"] = max(-1.0, min(1.0, pan))

    def preload_sound(self, *, file_path: Path) -> None:
        """Record preloaded sound in headless driver.

        Args:
            file_path: Path to sound file.
        """
        self.preloaded_sounds.append(file_path)

    def preload_sounds(self, *, file_paths: Sequence[Path]) -> None:
        """Batch preload sounds in headless driver.

        Args:
            file_paths: Sequence of sound file paths to preload.
        """
        for p in file_paths:
            self.preload_sound(file_path=p)


class ArcadeAudioDriver:
    """Arcade / Pyglet-backed audio driver for real runtime playback."""

    def __init__(self) -> None:
        """Initialize the ArcadeAudioDriver."""
        import importlib

        self._arcade = importlib.import_module(name="arcade")
        self._cached_sounds: dict[Path, Any] = {}

    def _get_sound(self, *, file_path: Path) -> Any:
        """Load or retrieve cached Arcade Sound object."""
        if file_path not in self._cached_sounds:
            self._cached_sounds[file_path] = self._arcade.load_sound(path=str(file_path))
        return self._cached_sounds[file_path]

    def preload_sound(self, *, file_path: Path) -> None:
        """Preload an Arcade Sound into cache to avoid playback latency and audio buffer glitches.

        Args:
            file_path: Path to sound file.
        """
        try:
            self._get_sound(file_path=file_path)
        except Exception as e:
            logger.warning("Failed to preload sound '%s': %s", file_path, e)

    def preload_sounds(self, *, file_paths: Sequence[Path]) -> None:
        """Batch preload multiple sound assets into cache.

        Args:
            file_paths: Sequence of sound file paths to preload.
        """
        for p in file_paths:
            self.preload_sound(file_path=p)

    def play(self, *, file_path: Path, volume: float, loop: bool) -> Any:
        """Play sound through Arcade audio backend.

        Args:
            file_path: Path to audio asset.
            volume: Playback volume (0.0 to 1.0).
            loop: Whether the sound loops.

        Returns:
            Arcade/Pyglet player instance or None if playback fails.
        """
        try:
            sound = self._get_sound(file_path=file_path)
            return self._arcade.play_sound(sound=sound, volume=volume, loop=loop)
        except Exception as e:
            logger.warning("Failed to play sound '%s': %s", file_path, e)
            return None

    def stop(self, *, handle: Any) -> None:
        """Stop Arcade sound player.

        Args:
            handle: Player instance.
        """
        if handle is not None:
            with contextlib.suppress(Exception):
                handle.volume = 0.0
                self._arcade.stop_sound(sound=handle)

    def set_volume(self, *, handle: Any, volume: float) -> None:
        """Set volume on Arcade sound player.

        Args:
            handle: Player instance.
            volume: New volume factor.
        """
        if handle is not None:
            with contextlib.suppress(Exception):
                handle.volume = volume

    def set_pan(self, *, handle: Any, pan: float) -> None:
        """Set stereo pan on Arcade sound player.

        Args:
            handle: Player instance.
            pan: Stereo pan factor (-1.0 to 1.0).
        """
        if handle is not None:
            with contextlib.suppress(Exception):
                clamped_pan = max(-1.0, min(1.0, pan))
                handle.pan = clamped_pan


__all__ = ["ArcadeAudioDriver", "AudioDriver", "HeadlessAudioDriver"]
