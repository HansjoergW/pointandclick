"""Functional unit tests for positional audio emitters, distance attenuation, and panning."""

import pytest

from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.audio.emitter import (
    calculate_attenuation,
    calculate_stereo_pan,
)
from pacframework.core.audio.models import (
    AudioBus,
    AudioEmitterModel,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


class TestAttenuationCalculations:
    """Tests for Euclidean distance attenuation calculations and curves."""

    def test_attenuation_inside_min_distance(self) -> None:
        """Distance <= min_distance must produce full volume factor (1.0)."""
        factor = calculate_attenuation(
            distance=50.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="linear",
        )
        assert factor == 1.0

        factor_smooth = calculate_attenuation(
            distance=100.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="smoothstep",
        )
        assert factor_smooth == 1.0

    def test_attenuation_outside_max_distance(self) -> None:
        """Distance >= max_distance must attenuate completely to 0.0."""
        factor = calculate_attenuation(
            distance=550.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="linear",
        )
        assert factor == 0.0

        factor_smooth = calculate_attenuation(
            distance=500.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="smoothstep",
        )
        assert factor_smooth == 0.0

    def test_attenuation_linear_midpoint(self) -> None:
        """Distance at midpoint for linear attenuation must yield 0.5."""
        factor = calculate_attenuation(
            distance=300.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="linear",
        )
        assert pytest.approx(factor, rel=1e-3) == 0.5

    @pytest.mark.constraint("F-FW-AUDIO-003-C-002", hash="240e8")
    def test_attenuation_smoothstep_midpoint(self) -> None:
        """Smoothstep at midpoint (t=0.5) must yield 0.5."""
        # 1 - (3*(0.5)^2 - 2*(0.5)^3) = 1 - (0.75 - 0.25) = 0.5
        factor = calculate_attenuation(
            distance=300.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="smoothstep",
        )
        assert pytest.approx(factor, rel=1e-3) == 0.5

    def test_attenuation_exponential(self) -> None:
        """Exponential attenuation (1-t)^2 at t=0.5 yields 0.25."""
        factor = calculate_attenuation(
            distance=300.0,
            min_distance=100.0,
            max_distance=500.0,
            attenuation_model="exponential",
        )
        assert pytest.approx(factor, rel=1e-3) == 0.25

    def test_attenuation_invalid_distances(self) -> None:
        """When max_distance <= min_distance, attenuation is 0.0 safely."""
        factor = calculate_attenuation(
            distance=150.0,
            min_distance=200.0,
            max_distance=100.0,
            attenuation_model="linear",
        )
        assert factor == 0.0


class TestStereoPanningCalculations:
    """Tests for stereo pan calculations relative to camera viewport center."""

    @pytest.mark.constraint("F-FW-AUDIO-003-C-003", hash="5d790")
    def test_centered_sound_produces_zero_pan(self) -> None:
        """An emitter aligned horizontally with the camera center produces pan 0.0."""
        pan = calculate_stereo_pan(
            emitter_x=500.0,
            camera_center_x=500.0,
            half_viewport_width=400.0,
        )
        assert pan == 0.0

    def test_left_sound_produces_negative_pan(self) -> None:
        """An emitter to the left of the camera center produces negative pan."""
        pan = calculate_stereo_pan(
            emitter_x=300.0,
            camera_center_x=500.0,
            half_viewport_width=400.0,
        )
        assert pytest.approx(pan, rel=1e-3) == -0.5

    def test_right_sound_produces_positive_pan(self) -> None:
        """An emitter to the right of the camera center produces positive pan."""
        pan = calculate_stereo_pan(
            emitter_x=700.0,
            camera_center_x=500.0,
            half_viewport_width=400.0,
        )
        assert pytest.approx(pan, rel=1e-3) == 0.5

    def test_clamped_pan_bounds(self) -> None:
        """Pan is strictly clamped within [-1.0, 1.0]."""
        pan_left = calculate_stereo_pan(
            emitter_x=0.0,
            camera_center_x=600.0,
            half_viewport_width=200.0,
        )
        assert pan_left == -1.0

        pan_right = calculate_stereo_pan(
            emitter_x=1200.0,
            camera_center_x=600.0,
            half_viewport_width=200.0,
        )
        assert pan_right == 1.0


class TestAudioEmitterRuntime:
    """Test runtime AudioEmitter lifecycle, attenuation, and driver interaction."""

    @pytest.fixture
    def driver(self) -> HeadlessAudioDriver:
        return HeadlessAudioDriver()

    @pytest.fixture
    def manager(self, driver: HeadlessAudioDriver) -> AudioManager:
        return AudioManager(
            driver=driver,
            master_volume=1.0,
            ambience_volume=0.8,
            sfx_volume=1.0,
        )

    def test_static_emitter_volume_and_pan_updates(
        self,
        manager: AudioManager,
        driver: HeadlessAudioDriver,
    ) -> None:
        """Verify static emitter updates driver volume and pan as listener moves."""
        model = AudioEmitterModel(
            id="generator",
            file="assets/audio/ambience/generator.wav",
            bus=AudioBus.AMBIENCE,
            position=PixelPoint(x=500, y=300),
            min_distance=100,
            max_distance=500,
            volume=1.0,
            loop=True,
            enable_panning=True,
            attenuation_model="linear",
        )

        emitter = manager.register_emitter(emitter=model)
        assert emitter.id == "generator"
        assert manager.get_emitter(emitter_id="generator") is emitter

        # 1. Listener is right at emitter position (500, 300)
        # Ambience bus volume = 0.8, distance = 0 <= min_dist -> volume factor 1.0 -> effective = 0.8
        manager.update_emitters(
            listener_position=Point(x=500.0, y=300.0),
            camera_center_x=500.0,
            half_viewport_width=400.0,
        )
        assert emitter.is_playing is True
        assert pytest.approx(emitter.state.current_volume, rel=1e-3) == 0.8
        assert emitter.state.current_pan == 0.0

        handle = emitter.state.player_handle
        assert handle in driver.active_handles
        assert pytest.approx(driver.active_handles[handle]["volume"], rel=1e-3) == 0.8
        assert driver.active_handles[handle]["pan"] == 0.0

        # 2. Move listener 300 px away horizontally to x=800, y=300
        # distance = 300, linear factor = 1.0 - (300-100)/(500-100) = 0.5
        # Effective volume = 0.8 * 0.5 = 0.4
        # Camera is at x=700 -> emitter_x(500) - cam_x(700) = -200 -> pan = -200/400 = -0.5
        manager.update_emitters(
            listener_position=Point(x=800.0, y=300.0),
            camera_center_x=700.0,
            half_viewport_width=400.0,
        )
        assert pytest.approx(emitter.state.current_volume, rel=1e-3) == 0.4
        assert pytest.approx(emitter.state.current_pan, rel=1e-3) == -0.5
        assert pytest.approx(driver.active_handles[handle]["volume"], rel=1e-3) == 0.4
        assert pytest.approx(driver.active_handles[handle]["pan"], rel=1e-3) == -0.5

        # 3. Move listener beyond max_distance (e.g. x=1200, y=300 -> distance=700 >= 500)
        manager.update_emitters(
            listener_position=Point(x=1200.0, y=300.0),
            camera_center_x=700.0,
            half_viewport_width=400.0,
        )
        assert emitter.state.current_volume == 0.0
        assert driver.active_handles[handle]["volume"] == 0.0

    def test_dynamic_entity_tracking_emitter(
        self,
        manager: AudioManager,
        driver: HeadlessAudioDriver,
    ) -> None:
        """Verify dynamic emitter tracking moving entity coordinates."""
        model = AudioEmitterModel(
            id="bat_sound",
            file="assets/audio/sfx/bat_chirp.wav",
            bus=AudioBus.SFX,
            target_entity_id="bat_entity",
            min_distance=50,
            max_distance=300,
            volume=1.0,
            attenuation_model="linear",
        )
        emitter = manager.register_emitter(emitter=model)

        # Entity at (200, 100), listener at (200, 100)
        entities = {"bat_entity": Point(x=200.0, y=100.0)}
        manager.update_emitters(
            listener_position=Point(x=200.0, y=100.0),
            camera_center_x=200.0,
            half_viewport_width=300.0,
            entity_positions=entities,
        )
        assert emitter.state.current_position == Point(x=200.0, y=100.0)
        assert pytest.approx(emitter.state.current_volume, rel=1e-3) == 1.0
        assert emitter.state.current_pan == 0.0

        # Entity flies to (500, 100), listener stays at (200, 100) -> distance = 300 (max)
        # Cam center at 350 -> emitter_x(500) - 350 = +150 -> pan = 150/300 = +0.5
        entities = {"bat_entity": Point(x=500.0, y=100.0)}
        manager.update_emitters(
            listener_position=Point(x=200.0, y=100.0),
            camera_center_x=350.0,
            half_viewport_width=300.0,
            entity_positions=entities,
        )
        assert emitter.state.current_position == Point(x=500.0, y=100.0)
        assert emitter.state.current_volume == 0.0
        assert pytest.approx(emitter.state.current_pan, rel=1e-3) == 0.5

    def test_unregister_and_clear_emitters(
        self,
        manager: AudioManager,
        driver: HeadlessAudioDriver,
    ) -> None:
        """Verify unregister and clear methods cleanly stop handles and release state."""
        model1 = AudioEmitterModel(
            id="e1",
            file="assets/audio/e1.wav",
            position=PixelPoint(x=10, y=10),
        )
        model2 = AudioEmitterModel(
            id="e2",
            file="assets/audio/e2.wav",
            position=PixelPoint(x=20, y=20),
        )
        e1 = manager.register_emitter(emitter=model1)
        e2 = manager.register_emitter(emitter=model2)

        manager.update_emitters(
            listener_position=Point(x=10.0, y=10.0),
            camera_center_x=10.0,
            half_viewport_width=100.0,
        )
        h1 = e1.state.player_handle
        h2 = e2.state.player_handle
        assert h1 in driver.active_handles
        assert h2 in driver.active_handles

        # Unregister e1
        manager.unregister_emitter(emitter_id="e1")
        assert manager.get_emitter(emitter_id="e1") is None
        assert h1 not in driver.active_handles

        # Clear remaining
        assert len(manager.get_all_emitters()) == 1
        manager.clear_emitters()
        assert len(manager.get_all_emitters()) == 0
        assert h2 not in driver.active_handles
