"""Reversible QUndoCommands for scene cutscene authoring and reference synchronization."""

from typing import override

from pacdesigner.commands.base_command import BaseCommand
from pacdesigner.state.cutscene_mutator import CutsceneMutator
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.narrative.cutscenes.models import CutsceneStepModel


class CreateCutsceneCommand(BaseCommand):
    """Command to create a new cutscene on the active scene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        cutscene_id: str,
        steps: list[CutsceneStepModel] | None = None,
    ) -> None:
        """Initialize CreateCutsceneCommand.

        Args:
            context: Active DocumentContext.
            cutscene_id: Unique cutscene identifier to create.
            steps: Optional initial steps list.
        """
        super().__init__(context=context, text=f"Create Cutscene '{cutscene_id}'")
        self._cutscene_id: str = cutscene_id
        self._steps: list[CutsceneStepModel] = CutsceneMutator.clone_steps(steps=steps or [])

    @override
    def redo(self) -> None:
        """Insert the new cutscene into the scene."""
        CutsceneMutator.create_cutscene(
            scene=self.context.scene,
            cutscene_id=self._cutscene_id,
            steps=self._steps,
        )
        self.context.scene_structure_changed.emit()
        self.context.cutscene_changed.emit(self._cutscene_id)

    @override
    def undo(self) -> None:
        """Remove the created cutscene from the scene."""
        if self._cutscene_id in self.context.scene.cutscenes:
            CutsceneMutator.delete_cutscene(scene=self.context.scene, cutscene_id=self._cutscene_id)
        self.context.scene_structure_changed.emit()
        self.context.cutscene_changed.emit(self._cutscene_id)


class RenameCutsceneCommand(BaseCommand):
    """Command to rename a cutscene and atomically update initial_cutscene and hotspot triggers."""

    def __init__(self, *, context: DocumentContext, old_id: str, new_id: str) -> None:
        """Initialize RenameCutsceneCommand.

        Args:
            context: Active DocumentContext.
            old_id: Current cutscene identifier.
            new_id: Target unique cutscene identifier.
        """
        super().__init__(context=context, text=f"Rename Cutscene '{old_id}' -> '{new_id}'")
        self._old_id: str = old_id
        self._new_id: str = new_id
        self._updated_hotspot_ids: list[str] = []

    @override
    def redo(self) -> None:
        """Rename the cutscene and synchronize references."""
        updated = CutsceneMutator.rename_cutscene(
            scene=self.context.scene,
            old_id=self._old_id,
            new_id=self._new_id,
        )
        self._updated_hotspot_ids = list(updated.keys())
        self.context.scene_structure_changed.emit()
        self.context.player_changed.emit()
        for hid in self._updated_hotspot_ids:
            self.context.hotspot_changed.emit(hid)
        self.context.cutscene_changed.emit(self._new_id)

    @override
    def undo(self) -> None:
        """Revert cutscene rename and restore all synchronized references."""
        CutsceneMutator.rename_cutscene(
            scene=self.context.scene,
            old_id=self._new_id,
            new_id=self._old_id,
        )
        self.context.scene_structure_changed.emit()
        self.context.player_changed.emit()
        for hid in self._updated_hotspot_ids:
            self.context.hotspot_changed.emit(hid)
        self.context.cutscene_changed.emit(self._old_id)


class DuplicateCutsceneCommand(BaseCommand):
    """Command to duplicate an existing cutscene under a new identifier."""

    def __init__(self, *, context: DocumentContext, source_id: str, new_id: str) -> None:
        """Initialize DuplicateCutsceneCommand.

        Args:
            context: Active DocumentContext.
            source_id: Existing cutscene identifier to copy.
            new_id: Unique identifier for the duplicated cutscene.
        """
        super().__init__(context=context, text=f"Duplicate Cutscene '{source_id}' as '{new_id}'")
        self._source_id: str = source_id
        self._new_id: str = new_id

    @override
    def redo(self) -> None:
        """Create the duplicated cutscene entry and emit structure signals."""
        CutsceneMutator.duplicate_cutscene(
            scene=self.context.scene,
            source_id=self._source_id,
            new_id=self._new_id,
        )
        self.context.scene_structure_changed.emit()
        self.context.cutscene_changed.emit(self._new_id)

    @override
    def undo(self) -> None:
        """Remove the duplicated cutscene entry and emit structure signals."""
        if self._new_id in self.context.scene.cutscenes:
            CutsceneMutator.delete_cutscene(scene=self.context.scene, cutscene_id=self._new_id)
        self.context.scene_structure_changed.emit()
        self.context.cutscene_changed.emit(self._new_id)


class DeleteCutsceneCommand(BaseCommand):
    """Command to delete a cutscene from the scene with full undo restoration."""

    def __init__(self, *, context: DocumentContext, cutscene_id: str) -> None:
        """Initialize DeleteCutsceneCommand.

        Args:
            context: Active DocumentContext.
            cutscene_id: Cutscene identifier to remove.
        """
        super().__init__(context=context, text=f"Delete Cutscene '{cutscene_id}'")
        self._cutscene_id: str = cutscene_id
        self._saved_steps: list[CutsceneStepModel] = CutsceneMutator.clone_steps(
            steps=context.scene.cutscenes.get(cutscene_id, [])
        )
        self._was_initial: bool = context.scene.initial_cutscene == cutscene_id

    @override
    def redo(self) -> None:
        """Delete the cutscene and clear initial_cutscene if needed."""
        if self._cutscene_id in self.context.scene.cutscenes:
            CutsceneMutator.delete_cutscene(scene=self.context.scene, cutscene_id=self._cutscene_id)
        self.context.scene_structure_changed.emit()
        if self._was_initial:
            self.context.player_changed.emit()
        self.context.cutscene_changed.emit(self._cutscene_id)

    @override
    def undo(self) -> None:
        """Restore deleted cutscene and previous initial_cutscene setting."""
        CutsceneMutator.create_cutscene(
            scene=self.context.scene,
            cutscene_id=self._cutscene_id,
            steps=self._saved_steps,
        )
        if self._was_initial:
            self.context.scene.initial_cutscene = self._cutscene_id
            self.context.player_changed.emit()
        self.context.scene_structure_changed.emit()
        self.context.cutscene_changed.emit(self._cutscene_id)


class UpdateCutsceneStepsCommand(BaseCommand):
    """Atomic command replacing the step list of a cutscene."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        cutscene_id: str,
        new_steps: list[CutsceneStepModel],
        text: str = "Update Cutscene Steps",
    ) -> None:
        """Initialize UpdateCutsceneStepsCommand.

        Args:
            context: Active DocumentContext.
            cutscene_id: Target cutscene identifier.
            new_steps: Replacement step list.
            text: Human-readable undo description.
        """
        super().__init__(context=context, text=text)
        self._cutscene_id: str = cutscene_id
        self._old_steps: list[CutsceneStepModel] = CutsceneMutator.clone_steps(
            steps=context.scene.cutscenes.get(cutscene_id, [])
        )
        self._new_steps: list[CutsceneStepModel] = CutsceneMutator.clone_steps(steps=new_steps)

    @override
    def redo(self) -> None:
        """Apply new step list to cutscene."""
        self.context.scene.cutscenes[self._cutscene_id] = CutsceneMutator.clone_steps(steps=self._new_steps)
        self.context.cutscene_changed.emit(self._cutscene_id)

    @override
    def undo(self) -> None:
        """Restore previous step list on cutscene."""
        self.context.scene.cutscenes[self._cutscene_id] = CutsceneMutator.clone_steps(steps=self._old_steps)
        self.context.cutscene_changed.emit(self._cutscene_id)


