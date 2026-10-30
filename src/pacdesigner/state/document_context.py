"""Document context managing active scene, selection state, and change signals."""

from pathlib import Path
from typing import Literal

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QUndoCommand, QUndoStack

from pacdesigner.state.project_resolver import ProjectResolver
from pacdesigner.state.scene_io import SceneIO
from pacdesigner.state.visibility_manager import VisibilityManager
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import SceneModel


class DocumentContext(QObject):
    """State manager for active scene document in pacdesigner using native Qt Signals."""

    # Class-level Qt Signals
    scene_loaded = Signal()
    scene_saved = Signal()
    dirty_changed = Signal(bool)
    selection_changed = Signal(object)  # payload: str | None
    project_root_changed = Signal(object)  # payload: Path | None
    layer_visibility_changed = Signal(str, bool)
    pane_visibility_changed = Signal(str, bool)  # payload: (pane_name, visible)
    entity_visibility_changed = Signal(str, bool)
    item_visibility_changed = Signal(str, str, bool)  # payload: (entity_id, pane, visible)
    walkbox_changed = Signal()
    hotspot_changed = Signal(str)  # payload: hotspot_id
    drawing_changed = Signal(str)  # payload: drawing_id

    def __init__(self, *, scene: SceneModel | None = None, file_path: Path | str | None = None) -> None:
        """Initialize DocumentContext with an optional SceneModel and path.

        Args:
            scene: Active SceneModel or None.
            file_path: File path on disk.
        """
        super().__init__()
        self._scene: SceneModel = scene or SceneIO.create_empty_scene(scene_id="new_scene")
        self._file_path: Path | None = Path(file_path).resolve() if file_path else None
        self._project_root: Path | None = None
        self._is_dirty: bool = False
        self._undo_stack: QUndoStack = QUndoStack(self)
        self._undo_stack.cleanChanged.connect(lambda is_clean: self._on_undo_clean_changed(is_clean=is_clean))
        self._selected_item_id: str | None = None
        self._target_dimensions: tuple[int, int] = (1280, 720)

        # Delegate visibility management
        self._visibility: VisibilityManager = VisibilityManager(parent=self)
        self._visibility.layer_visibility_changed.connect(self.layer_visibility_changed)
        self._visibility.pane_visibility_changed.connect(self.pane_visibility_changed)
        self._visibility.entity_visibility_changed.connect(self.entity_visibility_changed)
        self._visibility.item_visibility_changed.connect(self.item_visibility_changed)

    @property
    def undo_stack(self) -> QUndoStack:
        """Get the central QUndoStack for command execution."""
        return self._undo_stack

    def push_command(self, *, command: QUndoCommand) -> None:
        """Push and execute a reversible command on the undo stack.

        Args:
            command: QUndoCommand instance to push.
        """
        self._undo_stack.push(command)

    def _on_undo_clean_changed(self, *, is_clean: bool) -> None:
        """Synchronize is_dirty state with QUndoStack cleanliness."""
        import shiboken6

        if shiboken6.isValid(self):
            self._set_dirty(is_dirty=not is_clean)

    @property
    def scene(self) -> SceneModel:
        """Get the active SceneModel."""
        return self._scene

    @property
    def file_path(self) -> Path | None:
        """Get the current file path."""
        return self._file_path

    @property
    def project_root(self) -> Path | None:
        """Get the active project root directory."""
        return self._project_root

    @property
    def target_dimensions(self) -> tuple[int, int]:
        """Get (width, height) target scene dimension in game coordinates."""
        if self._scene.scenery.world_bounds:
            return self._scene.scenery.world_bounds.width, self._scene.scenery.world_bounds.height
        return self._target_dimensions

    @property
    def is_dirty(self) -> bool:
        """Return True if document has unsaved modifications."""
        return self._is_dirty

    @property
    def selected_item_id(self) -> str | None:
        """Get the currently selected item identifier."""
        return self._selected_item_id

    def set_project_root(self, *, project_root: Path | str | None) -> None:
        """Set the active project root directory and notify subscribers.

        Args:
            project_root: Project root folder path or None.
        """
        resolved = Path(project_root).resolve() if project_root else None
        if self._project_root == resolved:
            return
        self._project_root = resolved

        if self._project_root:
            dims = ProjectResolver.load_target_dimensions(project_root=self._project_root)
            if dims is not None:
                self._target_dimensions = dims

        self.project_root_changed.emit(self._project_root)

    def resolve_asset_path(self, *, relative_path: Path | str) -> Path | None:
        """Resolve a relative asset path against project_root or current scene directory.

        Args:
            relative_path: Relative path string or Path.

        Returns:
            Resolved absolute Path if found or constructed, or None if path is empty.
        """
        return ProjectResolver.resolve_asset_path(
            relative_path=relative_path,
            project_root=self._project_root,
            file_path=self._file_path,
        )

    def discover_scenes(self) -> list[Path]:
        """Scan active project root for available scene YAML files.

        Returns:
            Sorted list of resolved scene file paths.
        """
        return ProjectResolver.discover_scenes(project_root=self._project_root)

    def set_selection(self, *, item_id: str | None) -> None:
        """Update active selection and emit selection_changed.

        If the selected entity's visibility was disabled, automatically enables it.

        Args:
            item_id: ID of selected element ('walkbox', hotspot id, etc.) or None.
        """
        if item_id is not None and not self.get_entity_visible(entity_id=item_id):
            self.set_entity_visible(entity_id=item_id, visible=True)

        if self._selected_item_id == item_id:
            return
        self._selected_item_id = item_id
        self.selection_changed.emit(item_id)

    def load_scene(self, *, path: Path | str) -> None:
        """Load a scene from file path and reset dirty state.

        Args:
            path: Target file path.
        """
        self._scene = SceneIO.load_scene(path=path)
        self._file_path = Path(path).resolve()
        self._visibility.reset_for_scene()
        self._undo_stack.clear()
        self._set_dirty(is_dirty=False)
        self.set_selection(item_id=None)
        self.scene_loaded.emit()

    def save(self, *, path: Path | str | None = None) -> None:
        """Save active scene to file.

        Args:
            path: Optional destination path (defaults to current file_path).
        """
        target = Path(path).resolve() if path else self._file_path
        if not target:
            raise ValueError("Cannot save without specifying a file path.")
        SceneIO.save_scene(scene=self._scene, target_path=target)
        self._file_path = target
        self._undo_stack.setClean()
        self._set_dirty(is_dirty=False)
        self.scene_saved.emit()

    def update_walkbox_vertices(self, *, vertices: list[tuple[float, float]]) -> None:
        """Update the walkbox polygon vertices.

        Args:
            vertices: List of (x, y) coordinates.
        """
        points = [Point(x=x, y=y) for x, y in vertices]
        self._scene.player.walkbox = Polygon(vertices=points)
        self._set_dirty(is_dirty=True)
        self.walkbox_changed.emit()

    def update_hotspot_polygon(self, *, hotspot_id: str, polygon: list[tuple[float, float]]) -> None:
        """Update polygon bounds of a hotspot.

        Args:
            hotspot_id: Hotspot identifier.
            polygon: List of (x, y) coordinates.
        """
        target = self.get_hotspot(hotspot_id=hotspot_id)
        if target is not None:
            target.polygon = Polygon(vertices=[Point(x=x, y=y) for x, y in polygon])
            self._set_dirty(is_dirty=True)
            self.hotspot_changed.emit(hotspot_id)

    def update_hotspot_properties(
        self,
        *,
        hotspot_id: str,
        name: str | None = None,
        walk_to: Point | None = None,
        actions: dict[str, str] | None = None,
    ) -> None:
        """Update attributes of a hotspot.

        Args:
            hotspot_id: Hotspot identifier.
            name: Optional new name.
            walk_to: Optional new walk-to point.
            actions: Optional action mapping.
        """
        target = self.get_hotspot(hotspot_id=hotspot_id)
        if not target:
            return
        if name is not None:
            target.name = name
        if walk_to is not None:
            target.walk_to = walk_to
        if actions is not None:
            target.actions = actions

        self._set_dirty(is_dirty=True)
        self.hotspot_changed.emit(hotspot_id)

    def add_hotspot(self, *, hotspot: HotspotModel) -> None:
        """Add a new hotspot to the scene.

        Args:
            hotspot: HotspotModel to add.
        """
        self._scene.hotspots.append(hotspot)
        self._set_dirty(is_dirty=True)
        self.hotspot_changed.emit(hotspot.id)

    def delete_hotspot(self, *, hotspot_id: str) -> None:
        """Remove a hotspot from the scene.

        Args:
            hotspot_id: Identifier of hotspot to remove.
        """
        self._scene.hotspots = [hs for hs in self._scene.hotspots if hs.id != hotspot_id]
        if self._selected_item_id == hotspot_id:
            self.set_selection(item_id=None)
        self._set_dirty(is_dirty=True)
        self.hotspot_changed.emit(hotspot_id)

    def get_hotspot(self, *, hotspot_id: str) -> HotspotModel | None:
        """Find a hotspot by ID in the active scene."""
        return SceneIO.find_hotspot(scene=self._scene, hotspot_id=hotspot_id)

    def get_drawing(self, *, drawing_id: str) -> DrawingBaseModel | None:
        """Find a scenery drawing by ID in the active scene."""
        return SceneIO.find_drawing(scene=self._scene, drawing_id=drawing_id)

    def move_drawing(self, *, drawing_id: str, delta_x: float, delta_y: float) -> None:
        """Translate a drawing's bounding box coordinates in game space.

        Args:
            drawing_id: Target drawing identifier.
            delta_x: Horizontal shift in game units.
            delta_y: Vertical shift in game units.
        """
        drawing = self.get_drawing(drawing_id=drawing_id)
        if drawing is not None and drawing.drawbox is not None:
            drawing.drawbox.bottom_left.x += delta_x
            drawing.drawbox.bottom_left.y += delta_y
            drawing.drawbox.top_right.x += delta_x
            drawing.drawbox.top_right.y += delta_y
            self._set_dirty(is_dirty=True)
            self.drawing_changed.emit(drawing_id)

    def update_drawing_properties(
        self,
        *,
        drawing_id: str,
        ground_offset: int | None = None,
        blocks_movement: bool | None = None,
        obstacle_depth_y: float | None = None,
        obstacle_width: float | None = None,
    ) -> None:
        """Update configurable properties of a drawing and emit drawing_changed.

        Args:
            drawing_id: Target drawing identifier.
            ground_offset: Optional ground offset in pixels.
            blocks_movement: Optional blocking pathfinding flag.
            obstacle_depth_y: Optional vertical obstacle thickness.
            obstacle_width: Optional explicit horizontal obstacle width.
        """
        drawing = self.get_drawing(drawing_id=drawing_id)
        if drawing is None:
            return
        if ground_offset is not None:
            drawing.ground_offset = ground_offset
        if blocks_movement is not None:
            drawing.blocks_movement = blocks_movement
        if obstacle_depth_y is not None:
            drawing.obstacle_depth_y = obstacle_depth_y
        if obstacle_width is not None:
            drawing.obstacle_width = obstacle_width if obstacle_width > 0 else None
        self._set_dirty(is_dirty=True)
        self.drawing_changed.emit(drawing_id)

    def update_drawing_hotspot(
        self,
        *,
        drawing_id: str,
        name: str | None = None,
        walk_to: Point | None = None,
        actions: dict[str, str] | None = None,
    ) -> None:
        """Update embedded hotspot attributes on a drawing.

        Args:
            drawing_id: Target drawing identifier.
            name: Optional new display name.
            walk_to: Optional new walk-to point.
            actions: Optional verb-action map.
        """
        drawing = self.get_drawing(drawing_id=drawing_id)
        if drawing is None or drawing.hotspot is None:
            return
        if name is not None:
            drawing.hotspot.name = name
        if walk_to is not None:
            drawing.hotspot.walk_to = walk_to
        if actions is not None:
            drawing.hotspot.actions = actions
        self._set_dirty(is_dirty=True)
        self.drawing_changed.emit(drawing_id)
        self.hotspot_changed.emit(drawing.hotspot.id or drawing_id)

    def get_layer_visible(self, *, layer: str) -> bool:
        """Get visibility state of a scene layer."""
        return self._visibility.get_layer_visible(layer=layer)

    def set_layer_visible(self, *, layer: str, visible: bool) -> None:
        """Set visibility state of a scene layer and emit layer_visibility_changed."""
        self._visibility.set_layer_visible(layer=layer, visible=visible)

    @property
    def game_pane_visible(self) -> bool:
        """Get whether GamePane is visible on canvas."""
        return self._visibility.game_pane_visible

    def set_game_pane_visible(self, *, visible: bool) -> None:
        """Set GamePane visibility state and emit pane_visibility_changed."""
        self._visibility.set_game_pane_visible(visible=visible)

    @property
    def guide_pane_visible(self) -> bool:
        """Get whether GuidePane is visible on canvas."""
        return self._visibility.guide_pane_visible

    def set_guide_pane_visible(self, *, visible: bool) -> None:
        """Set GuidePane visibility state and emit pane_visibility_changed."""
        self._visibility.set_guide_pane_visible(visible=visible)

    @property
    def edit_pane_visible(self) -> bool:
        """Get whether EditPane is visible on canvas."""
        return self._visibility.edit_pane_visible

    def set_edit_pane_visible(self, *, visible: bool) -> None:
        """Set EditPane visibility state and emit pane_visibility_changed."""
        self._visibility.set_edit_pane_visible(visible=visible)

    def get_pane_visible(self, *, pane: Literal["game", "guide", "edit"]) -> bool:
        """Get visibility state for a specific master pane."""
        return self._visibility.get_pane_visible(pane=pane)

    def set_pane_visible(self, *, pane: Literal["game", "guide", "edit"], visible: bool) -> None:
        """Set visibility state of a master pane and emit pane_visibility_changed."""
        self._visibility.set_pane_visible(pane=pane, visible=visible)

    def get_entity_visible(self, *, entity_id: str) -> bool:
        """Get visibility state of an individual scene entity."""
        return self._visibility.get_entity_visible(entity_id=entity_id)

    def set_entity_visible(self, *, entity_id: str, visible: bool) -> None:
        """Set visibility state of an individual scene entity and emit entity_visibility_changed."""
        self._visibility.set_entity_visible(entity_id=entity_id, visible=visible)

    def get_item_visible(self, *, entity_id: str, pane: Literal["game", "guide"]) -> bool:
        """Get visibility state of an entity or component for a specific canvas pane."""
        return self._visibility.get_item_visible(entity_id=entity_id, pane=pane)

    def set_item_visibility(self, *, entity_id: str, pane: Literal["game", "guide"], visible: bool) -> None:
        """Set visibility state of an entity or component for a specific canvas pane."""
        self._visibility.set_item_visibility(entity_id=entity_id, pane=pane, visible=visible)

    def _set_dirty(self, *, is_dirty: bool) -> None:
        """Set dirty flag and emit dirty_changed if state changed."""
        if self._is_dirty == is_dirty:
            return
        self._is_dirty = is_dirty
        self.dirty_changed.emit(is_dirty)
