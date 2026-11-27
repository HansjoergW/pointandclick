"""Unit tests for AudioEmitterManager."""

from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.audio.emitter_manager import AudioEmitterManager
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


class TestAudioEmitterManager:
    """Test suite for AudioEmitterManager lifecycle and spatial emitter updates."""

    def test_register_and_get_emitter(self) -> None:
        """Registering an emitter stores and exposes it via get_emitter and get_all_emitters."""
        driver = HeadlessAudioDriver()
        tracker = AudioEmitterManager(
            driver=driver,
            bus_volume_calculator=lambda *, bus: 0.8,
        )

        model = AudioEmitterModel(
            id="torch_1",
            file="sfx/torch.ogg",
            bus=AudioBus.SFX,
            position=PixelPoint(x=100, y=200),
        )

        inst = tracker.register_emitter(emitter=model)
        assert inst.id == "torch_1"
        assert tracker.get_emitter(emitter_id="torch_1") is inst
        assert tracker.get_emitter(emitter_id="nonexistent") is None
        assert tracker.get_all_emitters() == [inst]

    def test_unregister_emitter_stops_playback(self) -> None:
        """Unregistering an emitter stops it and removes it from tracking."""
        driver = HeadlessAudioDriver()
        tracker = AudioEmitterManager(
            driver=driver,
            bus_volume_calculator=lambda *, bus: 1.0,
        )

        model = AudioEmitterModel(
            id="fountain",
            file="sfx/fountain.ogg",
            bus=AudioBus.SFX,
            position=PixelPoint(x=300, y=100),
        )
        inst = tracker.register_emitter(emitter=model)
        inst.play()
        assert inst.is_playing is True

        tracker.unregister_emitter(emitter_id="fountain")
        assert tracker.get_emitter(emitter_id="fountain") is None
        assert inst.is_playing is False
        assert len(tracker.get_all_emitters()) == 0

    def test_clear_emitters(self) -> None:
        """Clearing emitters stops and removes all active emitters."""
        driver = HeadlessAudioDriver()
        tracker = AudioEmitterManager(
            driver=driver,
            bus_volume_calculator=lambda *, bus: 1.0,
        )

        e1 = tracker.register_emitter(
            emitter=AudioEmitterModel(
                id="e1",
                file="sfx/e1.ogg",
                bus=AudioBus.SFX,
                position=PixelPoint(x=0, y=0),
            )
        )
        e2 = tracker.register_emitter(
            emitter=AudioEmitterModel(
                id="e2",
                file="sfx/e2.ogg",
                bus=AudioBus.SFX,
                position=PixelPoint(x=100, y=100),
            )
        )
        e1.play()
        e2.play()

        tracker.clear_emitters()
        assert tracker.get_all_emitters() == []
        assert e1.is_playing is False
        assert e2.is_playing is False

    def test_update_emitters_with_entity_positions(self) -> None:
        """Updating emitters resolves positions for dynamic target entities."""
        driver = HeadlessAudioDriver()
        tracker = AudioEmitterManager(
            driver=driver,
            bus_volume_calculator=lambda *, bus: 1.0,
        )

        model = AudioEmitterModel(
            id="npc_voice",
            file="sfx/npc.ogg",
            bus=AudioBus.SFX,
            target_entity_id="npc_guard",
            min_distance=50.0,
            max_distance=200.0,
        )
        inst = tracker.register_emitter(emitter=model)

        tracker.update_emitters(
            listener_position=Point(x=100.0, y=100.0),
            camera_center_x=100.0,
            half_viewport_width=320.0,
            entity_positions={"npc_guard": Point(x=100.0, y=120.0)},
        )

        # Distance is 20.0 <= min_distance (50.0) -> full volume 1.0
        assert inst.state.current_distance == 20.0
        assert inst.state.current_volume == 1.0
        assert inst.state.current_pan == 0.0
