"""Unit tests for static positional audio emitter CRUD, ID validation, and clamping."""

from __future__ import annotations

from pacdesigner.state import audio_emitter_mutator
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import SceneAudioConfig


def _make_static(*, emitter_id: str, x: int = 100, y: int = 200) -> AudioEmitterModel:
    return AudioEmitterModel(
        id=emitter_id,
        file="assets/audio/ambience/hum.wav",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=x, y=y),
    )


def _make_attached(*, emitter_id: str, target_entity_id: str) -> AudioEmitterModel:
    return AudioEmitterModel(
        id=emitter_id,
        file="assets/audio/sfx/chirp.wav",
        bus=AudioBus.SFX,
        target_entity_id=target_entity_id,
    )


class TestAudioEmitterMutator:
    """Verify pure static audio emitter helpers."""

    def test_list_and_get_filter_only_static_emitters(self) -> None:
        scene = SceneIO.create_empty_scene(scene_id="room_audio")
        scene.audio = None
        assert audio_emitter_mutator.list_static_audio_emitters(scene=scene) == []
        assert audio_emitter_mutator.get_static_audio_emitter(scene=scene, emitter_id="e1") is None

        s1 = _make_static(emitter_id="fountain")
        a1 = _make_attached(emitter_id="bat_snd", target_entity_id="bat_1")
        scene.audio = SceneAudioConfig(emitters=[s1, a1])

        assert audio_emitter_mutator.list_static_audio_emitters(scene=scene) == [s1]
        assert audio_emitter_mutator.get_static_audio_emitter(scene=scene, emitter_id="fountain") == s1
        assert audio_emitter_mutator.get_static_audio_emitter(scene=scene, emitter_id="bat_snd") is None

    def test_id_uniqueness_checks_all_emitters_and_rejects_empty(self) -> None:
        scene = SceneIO.create_empty_scene(scene_id="room_audio")
        scene.audio = None
        assert audio_emitter_mutator.is_audio_emitter_id_unique(scene=scene, candidate_id="e1") is True
        assert audio_emitter_mutator.is_audio_emitter_id_unique(scene=scene, candidate_id="   ") is False

        scene.audio = SceneAudioConfig(
            emitters=[
                _make_static(emitter_id="emitter_1"),
                _make_attached(emitter_id="emitter_2", target_entity_id="npc_1"),
            ]
        )
        assert audio_emitter_mutator.is_audio_emitter_id_unique(scene=scene, candidate_id="emitter_1") is False
        assert audio_emitter_mutator.is_audio_emitter_id_unique(scene=scene, candidate_id="emitter_2") is False
        assert (
            audio_emitter_mutator.is_audio_emitter_id_unique(
                scene=scene, candidate_id="emitter_1", exclude_id="emitter_1"
            )
            is True
        )
        assert audio_emitter_mutator.is_audio_emitter_id_unique(scene=scene, candidate_id="emitter_3") is True
        assert audio_emitter_mutator.generate_unique_audio_emitter_id(scene=scene) == "emitter_3"

    def test_clamp_emitter_distances(self) -> None:
        assert audio_emitter_mutator.clamp_emitter_distances(min_distance=-10, max_distance=0) == (0, 1)
        assert audio_emitter_mutator.clamp_emitter_distances(min_distance=200, max_distance=100) == (200, 200)
        assert audio_emitter_mutator.clamp_emitter_distances(min_distance=50, max_distance=300) == (50, 300)

    def test_add_update_and_remove_static_audio_emitter(self) -> None:
        scene = SceneIO.create_empty_scene(scene_id="room_audio")
        scene.audio = None

        e1 = _make_static(emitter_id="emitter_1", x=10, y=20)
        e2 = _make_static(emitter_id="emitter_2", x=30, y=40)
        audio_emitter_mutator.add_static_audio_emitter(scene=scene, emitter=e1)
        audio_emitter_mutator.add_static_audio_emitter(scene=scene, emitter=e2, index=0)

        assert scene.audio is not None
        assert [e.id for e in scene.audio.emitters] == ["emitter_2", "emitter_1"]

        updated = e1.model_copy(update={"id": "fountain", "min_distance": 50})
        assert audio_emitter_mutator.update_static_audio_emitter(scene=scene, emitter_id="emitter_1", updated=updated)
        assert not audio_emitter_mutator.update_static_audio_emitter(scene=scene, emitter_id="missing", updated=updated)
        assert audio_emitter_mutator.get_static_audio_emitter(scene=scene, emitter_id="fountain") == updated

        removed = audio_emitter_mutator.remove_static_audio_emitter(scene=scene, emitter_id="fountain")
        assert removed == (1, updated)
        assert audio_emitter_mutator.remove_static_audio_emitter(scene=scene, emitter_id="fountain") is None
