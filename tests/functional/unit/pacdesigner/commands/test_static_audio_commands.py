"""Unit tests for reversible static positional audio emitter QUndoCommands."""

from __future__ import annotations

from pacdesigner.commands.static_audio_commands import (
    AddStaticAudioEmitterCommand,
    DeleteStaticAudioEmitterCommand,
    UpdateStaticAudioEmitterCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


def _emitter(*, emitter_id: str = "emitter_1", x: int = 320, y: int = 180) -> AudioEmitterModel:
    return AudioEmitterModel(
        id=emitter_id,
        file="",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=x, y=y),
        min_distance=100,
        max_distance=600,
    )


class TestStaticAudioCommands:
    """Verify Add, Update, and Delete static audio emitter commands and undo/redo."""

    def test_add_command_redo_and_undo(self) -> None:
        ctx = DocumentContext()
        em = _emitter(emitter_id="emitter_1")
        ctx.push_command(command=AddStaticAudioEmitterCommand(context=ctx, emitter=em))

        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") == em
        assert ctx.selected_item_id == "audio_emitter:emitter_1"

        ctx.undo_stack.undo()
        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") is None
        assert ctx.selected_item_id is None

        ctx.undo_stack.redo()
        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") == em
        assert ctx.selected_item_id == "audio_emitter:emitter_1"

    def test_update_command_supports_rename_and_visibility_migration(self) -> None:
        ctx = DocumentContext()
        old = _emitter(emitter_id="emitter_1", x=100, y=120)
        ctx.add_static_audio_emitter(emitter=old)
        ctx.set_selection(item_id="audio_emitter:emitter_1")
        ctx.set_item_visibility(entity_id="audio_emitter:emitter_1", pane="guide", visible=False)

        new = old.model_copy(update={"id": "fountain_loop", "position": PixelPoint(x=220, y=150)})
        ctx.push_command(command=UpdateStaticAudioEmitterCommand(context=ctx, old_emitter=old, new_emitter=new))

        assert ctx.get_static_audio_emitter(emitter_id="fountain_loop") == new
        assert ctx.selected_item_id == "audio_emitter:fountain_loop"
        assert ctx.get_item_visible(entity_id="audio_emitter:fountain_loop", pane="guide") is False

        ctx.undo_stack.undo()
        assert ctx.get_static_audio_emitter(emitter_id="emitter_1") == old
        assert ctx.selected_item_id == "audio_emitter:emitter_1"
        assert ctx.get_item_visible(entity_id="audio_emitter:emitter_1", pane="guide") is False

    def test_delete_command_clears_selection_and_restores_index_on_undo(self) -> None:
        ctx = DocumentContext()
        e1 = _emitter(emitter_id="emitter_1")
        e2 = _emitter(emitter_id="emitter_2")
        ctx.add_static_audio_emitter(emitter=e1)
        ctx.add_static_audio_emitter(emitter=e2)
        ctx.set_selection(item_id="audio_emitter:emitter_1")

        ctx.push_command(command=DeleteStaticAudioEmitterCommand(context=ctx, emitter_id="emitter_1"))
        assert [e.id for e in ctx.list_static_audio_emitters()] == ["emitter_2"]
        assert ctx.selected_item_id is None

        ctx.undo_stack.undo()
        assert [e.id for e in ctx.list_static_audio_emitters()] == ["emitter_1", "emitter_2"]

        ctx.undo_stack.redo()
        assert [e.id for e in ctx.list_static_audio_emitters()] == ["emitter_2"]
