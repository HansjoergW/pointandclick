"""Unit tests for AudioFadeController."""

import pytest

from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.audio.fade_controller import AudioFadeController
from pacframework.core.audio.models import AudioBus


class TestAudioFadeController:
    """Test suite for AudioFadeController track fading, crossfading, ducking, and volume updates."""

    @pytest.fixture
    def driver(self) -> HeadlessAudioDriver:
        """Fixture providing a fresh HeadlessAudioDriver."""
        return HeadlessAudioDriver()

    @pytest.fixture
    def controller(self, driver: HeadlessAudioDriver) -> AudioFadeController:
        """Fixture providing an AudioFadeController with standard bus volume calculator."""
        return AudioFadeController(
            driver=driver,
            bus_volume_calculator=lambda bus: 0.8 if bus == AudioBus.MUSIC else 0.6,
        )

    def test_play_and_stop_music_immediate(self, controller: AudioFadeController, driver: HeadlessAudioDriver) -> None:
        """Play music immediately without fade starts track at full volume."""
        controller.play_music(file_path="music/theme.ogg", volume=1.0, fade_in_sec=0.0)
        assert controller.current_music is not None
        h = controller.current_music.player_handle
        assert h is not None
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8  # bus 0.8 * 1.0

        controller.stop_music(fade_out_sec=0.0)
        assert controller.current_music is None
        assert h not in driver.active_handles

    def test_crossfade_music(self, controller: AudioFadeController, driver: HeadlessAudioDriver) -> None:
        """Playing new music with crossfade fades out old and fades in new."""
        controller.play_music(file_path="music/intro.ogg", volume=1.0, fade_in_sec=0.0)
        old_h = controller.current_music.player_handle  # type: ignore[union-attr]

        # Trigger crossfade to new track over 2 seconds
        controller.play_music(file_path="music/battle.ogg", volume=1.0, crossfade_sec=2.0)
        new_h = controller.current_music.player_handle  # type: ignore[union-attr]

        assert old_h != new_h
        assert len(controller._fading_out_tracks) == 1
        assert pytest.approx(driver.active_handles[new_h]["volume"]) == 0.0

        # Step 1.0s (halfway)
        controller.update(dt=1.0)
        assert pytest.approx(driver.active_handles[old_h]["volume"], abs=0.05) == 0.4
        assert pytest.approx(driver.active_handles[new_h]["volume"], abs=0.05) == 0.4

        # Step 1.0s (finished)
        controller.update(dt=1.0)
        assert old_h not in driver.active_handles
        assert len(controller._fading_out_tracks) == 0
        assert pytest.approx(driver.active_handles[new_h]["volume"]) == 0.8

    def test_play_ambience_with_fade_in(self, controller: AudioFadeController, driver: HeadlessAudioDriver) -> None:
        """Playing ambience with fade_in advances linearly with dt."""
        controller.play_ambience(file_path="ambience/wind.ogg", volume=1.0, fade_in_sec=1.0)
        assert controller.current_ambience is not None
        h = controller.current_ambience.player_handle
        assert h is not None
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.0

        controller.update(dt=0.5)
        assert pytest.approx(driver.active_handles[h]["volume"], abs=0.05) == 0.3  # bus 0.6 * 0.5

        controller.update(dt=0.5)
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.6

        controller.stop_ambience(fade_out_sec=0.0)
        assert controller.current_ambience is None
        assert h not in driver.active_handles

    def test_ducking_lifecycle(self, controller: AudioFadeController, driver: HeadlessAudioDriver) -> None:
        """Manual and timed ducking reduces music multiplier and restores properly."""
        controller.play_music(file_path="music/theme.ogg", volume=1.0)
        h = controller.current_music.player_handle  # type: ignore[union-attr]
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8

        controller.trigger_ducking(multiplier=0.4, duration_sec=1.0)
        assert controller.is_ducked is True

        controller.update(dt=0.5)
        # Approaches ducking multiplier
        assert controller.current_duck_multiplier < 0.8

        # Step past duration to trigger auto-unduck
        controller.update(dt=1.0)
        assert controller.is_ducked is False

        # Advance unducking
        controller.update(dt=1.0)
        assert pytest.approx(driver.active_handles[h]["volume"]) == 0.8
