"""Pure scene cutscene and nested ActionList mutation utilities."""

import re

from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepSequential,
)
from pacframework.core.scene.models import SceneModel

StepPath = tuple[int, ...]

_VALID_CUTSCENE_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


class CutsceneMutator:
    """Stateless mutation utilities for scene cutscenes and nested step trees."""

    @staticmethod
    def validate_cutscene_id(
        *,
        scene: SceneModel,
        cutscene_id: str,
        ignore_id: str | None = None,
    ) -> str:
        """Validate that a cutscene identifier is well-formed and unique in the scene.

        Args:
            scene: Target SceneModel.
            cutscene_id: Candidate cutscene identifier.
            ignore_id: Optional existing identifier to exclude from uniqueness checks (for renames).

        Returns:
            Normalized stripped cutscene identifier.

        Raises:
            ValueError: If identifier is empty, contains invalid characters, or already exists.
        """
        normalized = cutscene_id.strip()
        if not normalized or not _VALID_CUTSCENE_ID_RE.match(normalized):
            raise ValueError(f"Invalid cutscene ID '{cutscene_id}'. Use letters, digits, '_', or '-'.")
        if normalized in scene.cutscenes and normalized != ignore_id:
            raise ValueError(f"Cutscene ID '{normalized}' already exists in scene '{scene.id}'.")
        return normalized

    @staticmethod
    def create_cutscene(
        *,
        scene: SceneModel,
        cutscene_id: str,
        steps: list[CutsceneStepModel] | None = None,
    ) -> None:
        """Create a new cutscene entry on the scene.

        Args:
            scene: Target SceneModel.
            cutscene_id: Unique cutscene identifier.
            steps: Optional initial list of cutscene steps.
        """
        valid_id = CutsceneMutator.validate_cutscene_id(scene=scene, cutscene_id=cutscene_id)
        scene.cutscenes[valid_id] = CutsceneMutator.clone_steps(steps=steps or [])

    @staticmethod
    def rename_cutscene(
        *,
        scene: SceneModel,
        old_id: str,
        new_id: str,
    ) -> dict[str, dict[str, str]]:
        """Rename a cutscene and synchronize initial_cutscene and hotspot references.

        Args:
            scene: Target SceneModel.
            old_id: Existing cutscene identifier.
            new_id: Replacement unique cutscene identifier.

        Returns:
            Mapping of modified hotspot IDs to their previous verb-to-action pairs.
        """
        if old_id not in scene.cutscenes:
            raise KeyError(f"Cutscene '{old_id}' does not exist.")
        valid_new = CutsceneMutator.validate_cutscene_id(scene=scene, cutscene_id=new_id, ignore_id=old_id)
        if valid_new == old_id:
            return {}

        rebuilt: dict[str, list[CutsceneStepModel]] = {}
        for cid, steps in scene.cutscenes.items():
            rebuilt[valid_new if cid == old_id else cid] = steps
        scene.cutscenes = rebuilt

        if scene.initial_cutscene == old_id:
            scene.initial_cutscene = valid_new

        old_trigger = f"cutscene:{old_id}"
        new_trigger = f"cutscene:{valid_new}"
        updated_hotspots: dict[str, dict[str, str]] = {}
        for hotspot in scene.hotspots:
            for verb, action_val in list(hotspot.actions.items()):
                if action_val == old_trigger:
                    updated_hotspots.setdefault(hotspot.id, {})[verb] = action_val
                    hotspot.actions[verb] = new_trigger
        return updated_hotspots

    @staticmethod
    def duplicate_cutscene(*, scene: SceneModel, source_id: str, new_id: str) -> None:
        """Duplicate an existing cutscene under a new unique identifier.

        Args:
            scene: Target SceneModel.
            source_id: Existing cutscene identifier to copy.
            new_id: Unique identifier for the duplicated cutscene.
        """
        if source_id not in scene.cutscenes:
            raise KeyError(f"Cutscene '{source_id}' does not exist.")
        valid_new = CutsceneMutator.validate_cutscene_id(scene=scene, cutscene_id=new_id)
        scene.cutscenes[valid_new] = CutsceneMutator.clone_steps(steps=scene.cutscenes[source_id])

    @staticmethod
    def delete_cutscene(*, scene: SceneModel, cutscene_id: str) -> list[CutsceneStepModel]:
        """Delete a cutscene and clear initial_cutscene if it referenced the deleted ID.

        Args:
            scene: Target SceneModel.
            cutscene_id: Cutscene identifier to remove.

        Returns:
            Deep copy of the removed step list.
        """
        if cutscene_id not in scene.cutscenes:
            raise KeyError(f"Cutscene '{cutscene_id}' does not exist.")
        removed = CutsceneMutator.clone_steps(steps=scene.cutscenes.pop(cutscene_id))
        if scene.initial_cutscene == cutscene_id:
            scene.initial_cutscene = None
        return removed

    @staticmethod
    def clone_steps(*, steps: list[CutsceneStepModel]) -> list[CutsceneStepModel]:
        """Deep-clone a list of cutscene step models.

        Args:
            steps: Step list to clone.

        Returns:
            Independent deep-copied list of step models.
        """
        return [step.model_copy(deep=True) for step in steps]

    @staticmethod
    def _resolve_container(*, steps: list[CutsceneStepModel], parent_path: StepPath) -> list[CutsceneStepModel]:
        """Resolve the mutable step list at parent_path inside a cloned tree."""
        current: list[CutsceneStepModel] = steps
        for idx in parent_path:
            node = current[idx]
            if not isinstance(node, (CutsceneStepParallel, CutsceneStepSequential)):
                raise ValueError(f"Step at index {idx} in path {parent_path} is not a composite block.")
            current = node.steps
        return current

    @staticmethod
    def get_step(*, steps: list[CutsceneStepModel], path: StepPath) -> CutsceneStepModel:
        """Retrieve a step model at an arbitrary nested StepPath.

        Args:
            steps: Root list of cutscene steps.
            path: Non-empty tuple of integer indices addressing the target step.

        Returns:
            Target CutsceneStepModel.
        """
        if not path:
            raise ValueError("Step path must not be empty.")
        container = CutsceneMutator._resolve_container(steps=steps, parent_path=path[:-1])
        return container[path[-1]]

    @staticmethod
    def insert_step(
        *,
        steps: list[CutsceneStepModel],
        parent_path: StepPath,
        index: int,
        step: CutsceneStepModel,
    ) -> list[CutsceneStepModel]:
        """Return a new step tree with step inserted at parent_path[index].

        Args:
            steps: Root list of cutscene steps.
            parent_path: Tuple path to the parent container (empty tuple for root).
            index: Insertion index within the parent container.
            step: Step model to insert.

        Returns:
            Cloned root list containing the inserted step.
        """
        cloned = CutsceneMutator.clone_steps(steps=steps)
        container = CutsceneMutator._resolve_container(steps=cloned, parent_path=parent_path)
        clamped = max(0, min(index, len(container)))
        container.insert(clamped, step.model_copy(deep=True))
        return cloned

    @staticmethod
    def remove_step(*, steps: list[CutsceneStepModel], path: StepPath) -> list[CutsceneStepModel]:
        """Return a new step tree with the step at path removed.

        Args:
            steps: Root list of cutscene steps.
            path: Non-empty path to the step to remove.

        Returns:
            Cloned root list without the target step.
        """
        if not path:
            raise ValueError("Step path must not be empty.")
        cloned = CutsceneMutator.clone_steps(steps=steps)
        container = CutsceneMutator._resolve_container(steps=cloned, parent_path=path[:-1])
        container.pop(path[-1])
        return cloned

    @staticmethod
    def update_step(
        *,
        steps: list[CutsceneStepModel],
        path: StepPath,
        new_step: CutsceneStepModel,
    ) -> list[CutsceneStepModel]:
        """Return a new step tree with the step at path replaced by new_step.

        Args:
            steps: Root list of cutscene steps.
            path: Non-empty path to the step to replace.
            new_step: Replacement CutsceneStepModel.

        Returns:
            Cloned root list with updated step.
        """
        if not path:
            raise ValueError("Step path must not be empty.")
        cloned = CutsceneMutator.clone_steps(steps=steps)
        container = CutsceneMutator._resolve_container(steps=cloned, parent_path=path[:-1])
        container[path[-1]] = new_step.model_copy(deep=True)
        return cloned

    @staticmethod
    def duplicate_step(*, steps: list[CutsceneStepModel], path: StepPath) -> list[CutsceneStepModel]:
        """Return a new step tree with the step at path duplicated immediately after it.

        Args:
            steps: Root list of cutscene steps.
            path: Non-empty path to the step to duplicate.

        Returns:
            Cloned root list containing the duplicated step.
        """
        if not path:
            raise ValueError("Step path must not be empty.")
        cloned = CutsceneMutator.clone_steps(steps=steps)
        container = CutsceneMutator._resolve_container(steps=cloned, parent_path=path[:-1])
        duplicate = container[path[-1]].model_copy(deep=True)
        container.insert(path[-1] + 1, duplicate)
        return cloned

    @staticmethod
    def move_step(
        *,
        steps: list[CutsceneStepModel],
        source_path: StepPath,
        target_parent_path: StepPath,
        target_index: int,
    ) -> list[CutsceneStepModel]:
        """Move a step from source_path to target_parent_path[target_index].

        Args:
            steps: Root list of cutscene steps.
            source_path: Non-empty path of the step to relocate.
            target_parent_path: Destination composite container path (empty tuple for root).
            target_index: Destination index within target_parent_path.

        Returns:
            Cloned root list with the step relocated.
        """
        if not source_path:
            raise ValueError("Source step path must not be empty.")
        if target_parent_path[: len(source_path)] == source_path:
            raise ValueError("Cannot move a composite step inside itself.")

        cloned = CutsceneMutator.clone_steps(steps=steps)
        src_container = CutsceneMutator._resolve_container(steps=cloned, parent_path=source_path[:-1])
        step_obj = src_container.pop(source_path[-1])

        adjusted_parent = list(target_parent_path)
        adjusted_index = target_index
        src_parent = source_path[:-1]
        src_idx = source_path[-1]

        if len(adjusted_parent) > len(src_parent) and tuple(adjusted_parent[: len(src_parent)]) == src_parent:
            if adjusted_parent[len(src_parent)] > src_idx:
                adjusted_parent[len(src_parent)] -= 1
        elif tuple(adjusted_parent) == src_parent and adjusted_index > src_idx:
            adjusted_index -= 1

        dst_container = CutsceneMutator._resolve_container(steps=cloned, parent_path=tuple(adjusted_parent))
        clamped = max(0, min(adjusted_index, len(dst_container)))
        dst_container.insert(clamped, step_obj)
        return cloned
