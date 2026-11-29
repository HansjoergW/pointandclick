"""Unit tests for the core AudioManager and audio channels."""

from pathlib import Path

import pytest

from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.audio.models import AudioBus, AudioChannelStateModel


class TestAudioModels:
    """Test suite for audio models and channel state calculations."""

    @pytest.mark.constraint("F-FW-AUDIO-001-C-002", hash="287b9")
    def test_channel_state_effective_volume(self) -> None:
        """Verify effective volume handles volume and mute correctly."""
        state = AudioChannelStateModel(bus=AudioBus.MUSIC, volume=0.8, muted=False)
        assert state.effective_volume == 0.8

        state.muted = True
        assert state.effective_volume == 0.0

        state.muted = False
        state.volume = 0.5
        assert state.effective_volume == 0.5


class TestAudioManager:
    """Test suite for AudioManager bus mixing, playback, ducking, and crossfading."""

    @pytest.fixture
    def driver(self) -> HeadlessAudioDriver:
        """Fixture providing a fresh HeadlessAudioDriver instance."""
        return HeadlessAudioDriver()

    @pytest.fixture
    def manager(self, driver: HeadlessAudioDriver) -> AudioManager:
        """Fixture providing an AudioManager initialized with the headless driver."""
        return AudioManager(
            driver=driver,
            master_volume=1.0,
            music_volume=0.8,
            ambience_volume=0.6,
            sfx_volume=0.9,
            ui_volume=0.7,
            voice_volume=1.0,
        )

    @pytest.mark.feature("F-FW-AUDIO-001", hash="ddcd2")
    @pytest.mark.constraint("F-FW-AUDIO-001-C-001", hash="a7f15")
    def test_calculate_bus_volume(self, manager: AudioManager) -> None:
        """Verify master * channel effective volume calculation."""
        # master=1.0, music=0.8
        assert pytest.approx(manager.calculate_bus_volume(bus=AudioBus.MUSIC)) == 0.8

        # Lower master to 0.5
        manager.set_channel_volume(bus=AudioBus.MASTER, volume=0.5)
        assert pytest.approx(manager.calculate_bus_volume(bus=AudioBus.MUSIC)) == 0.4

        # Mute music channel
        manager.set_channel_muted(bus=AudioBus.MUSIC, muted=True)
        assert manager.calculate_bus_volume(bus=AudioBus.MUSIC) == 0.0

    def test_play_sfx_and_ui(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify one-shot SFX and UI sound dispatching."""
        manager.play_sfx(file_path="audio/sfx/click.ogg", volume=0.5)
        assert len(driver.played_history) == 1
        record = driver.played_history[0]
        assert record["file_path"] == Path("audio/sfx/click.ogg")
        assert record["loop"] is False
        # sfx bus = 0.9 * volume 0.5 = 0.45
        assert pytest.approx(record["volume"]) == 0.45

        manager.play_ui(file_path="audio/ui/btn.ogg", volume=1.0)
        assert len(driver.played_history) == 2
        record_ui = driver.played_history[1]
        assert record_ui["file_path"] == Path("audio/ui/btn.ogg")
        # ui bus = 0.7 * 1.0 = 0.7
        assert pytest.approx(record_ui["volume"]) == 0.7

    @pytest.mark.constraint("F-FW-AUDIO-002-C-004", hash="df9a6")
    def test_play_music_and_crossfade(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify playing music and crossfading between two tracks."""
        manager.play_music(file_path="music1.ogg", loop=True, volume=1.0, fade_in_sec=0.0)
        assert len(driver.played_history) == 1
        h1 = manager.current_music.player_handle  # type: ignore[union-attr]
        assert driver.active_handles[h1]["file_path"] == Path("music1.ogg")
        assert pytest.approx(driver.active_handles[h1]["volume"]) == 0.8

        # Play same music again -> should keep playing without restarting
        manager.play_music(file_path="music1.ogg", loop=True)
        assert len(driver.played_history) == 1

        # Crossfade into music2 over 2.0 seconds
        manager.play_music(file_path="music2.ogg", loop=True, crossfade_sec=2.0)
        assert len(driver.played_history) == 2
        h2 = manager.current_music.player_handle  # type: ignore[union-attr]
        assert driver.active_handles[h2]["file_path"] == Path("music2.ogg")
        # Starts at 0.0 fade volume
        assert pytest.approx(driver.active_handles[h2]["volume"]) == 0.0

        # Advance 1.0s (50% of crossfade)
        manager.update(dt=1.0)
        assert pytest.approx(driver.active_handles[h1]["volume"], abs=0.05) == 0.4
        assert pytest.approx(driver.active_handles[h2]["volume"], abs=0.05) == 0.4

        # Advance another 1.0s -> track 1 stopped and removed, track 2 at full volume
        manager.update(dt=1.0)
        assert h1 not in driver.active_handles
        assert pytest.approx(driver.active_handles[h2]["volume"]) == 0.8

    def test_play_music_same_track_adjusts_volume(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify playing the same track with a different volume updates base_volume without restart."""
        manager.play_music(file_path="music1.ogg", loop=True, volume=1.0, fade_in_sec=0.0)
        assert len(driver.played_history) == 1
        h1 = manager.current_music.player_handle  # type: ignore[union-attr]
        assert pytest.approx(driver.active_handles[h1]["volume"]) == 0.8

        manager.play_music(file_path="music1.ogg", loop=True, volume=0.5)
        assert len(driver.played_history) == 1
        assert pytest.approx(driver.active_handles[h1]["volume"]) == 0.4  # 0.8 * 0.5

    def test_stop_music_with_fade_out(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify music fade-out stopping behaviour."""
        manager.play_music(file_path="music.ogg", volume=1.0)
        h = manager.current_music.player_handle  # type: ignore[union-attr]
        assert h in driver.active_handles

        manager.stop_music(fade_out_sec=1.0)
        assert manager.current_music is None
        # Track is still fading out
        assert h in driver.active_handles

        manager.update(dt=0.5)
        assert pytest.approx(driver.active_handles[h]["volume"], abs=0.05) == 0.4

        manager.update(dt=0.6)
        assert h not in driver.active_handles

    def test_play_and_stop_ambience(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify ambience looping, fading in and stopping."""
        manager.play_ambience(file_path="rain.ogg", loop=True, volume=1.0, fade_in_sec=1.0)
        h = manager.current_ambience.player_handle  # type: ignore[union-attr]
        assert driver.active_handles[h]["loop"] is True
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.0

        manager.update(dt=0.5)
        assert pytest.approx(driver.active_handles[h]["volume"], abs=0.05) == 0.3  # ambience 0.6 * 0.5

        manager.update(dt=0.5)
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.6

        manager.stop_ambience(fade_out_sec=0.0)
        assert manager.current_ambience is None
        assert h not in driver.active_handles

    @pytest.mark.feature("F-FW-AUDIO-004", hash="1b95a")
    @pytest.mark.constraint("F-FW-AUDIO-004-C-001", hash="acbf7")
    def test_audio_ducking_with_voice(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify BGM ducks down during voice playback and restores afterwards."""
        manager.play_music(file_path="bgm.ogg", volume=1.0)
        h = manager.current_music.player_handle  # type: ignore[union-attr]
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8

        # Play voice triggers ducking
        manager.play_voice(file_path="voice.ogg", volume=1.0)
        # Advance ducking animation
        manager.update(dt=1.0)
        # Duck factor is 0.3 -> volume = 0.8 * 0.3 = 0.24
        assert pytest.approx(driver.active_handles[h]["volume"], abs=0.05) == 0.24

        # Voice finishes -> turn off ducking
        manager.set_ducking(ducked=False)
        manager.update(dt=1.0)
        # Restores to full volume 0.8
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8

    def test_preload_sounds(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify preloading sounds records paths in driver."""
        manager.preload_sound(file_path="audio/sfx/test.wav")
        assert Path("audio/sfx/test.wav") in driver.preloaded_sounds

        manager.preload_sounds(file_paths=["audio/ui/click.wav", Path("audio/jingles/puzzle_solved.wav")])
        assert Path("audio/ui/click.wav") in driver.preloaded_sounds
        assert Path("audio/jingles/puzzle_solved.wav") in driver.preloaded_sounds

    def test_trigger_ducking_auto_restores(self, manager: AudioManager, driver: HeadlessAudioDriver) -> None:
        """Verify trigger_ducking ducks BGM and auto-restores after duration expires."""
        manager.play_music(file_path="bgm.ogg", volume=1.0)
        h = manager.current_music.player_handle  # type: ignore[union-attr]
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8

        manager.trigger_ducking(multiplier=0.4, duration_sec=1.5)
        # Step into ducking
        manager.update(dt=0.5)
        # Duck factor is 0.4 -> music volume approaches 0.8 * 0.4 = 0.32
        assert pytest.approx(driver.active_handles[h]["volume"], abs=0.05) == 0.32

        # Step 1.0s (total 1.5s elapsed, duration expired)
        manager.update(dt=1.0)
        # Unducking starts, advance to full restore
        manager.update(dt=1.0)
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8
