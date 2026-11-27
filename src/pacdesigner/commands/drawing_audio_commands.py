"""Reversible commands for updating a drawing's positional audio emitter."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.audio.models import AudioEmitterModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateDrawingAudioCommand(BaseCommand):
    """Reversible command updating an AudioEmitterModel bound to a drawing."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        drawing_id: str,
        old_emitter: AudioEmitterModel,
        new_emitter: AudioEmitterModel,
        text: str = "Update Drawing Audio Emitter",
    ) -> None:
        """Initialize UpdateDrawingAudioCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Target drawing identifier.
            old_emitter: Snapshot of AudioEmitterModel prior to edit.
            new_emitter: Snapshot of AudioEmitterModel after edit.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._old_emitter: AudioEmitterModel = old_emitter.model_copy(deep=True)
        self._new_emitter: AudioEmitterModel = new_emitter.model_copy(deep=True)

    def _apply(self, *, emitter: AudioEmitterModel) -> None:
        """Replace the drawing's bound audio emitter in scene.audio.emitters."""
        audio = self._context.scene.audio
        if audio is None:
            return
        for idx, existing in enumerate(audio.emitters):
            if existing.target_entity_id == self._drawing_id:
                audio.emitters[idx] = emitter.model_copy(deep=True)
                self._context._set_dirty(is_dirty=True)
                self._context.drawing_changed.emit(self._drawing_id)
                self._context.environment_changed.emit()
                return

    @override
    def redo(self) -> None:
        """Apply the updated AudioEmitterModel snapshot to the target drawing."""
        self._apply(emitter=self._new_emitter)

    @override
    def undo(self) -> None:
        """Restore the previous AudioEmitterModel snapshot on the target drawing."""
        self._apply(emitter=self._old_emitter)
