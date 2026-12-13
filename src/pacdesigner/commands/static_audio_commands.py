"""Reversible QUndoCommands for creating, updating, and deleting static audio emitters."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.audio.models import AudioEmitterModel

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class AddStaticAudioEmitterCommand(BaseCommand):
    """Reversible command creating a static positional AudioEmitterModel in the active scene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        emitter: AudioEmitterModel,
        text: str = "Add Audio Emitter",
    ) -> None:
        """Initialize AddStaticAudioEmitterCommand.

        Args:
            context: Active DocumentContext.
            emitter: Static AudioEmitterModel to add.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._emitter: AudioEmitterModel = emitter.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Add the static audio emitter and select it in DocumentContext."""
        self._context.add_static_audio_emitter(emitter=self._emitter)
        self._context.set_selection(item_id=f"audio_emitter:{self._emitter.id}")

    @override
    def undo(self) -> None:
        """Remove the previously added static audio emitter."""
        self._context.remove_static_audio_emitter(emitter_id=self._emitter.id)


class UpdateStaticAudioEmitterCommand(BaseCommand):
    """Reversible command updating properties or ID of an existing static audio emitter."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        old_emitter: AudioEmitterModel,
        new_emitter: AudioEmitterModel,
        text: str = "Update Audio Emitter",
    ) -> None:
        """Initialize UpdateStaticAudioEmitterCommand.

        Args:
            context: Active DocumentContext.
            old_emitter: Snapshot prior to mutation.
            new_emitter: Snapshot after mutation.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._old_emitter: AudioEmitterModel = old_emitter.model_copy(deep=True)
        self._new_emitter: AudioEmitterModel = new_emitter.model_copy(deep=True)

    @override
    def redo(self) -> None:
        """Apply the updated static audio emitter snapshot."""
        self._context.update_static_audio_emitter(
            emitter_id=self._old_emitter.id,
            updated=self._new_emitter,
        )

    @override
    def undo(self) -> None:
        """Restore the previous static audio emitter snapshot."""
        self._context.update_static_audio_emitter(
            emitter_id=self._new_emitter.id,
            updated=self._old_emitter,
        )


class DeleteStaticAudioEmitterCommand(BaseCommand):
    """Reversible command deleting a static positional audio emitter from the active scene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        emitter_id: str,
        text: str = "Delete Audio Emitter",
    ) -> None:
        """Initialize DeleteStaticAudioEmitterCommand.

        Args:
            context: Active DocumentContext.
            emitter_id: Identifier of the static audio emitter to delete.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._emitter_id: str = emitter_id
        self._removed_index: int | None = None
        self._removed_emitter: AudioEmitterModel | None = None

    @override
    def redo(self) -> None:
        """Remove the static audio emitter and capture its index for undo restoration."""
        removed = self._context.remove_static_audio_emitter(emitter_id=self._emitter_id)
        if removed is not None:
            self._removed_index, self._removed_emitter = removed

    @override
    def undo(self) -> None:
        """Restore the deleted static audio emitter at its original list index."""
        if self._removed_emitter is not None:
            self._context.add_static_audio_emitter(
                emitter=self._removed_emitter,
                index=self._removed_index,
            )
