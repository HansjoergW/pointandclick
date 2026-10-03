"""EditorContext managing active scene state, selection, dirty flags, and undo history."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import SceneModel
from pacframework.editor.state.commands import (
    CommandHistory,
    InsertWalkboxVertexCommand,
    MoveHotspotVertexCommand,
    MoveWalkboxVertexCommand,
    RemoveWalkboxVertexCommand,
)
from pacframework.editor.state.project_context import ProjectRootContext
from pacframework.editor.state.yaml_serializer import YAMLSerializer


class ElementType(StrEnum):
    """Categorization of selectable elements within the scene editor."""

    NONE = "none"
    WALKBOX_VERTEX = "walkbox_vertex"
    HOTSPOT = "hotspot"
    HOTSPOT_VERTEX = "hotspot_vertex"
    ENTRANCE = "entrance"
    DRAWING = "drawing"


@dataclass(slots=True, kw_only=True)
class SelectionTarget:
    """Represents the currently selected element or sub-element in the editor."""

    element_type: ElementType = ElementType.NONE
    element_id: str | None = None
    sub_index: int | None = None


class EditorContext:
    """Encapsulates mutable scene authoring state and high-level manipulation actions."""

    def __init__(
        self,
        *,
        scene: SceneModel,
        file_path: Path | None = None,
        project_context: ProjectRootContext | None = None,
    ) -> None:
        """Initialize editor context with active SceneModel.

        Args:
            scene: The loaded or newly instantiated SceneModel.
            file_path: Optional path to backing file on disk.
            project_context: Optional ProjectRootContext for game config and asset resolution.
        """
        self._scene = scene
        self._file_path = file_path
        self._project_context = project_context or ProjectRootContext.from_path(path=file_path)
        self._dirty = False
        self._selection = SelectionTarget()
        self._command_history = CommandHistory()

    @classmethod
    def from_file(cls, *, path: Path | str, project_context: ProjectRootContext | None = None) -> "EditorContext":
        """Load EditorContext directly from a scene YAML or JSON file path.

        Args:
            path: Path to the scene file to load.
            project_context: Optional ProjectRootContext for game config.

        Returns:
            An initialized EditorContext holding the loaded scene.
        """
        p = Path(path).resolve()
        scene = YAMLSerializer.load_scene(path=p)
        return cls(scene=scene, file_path=p, project_context=project_context)

    @classmethod
    def create_new(
        cls,
        *,
        scene_id: str,
        file_path: Path | str | None = None,
        project_context: ProjectRootContext | None = None,
    ) -> "EditorContext":
        """Create a new EditorContext with default baseline scene structure.

        Args:
            scene_id: Unique string identifier for the scene.
            file_path: Optional file path for subsequent saves.
            project_context: Optional ProjectRootContext for game config.

        Returns:
            A new EditorContext marked as dirty.
        """
        scene = YAMLSerializer.create_empty_scene(scene_id=scene_id)
        p = Path(file_path).resolve() if file_path is not None else None
        context = cls(scene=scene, file_path=p, project_context=project_context)
        context._dirty = True
        return context

    @property
    def project_context(self) -> ProjectRootContext:
        """Get the active ProjectRootContext."""
        return self._project_context

    def load_new_scene(self, *, scene: SceneModel, file_path: Path | None) -> None:
        """Replace the active scene and reset selection, history, and dirty status.

        Args:
            scene: Newly loaded SceneModel.
            file_path: Path to the scene file.
        """
        self._scene = scene
        self._file_path = file_path
        self._dirty = False
        self._selection = SelectionTarget()
        self._command_history.clear()

    @property
    def scene(self) -> SceneModel:
        """Get the current SceneModel."""
        return self._scene

    @property
    def file_path(self) -> Path | None:
        """Get the bound file path if any."""
        return self._file_path

    @property
    def is_dirty(self) -> bool:
        """Return True if modifications have not been saved."""
        return self._dirty

    @property
    def selection(self) -> SelectionTarget:
        """Get the currently selected element target."""
        return self._selection

    def set_file_path(self, *, path: Path | str) -> None:
        """Update the file destination for this context.

        Args:
            path: New destination file path.
        """
        self._file_path = Path(path).resolve()

    def mark_dirty(self) -> None:
        """Flag scene as having unsaved modifications."""
        self._dirty = True

    def clear_dirty(self) -> None:
        """Clear the unsaved modification flag."""
        self._dirty = False

    def select(
        self,
        *,
        element_type: ElementType,
        element_id: str | None = None,
        sub_index: int | None = None,
    ) -> None:
        """Select a scene element or sub-component (e.g. vertex).

        Args:
            element_type: Type of element being selected.
            element_id: Optional ID of the element.
            sub_index: Optional vertex or child index within the element.
        """
        self._selection = SelectionTarget(
            element_type=element_type,
            element_id=element_id,
            sub_index=sub_index,
        )

    def clear_selection(self) -> None:
        """Clear current selection."""
        self._selection = SelectionTarget()

    def save(self, *, target_path: Path | str | None = None) -> None:
        """Save the scene to disk and reset dirty state.

        Args:
            target_path: Optional explicit destination path. Uses bound file_path if None.

        Raises:
            ValueError: If no file path is specified or bound.
        """
        dest = Path(target_path).resolve() if target_path is not None else self._file_path
        if dest is None:
            msg = "Cannot save scene without an assigned file path."
            raise ValueError(msg)

        YAMLSerializer.save_scene(scene=self._scene, target_path=dest)
        self._file_path = dest
        self.clear_dirty()

    @property
    def command_history(self) -> CommandHistory:
        """Get the CommandHistory instance."""
        return self._command_history

    def undo(self) -> bool:
        """Undo the most recent action.

        Returns:
            True if an action was undone, False otherwise.
        """
        return self._command_history.undo()

    def redo(self) -> bool:
        """Redo the most recently reverted action.

        Returns:
            True if an action was redone, False otherwise.
        """
        return self._command_history.redo()

    # --- Walkbox Manipulation ---

    def move_walkbox_vertex(self, *, index: int, new_point: Point, record_undo: bool = True) -> None:
        """Move a walkbox vertex to new scene coordinates.

        Args:
            index: Index of the vertex to move.
            new_point: Point containing new coordinates.
            record_undo: Whether to record this action in the undo history.
        """
        vertices = list(self._scene.player.walkbox.vertices)
        if 0 <= index < len(vertices):
            old_point = vertices[index]
            vertices[index] = new_point
            self._scene.player.walkbox = Polygon(vertices=vertices)
            self.mark_dirty()
            if record_undo and old_point != new_point:
                self._command_history.push(
                    command=MoveWalkboxVertexCommand(
                        context=self,
                        vertex_index=index,
                        old_point=old_point,
                        new_point=new_point,
                    )
                )

    def insert_walkbox_vertex(self, *, after_index: int, point: Point, record_undo: bool = True) -> None:
        """Insert a new vertex into the walkbox after the given vertex index.

        Args:
            after_index: Vertex index after which the new vertex is inserted.
            point: Point of the new vertex.
            record_undo: Whether to record this action in the undo history.
        """
        vertices = list(self._scene.player.walkbox.vertices)
        insert_pos = min(max(0, after_index + 1), len(vertices))
        vertices.insert(insert_pos, point)
        self._scene.player.walkbox = Polygon(vertices=vertices)
        self.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=insert_pos)
        self.mark_dirty()
        if record_undo:
            self._command_history.push(
                command=InsertWalkboxVertexCommand(
                    context=self,
                    inserted_index=insert_pos,
                    point=point,
                )
            )

    def remove_walkbox_vertex(self, *, index: int, record_undo: bool = True) -> bool:
        """Remove a vertex from the walkbox if polygon remains valid (>=3 vertices).

        Args:
            index: Vertex index to remove.
            record_undo: Whether to record this action in the undo history.

        Returns:
            True if vertex was removed, False if minimum vertex count would be violated or index invalid.
        """
        vertices = list(self._scene.player.walkbox.vertices)
        if len(vertices) <= 3:
            return False
        if 0 <= index < len(vertices):
            removed_point = vertices.pop(index)
            self._scene.player.walkbox = Polygon(vertices=vertices)
            self.clear_selection()
            self.mark_dirty()
            if record_undo:
                self._command_history.push(
                    command=RemoveWalkboxVertexCommand(
                        context=self,
                        removed_index=index,
                        removed_point=removed_point,
                    )
                )
            return True
        return False

    # --- Hotspot Manipulation ---

    def get_hotspot_by_id(self, *, hotspot_id: str) -> HotspotModel | None:
        """Find a hotspot by its ID.

        Args:
            hotspot_id: String ID of the hotspot.

        Returns:
            The matching HotspotModel, or None if not found.
        """
        for hs in self._scene.hotspots:
            if hs.id == hotspot_id:
                return hs
        return None

    def move_hotspot_vertex(
        self,
        *,
        hotspot_id: str,
        vertex_index: int,
        new_point: Point,
        record_undo: bool = True,
    ) -> None:
        """Move a vertex of a hotspot polygon.

        Args:
            hotspot_id: String ID of the hotspot.
            vertex_index: Index of the vertex to move.
            new_point: Point containing new coordinates.
            record_undo: Whether to record this action in the undo history.
        """
        hotspot = self.get_hotspot_by_id(hotspot_id=hotspot_id)
        if hotspot is not None and hotspot.polygon is not None:
            vertices = list(hotspot.polygon.vertices)
            if 0 <= vertex_index < len(vertices):
                old_point = vertices[vertex_index]
                vertices[vertex_index] = new_point
                hotspot.polygon = Polygon(vertices=vertices)
                self.mark_dirty()
                if record_undo and old_point != new_point:
                    self._command_history.push(
                        command=MoveHotspotVertexCommand(
                            context=self,
                            hotspot_id=hotspot_id,
                            vertex_index=vertex_index,
                            old_point=old_point,
                            new_point=new_point,
                        )
                    )
