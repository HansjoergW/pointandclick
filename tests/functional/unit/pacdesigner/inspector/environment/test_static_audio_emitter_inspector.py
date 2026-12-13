"""Unit tests for StaticAudioEmitterInspector."""

from __future__ import annotations

from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.inspector.environment.static_audio_emitter_inspector import StaticAudioEmitterInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import SceneAudioConfig


def _build_context() -> DocumentContext:
    ctx = DocumentContext()
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="emitter_1",
                file="assets/audio/ambience/hum.wav",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=320, y=180),
                min_distance=100,
                max_distance=600,
                volume=0.8,
                loop=True,
                enable_panning=True,
                attenuation_model="smoothstep",
            ),
            AudioEmitterModel(
                id="bat_snd",
                file="assets/audio/sfx/bat.wav",
                bus=AudioBus.SFX,
                target_entity_id="bat_1",
            ),
        ]
    )
    ctx.set_selection(item_id="audio_emitter:emitter_1")
    return ctx


class TestStaticAudioEmitterInspector:
    """Verify StaticAudioEmitterInspector form controls, validation, undo/redo, and removal."""

    def test_initial_population_and_two_tier_spinner_commit(self, qapp: QApplication) -> None:
        ctx = _build_context()
        inspector = StaticAudioEmitterInspector(emitter_id="emitter_1", context=ctx)

        assert inspector._id_edit.text() == "emitter_1"
        assert inspector._pos_x_spin.value() == 320
        assert inspector._pos_y_spin.value() == 180
        assert inspector._file_edit.text() == "assets/audio/ambience/hum.wav"
        assert inspector._min_dist_spin.value() == 100
        assert inspector._max_dist_spin.value() == 600

        # Tier-1 preview mutates scene without pushing undo command
        inspector._pos_x_spin.setValue(450)
        assert ctx.undo_stack.count() == 0
        em_live = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em_live is not None
        assert em_live.position == PixelPoint(x=450, y=180)

        # Tier-2 commit pushes atomic undo command
        inspector._pos_x_spin.editingFinished.emit()
        assert ctx.undo_stack.count() == 1

        ctx.undo_stack.undo()
        em_undone = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em_undone is not None
        assert em_undone.position == PixelPoint(x=320, y=180)

    def test_id_validation_rejects_empty_and_duplicate_and_preserves_visibility_on_rename(
        self, qapp: QApplication
    ) -> None:
        ctx = _build_context()
        ctx.set_item_visibility(entity_id="audio_emitter:emitter_1", pane="guide", visible=False)
        inspector = StaticAudioEmitterInspector(emitter_id="emitter_1", context=ctx)

        # Empty ID is reverted
        inspector._id_edit.setText("   ")
        inspector._id_edit.editingFinished.emit()
        assert inspector._id_edit.text() == "emitter_1"
        assert ctx.undo_stack.count() == 0

        # Duplicate against entity-attached emitter is reverted
        inspector._id_edit.setText("bat_snd")
        inspector._id_edit.editingFinished.emit()
        assert inspector._id_edit.text() == "emitter_1"
        assert ctx.undo_stack.count() == 0

        # Valid rename updates selection and preserves GuidePane visibility
        inspector._id_edit.setText("fountain_water")
        inspector._id_edit.editingFinished.emit()
        assert ctx.undo_stack.count() == 1
        assert ctx.selected_item_id == "audio_emitter:fountain_water"
        assert ctx.get_item_visible(entity_id="audio_emitter:fountain_water", pane="guide") is False

    def test_distance_clamping_playback_controls_and_browse_clear(self, qapp: QApplication) -> None:
        ctx = _build_context()
        inspector = StaticAudioEmitterInspector(emitter_id="emitter_1", context=ctx)

        # Clamp max_distance >= max(1, min_distance)
        inspector._min_dist_spin.setValue(400)
        inspector._max_dist_spin.setValue(200)
        inspector._max_dist_spin.editingFinished.emit()
        em = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em is not None
        assert em.min_distance == 400
        assert em.max_distance == 400

        # Volume slider + spinbox sync, bus, attenuation, loop, panning
        inspector._volume_slider.setValue(50)
        inspector._volume_slider.sliderReleased.emit()
        inspector._bus_combo.setCurrentText(AudioBus.SFX.value)
        inspector._attenuation_combo.setCurrentText("linear")
        inspector._loop_check.setChecked(False)
        inspector._panning_check.setChecked(False)
        em = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em is not None
        assert em.volume == 0.5
        assert em.bus == AudioBus.SFX
        assert em.attenuation_model == "linear"
        assert em.loop is False
        assert em.enable_panning is False

        # Browse (mocked modal) & Clear
        with (
            patch.object(AudioPreviewPicker, "exec", return_value=AudioPreviewPicker.DialogCode.Accepted),
            patch.object(AudioPreviewPicker, "get_selected_asset", return_value="assets/audio/sfx/drip.wav"),
        ):
            inspector._browse_btn.click()
        em = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em is not None
        assert em.file == "assets/audio/sfx/drip.wav"

        inspector._clear_btn.click()
        em = ctx.get_static_audio_emitter(emitter_id="emitter_1")
        assert em is not None
        assert em.file == ""

    def test_remove_button_deletes_and_undo_restores(self, qapp: QApplication) -> None:
        ctx = _build_context()
        inspector = StaticAudioEmitterInspector(emitter_id="emitter_1", context=ctx)

        inspector._remove_btn.click()
        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") is None
        assert ctx.selected_item_id is None

        ctx.undo_stack.undo()
        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") is not None