class UpdateInitialCutsceneCommand(BaseCommand):
    """Command to update SceneModel.initial_cutscene."""

    def __init__(self, *, context: DocumentContext, cutscene_id: str | None) -> None:
        """Initialize UpdateInitialCutsceneCommand.

        Args:
            context: Active DocumentContext.
            cutscene_id: Target cutscene ID or None to clear.
        """
        super().__init__(context=context, text="Update Initial Cutscene")
        self._old_id: str | None = context.scene.initial_cutscene
        self._new_id: str | None = cutscene_id

    @override
    def redo(self) -> None:
        """Apply the new initial_cutscene identifier on the active scene."""
        self.context.scene.initial_cutscene = self._new_id
        self.context.player_changed.emit()
        self.context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore the previous initial_cutscene identifier on the active scene."""
        self.context.scene.initial_cutscene = self._old_id
        self.context.player_changed.emit()
        self.context.scene_structure_changed.emit()


class UpdateHotspotActionCommand(BaseCommand):
    """Command to update a verb action string on a hotspot."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        hotspot_id: str,
        verb: str,
        action_value: str,
    ) -> None:
        """Initialize UpdateHotspotActionCommand.

        Args:
            context: Active DocumentContext.
            hotspot_id: Target hotspot identifier.
            verb: Verb key in HotspotModel.actions.
            action_value: New action payload string.
        """
        super().__init__(context=context, text=f"Update Hotspot '{hotspot_id}' Action '{verb}'")
        self._hotspot_id: str = hotspot_id
        self._verb: str = verb
        self._new_value: str = action_value
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=context.scene, hotspot_id=hotspot_id)
        hs = found[0] if found is not None else None
        self._had_key: bool = bool(hs is not None and verb in hs.actions)
        self._old_value: str = hs.actions.get(verb, "") if hs is not None else ""

    @override
    def redo(self) -> None:
        """Set the hotspot verb action string."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self.context.scene, hotspot_id=self._hotspot_id)
        if found is None:
            return
        hs, drawing = found
        hs.actions[self._verb] = self._new_value
        self.context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self.context.drawing_changed.emit(drawing.id)

    @override
    def undo(self) -> None:
        """Restore the previous hotspot verb action string."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self.context.scene, hotspot_id=self._hotspot_id)
        if found is None:
            return
        hs, drawing = found
        if self._had_key:
            hs.actions[self._verb] = self._old_value
        else:
            hs.actions.pop(self._verb, None)
        self.context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self.context.drawing_changed.emit(drawing.id)
