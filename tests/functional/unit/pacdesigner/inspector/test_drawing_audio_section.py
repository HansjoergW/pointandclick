"""Unit tests for DrawingAudioSection inspector card."""

from __future__ import annotations

import pytest

from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.inspector.drawing_audio_section import DrawingAudioSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.scene.models import SceneAudioConfig
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.feature("F-DSN-INSPECTOR-013", hash="8dd01")
@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-002", hash="2467e")
def test_drawing_audio_section_refresh_preview_commit_and_undo(qapp: object) -> None:
    """Verify DrawingAudioSection populates fields, previews live, commits atomic undo, and clamps distances."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [StaticImageDrawingModel(id="fountain", image="fountain.png")]
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_audio",
                file="assets/audio/ambience/water.wav",
                bus=AudioBus.AMBIENCE,
                target_entity_id="fountain",
                min_distance=100,
                max_distance=500,
                volume=0.75,
                loop=True,
                enable_panning=True,
                attenuation_model="smoothstep",
            )
        ]
    )

    section = DrawingAudioSection(drawing_id="fountain", context=ctx)
    section.refresh()

    assert section._id_edit.text() == "fountain_audio"
    assert section._file_edit.text() == "assets/audio/ambience/water.wav"
    assert section._bus_combo.currentText() == "ambience"
    assert section._volume_spin.value() == pytest.approx(0.75)
    assert section._volume_slider.value() == 75
    assert section._min_distance_spin.value() == 100
    assert section._max_distance_spin.value() == 500
    assert section._attenuation_combo.currentText() == "smoothstep"
    assert section._loop_check.isChecked() is True
    assert section._panning_check.isChecked() is True

    # Tier-1 preview via spinner valueChanged does NOT push undo command
    section._min_distance_spin.setValue(600)
    assert ctx.undo_stack.count() == 0
    live = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert live is not None
    assert live.min_distance == 600
    assert live.max_distance == 600  # clamped >= min_distance

    # Tier-2 commit pushes single atomic UpdateDrawingAudioCommand
    section._min_distance_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1

    # Undo restores original emitter snapshot
    ctx.undo_stack.undo()
    reverted = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert reverted is not None
    assert reverted.min_distance == 100
    assert reverted.max_distance == 500

    # Redo reapplies
    ctx.undo_stack.redo()
    redone = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert redone is not None
    assert redone.min_distance == 600
    assert redone.max_distance == 600


@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-002", hash="2467e")
def test_drawing_audio_section_picker_clear_toggles_and_remove(
    qapp: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify AudioPreviewPicker integration, Clear button, checkboxes/combos, and Remove callback."""
    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [StaticImageDrawingModel(id="lantern", image="lantern.png")]
    ctx.scene.audio = SceneAudioConfig(
        emitters=[AudioEmitterModel(id="lantern_audio", file="", bus=AudioBus.SFX, target_entity_id="lantern")]
    )

    removed_calls: list[bool] = []
    section = DrawingAudioSection(
        drawing_id="lantern",
        context=ctx,
        on_remove=lambda: removed_calls.append(True),
    )
    section.refresh()
    assert section._file_edit.text() == "(None)"

    # Mock AudioPreviewPicker per LL-IMP-003
    monkeypatch.setattr(AudioPreviewPicker, "exec", lambda self: AudioPreviewPicker.DialogCode.Accepted)
    monkeypatch.setattr(AudioPreviewPicker, "get_selected_asset", lambda self: "assets/audio/sfx/hum.wav")
    section._on_browse_audio()

    emitter = ctx.get_drawing_audio_emitter(drawing_id="lantern")
    assert emitter is not None
    assert emitter.file == "assets/audio/sfx/hum.wav"

    # Clear button resets file to ""
    section._on_clear_audio()
    emitter = ctx.get_drawing_audio_emitter(drawing_id="lantern")
    assert emitter is not None
    assert emitter.file == ""
    assert section._file_edit.text() == "(None)"

    # Combo & checkbox edits commit atomically
    section._bus_combo.setCurrentText("music")
    section._attenuation_combo.setCurrentText("exponential")
    section._loop_check.setChecked(False)
    section._panning_check.setChecked(False)

    emitter = ctx.get_drawing_audio_emitter(drawing_id="lantern")
    assert emitter is not None
    assert emitter.bus == AudioBus.MUSIC
    assert emitter.attenuation_model == "exponential"
    assert emitter.loop is False
    assert emitter.enable_panning is False

    # Remove callback
    section._remove_btn.click()
    assert removed_calls == [True]


@pytest.mark.constraint("F-DSN-INSPECTOR-013-C-002", hash="2467e")
def test_drawing_audio_section_hosted_in_inspector_panel_tier2_undo_and_id_volume(qapp: object) -> None:
    """Verify Tier-1 preview + Tier-2 commit works when hosted in InspectorPanel (drawing_changed connected)."""
    from pacdesigner.inspector.drawing_inspector import DrawingInspector
    from pacdesigner.inspector.inspector_panel import InspectorPanel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings = [StaticImageDrawingModel(id="fountain", image="fountain.png")]
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_audio",
                file="assets/audio/ambience/water.wav",
                bus=AudioBus.AMBIENCE,
                target_entity_id="fountain",
                min_distance=100,
                max_distance=400,
                volume=0.8,
            )
        ]
    )

    panel = InspectorPanel(context=ctx)
    ctx.set_selection(item_id="fountain")
    assert isinstance(panel._current_widget, DrawingInspector)
    section = panel._current_widget._audio_section

    # Tier-1 preview emits drawing_changed -> InspectorPanel refreshes -> snapshot MUST be preserved
    section._max_distance_spin.setValue(700)
    assert ctx.undo_stack.count() == 0
    section._max_distance_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    reverted = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert reverted is not None
    assert reverted.max_distance == 400

    # Volume slider preview + sliderReleased commit (after undo, index is 0 -> pushing moves index to 1)
    assert ctx.undo_stack.index() == 0
    section._volume_slider.setValue(40)
    assert ctx.undo_stack.index() == 0
    assert section._volume_spin.value() == pytest.approx(0.4)
    section._volume_slider.sliderReleased.emit()
    assert ctx.undo_stack.index() == 1
    updated = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert updated is not None
    assert updated.volume == pytest.approx(0.4)

    # Emitter ID edit + empty fallback preserves existing ID
    section._id_edit.setText("fountain_sfx")
    section._id_edit.editingFinished.emit()
    renamed = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert renamed is not None
    assert renamed.id == "fountain_sfx"

    section._id_edit.setText("   ")
    section._id_edit.editingFinished.emit()
    kept = ctx.get_drawing_audio_emitter(drawing_id="fountain")
    assert kept is not None
    assert kept.id == "fountain_sfx"
