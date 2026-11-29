"""Unit tests for the low-level AudioDriver protocol, ArcadeAudioDriver, and HeadlessAudioDriver."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.core.audio.driver import ArcadeAudioDriver, HeadlessAudioDriver


class TestHeadlessAudioDriver:
    """Test suite for HeadlessAudioDriver synthetic tracking."""

    @pytest.mark.constraint("F-FW-AUDIO-004-C-002", hash="96b40")
    def test_play_and_stop_and_volume(self) -> None:
        """Verify playback handle allocation, volume adjustment, and stopping."""
        driver = HeadlessAudioDriver()
        handle = driver.play(file_path=Path("sfx/test.wav"), volume=0.5, loop=True)
        assert handle == 1
        assert driver.active_handles[handle]["volume"] == 0.5
        assert driver.active_handles[handle]["loop"] is True

        driver.set_volume(handle=handle, volume=0.8)
        assert driver.active_handles[handle]["volume"] == 0.8

        driver.stop(handle=handle)
        assert handle not in driver.active_handles
        assert len(driver.played_history) == 1
        assert driver.played_history[0]["stopped"] is True


class TestArcadeAudioDriver:
    """Test suite for ArcadeAudioDriver wrapping arcade audio backend."""

    def test_play_stop_volume_with_mocked_arcade(self) -> None:
        """Verify ArcadeAudioDriver delegates to arcade load_sound, play_sound, stop_sound."""
        driver = ArcadeAudioDriver()

        # Mock internal arcade module
        mock_arcade = MagicMock()
        mock_sound = MagicMock()
        mock_player = MagicMock()
        mock_arcade.load_sound.return_value = mock_sound
        mock_arcade.play_sound.return_value = mock_player
        driver._arcade = mock_arcade

        test_path = Path("audio/music/test.ogg")
        player = driver.play(file_path=test_path, volume=0.75, loop=True)

        assert player == mock_player
        mock_arcade.load_sound.assert_called_once_with(path=str(test_path))
        mock_arcade.play_sound.assert_called_once_with(sound=mock_sound, volume=0.75, loop=True)

        # Cached sound retrieval
        driver.play(file_path=test_path, volume=0.5, loop=False)
        assert mock_arcade.load_sound.call_count == 1  # reused cache

        # Set volume
        driver.set_volume(handle=player, volume=0.3)
        assert player.volume == 0.3

        # Stop
        driver.stop(handle=player)
        mock_arcade.stop_sound.assert_called_once_with(player=player)

    def test_play_handles_exception_gracefully(self) -> None:
        """Verify driver returns None when sound loading/playback fails."""
        driver = ArcadeAudioDriver()
        mock_arcade = MagicMock()
        mock_arcade.load_sound.side_effect = RuntimeError("Audio device not found")
        driver._arcade = mock_arcade

        handle = driver.play(file_path=Path("invalid.ogg"), volume=1.0, loop=False)
        assert handle is None
