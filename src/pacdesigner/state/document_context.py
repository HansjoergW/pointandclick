"""Document context managing active scene, selection state, and change signals."""

from pathlib import Path
from typing import Literal

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QUndoCommand, QUndoStack

from pacdesigner.state import audio_emitter_mutator
from pacdesigner.state.drawing_mutator import DrawingMutator
from pacdesigner.state.geometry_mutator import GeometryMutator
from pacdesigner.state.project_resolver import ProjectResolver
from pacdesigner.state.scene_io import SceneIO
from pacdesigner.state.visibility_manager import VisibilityManager
from pacframework.core.audio.models import AudioEmitterModel
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.json.loader import SceneBundleInfo
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import SceneModel, WalkboxModel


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
    vertex_selected = Signal(object)  # payload: int | None (index of selected vertex)
    environment_changed = Signal()
    player_changed = Signal()
    entrances_changed = Signal()
    scene_structure_changed = Signal()
    cutscene_changed = Signal(str)  # payload: cutscene_id
    pick_walk_target_requested = Signal(str, object)  # payload: (cutscene_id, step_path)
    cutscene_step_selected = Signal(
        object, object
    )  # payload: (cutscene_id: str | None, step_path: tuple[int, ...] | None)

    def __init__(self, *, scene: SceneModel | None = None, file_path: Path | str | None = None) -> None:
        """Initialize DocumentContext with an optional SceneModel and path.

        Args:
            scene: Active SceneModel or None.
            file_path: File path on disk.
        """
        super().__init__()
        self._scene: SceneModel = scene or SceneIO.create_empty_scene(scene_id="new_scene")
        self._file_path: Path | None = Path(file_path).resolve() if file_path else None
        self._pending_zone: str | None = None
        self._project_root: Path | None = None
        self._is_dirty: bool = False
        self._undo_stack: QUndoStack = QUndoStack(self)
        self._undo_stack.cleanChanged.connect(lambda is_clean: self._on_undo_clean_changed(is_clean=is_clean))
        self._selected_item_id: str | None = None
        self._selected_cutscene_id: str | None = None
        self._selected_step_path: tuple[int, ...] | None = None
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
    def viewport_dimensions(self) -> tuple[int, int]:
        """Get (width, height) virtual camera viewport dimensions from project config."""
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

    @property
    def scene_bundle_dir(self) -> Path | None:
        """Return the active Scene Bundle directory when the scene is backed by a file on disk."""
        return self._file_path.parent.resolve() if self._file_path is not None else None

    @property
    def pending_zone(self) -> str | None:
        """Return the optional Zone chosen for an unsaved newly initialized scene."""
        return self._pending_zone

    def discover_scene_bundles(self) -> list[SceneBundleInfo]:
        """Discover all Scene Bundles in the active project root.

        Returns:
            Sorted list of SceneBundleInfo instances.
        """
        return ProjectResolver.discover_scene_bundles(project_root=self._project_root)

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
        if item_id is not None and item_id.startswith("cutscene:"):
            self._selected_cutscene_id = item_id.removeprefix("cutscene:")
            self._selected_step_path = None
        self.selection_changed.emit(item_id)

    @property
    def selected_cutscene_id(self) -> str | None:
        """Return currently selected cutscene identifier, if any."""
        return self._selected_cutscene_id

    @property
    def selected_step_path(self) -> tuple[int, ...] | None:
        """Return currently selected cutscene step path, if any."""
        return self._selected_step_path

    def set_cutscene_step_selection(
        self,
        *,
        cutscene_id: str | None,
        step_path: tuple[int, ...] | None,
    ) -> None:
        """Update active cutscene step selection and emit cutscene_step_selected.

        Args:
            cutscene_id: Active cutscene identifier or None.
            step_path: Selected step index path tuple or None.
        """
        if self._selected_cutscene_id == cutscene_id and self._selected_step_path == step_path:
            return
        self._selected_cutscene_id = cutscene_id
        self._selected_step_path = step_path
        self.cutscene_step_selected.emit(cutscene_id, step_path)

    def request_walk_target_pick(self, *, cutscene_id: str, step_path: tuple[int, ...]) -> None:
        """Request canvas click-to-pick mode for a cutscene walk_to step.

        Args:
            cutscene_id: Active cutscene identifier.
            step_path: Target walk_to step index path.
        """
        self.pick_walk_target_requested.emit(cutscene_id, step_path)

    def load_scene(self, *, path: Path | str) -> None:
        """Load a scene from file path and reset dirty state.

        Args:
            path: Target file path.
        """
        self._scene = SceneIO.load_scene(path=path)
        self._file_path = Path(path).resolve()
        self._pending_zone = None
        self._visibility.reset_for_scene()
        self._undo_stack.clear()
        self._set_dirty(is_dirty=False)
        self.set_selection(item_id=None)
        self.scene_loaded.emit()

    def create_new_scene(self, *, scene: SceneModel, zone: str | None = None) -> None:
        """Initialize a brand-new scene in memory without writing to disk.

        Args:
            scene: Schema-valid initial SceneModel.
            zone: Optional target Zone directory name for first-save scaffolding.
        """
        self._scene = scene
        self._file_path = None
        self._pending_zone = zone
        self._visibility.reset_for_scene()
        self._undo_stack.clear()
        self._set_dirty(is_dirty=True)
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
        self._pending_zone = None
        self._file_path = target
        self._undo_stack.clear()
        self._set_dirty(is_dirty=False)
        self.scene_saved.emit()

    def update_walkbox_vertices(self, *, vertices: list[tuple[int, int]], walkbox_id: str | None = None) -> None:
        """Update the polygon vertices of a named walkbox (defaulting to the first walkbox)."""
        target_id = walkbox_id or (self._scene.player.walkboxes[0].id if self._scene.player.walkboxes else "")
        if target_id and GeometryMutator.update_walkbox_vertices(
            scene=self._scene, walkbox_id=target_id, vertices=vertices
        ):
            self._set_dirty(is_dirty=True)
            self.walkbox_changed.emit()

    def update_hotspot_polygon(self, *, hotspot_id: str, polygon: list[tuple[int, int]]) -> None:
        """Update polygon bounds of a hotspot."""
        if GeometryMutator.update_hotspot_polygon(scene=self._scene, hotspot_id=hotspot_id, polygon=polygon):
            self._set_dirty(is_dirty=True)
            self.hotspot_changed.emit(hotspot_id)

    def update_hotspot_properties(
        self,
        *,
        hotspot_id: str,
        name: str | None = None,
        walk_to: PixelPoint | None = None,
        actions: dict[str, str] | None = None,
    ) -> None:
        """Update attributes of a hotspot."""
        if GeometryMutator.update_hotspot_properties(
            scene=self._scene,
            hotspot_id=hotspot_id,
            name=name,
            walk_to=walk_to,
            actions=actions,
        ):
            self._set_dirty(is_dirty=True)
            self.hotspot_changed.emit(hotspot_id)

    def add_hotspot(self, *, hotspot: HotspotModel) -> None:
        """Add a new hotspot to the scene."""
        self._scene.hotspots.append(hotspot)
        self._set_dirty(is_dirty=True)
        self.hotspot_changed.emit(hotspot.id)

    def delete_hotspot(self, *, hotspot_id: str) -> None:
        """Remove a hotspot from the scene."""
        if GeometryMutator.delete_hotspot(scene=self._scene, hotspot_id=hotspot_id):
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

    def get_drawing_audio_emitter(self, *, drawing_id: str) -> AudioEmitterModel | None:
        """Find the first positional audio emitter bound to a drawing via target_entity_id.

        Args:
            drawing_id: Target drawing identifier.

        Returns:
            Bound AudioEmitterModel if present, otherwise None.
        """
        if self._scene.audio is None:
            return None
        for emitter in self._scene.audio.emitters:
            if emitter.target_entity_id == drawing_id:
                return emitter
        return None

    def get_drawing_audio_emitters(self) -> dict[str, AudioEmitterModel]:
        """Return a mapping of drawing ID to its first bound AudioEmitterModel.

        Returns:
            Dictionary keyed by target_entity_id for all entity-bound emitters.
        """
        result: dict[str, AudioEmitterModel] = {}
        if self._scene.audio is None:
            return result
        for emitter in self._scene.audio.emitters:
            if emitter.target_entity_id and emitter.target_entity_id not in result:
                result[emitter.target_entity_id] = emitter
        return result

    def move_drawing(self, *, drawing_id: str, delta_x: int, delta_y: int) -> None:
        """Translate a drawing's bounding box coordinates in virtual pixels.

        Args:
            drawing_id: Target drawing identifier.
            delta_x: Horizontal shift in virtual pixels.
            delta_y: Vertical shift in virtual pixels.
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
        image: str | None = None,
        drawbox: PixelBoundingBox | list[int] | None = None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
        scale: float | None = None,
        speed: float | None = None,
        draw_shadow: bool | None = None,
        blocks_movement: bool | None = None,
        obstacle_depth_y: int | None = None,
        obstacle_width: int | None = None,
    ) -> None:
        """Update configurable properties of a drawing and emit drawing_changed."""
        box: PixelBoundingBox | None = None
        if isinstance(drawbox, list) and len(drawbox) == 4:
            box = PixelBoundingBox(
                bottom_left=PixelPoint(x=round(drawbox[0]), y=round(drawbox[1])),
                top_right=PixelPoint(x=round(drawbox[2]), y=round(drawbox[3])),
            )
        elif isinstance(drawbox, PixelBoundingBox):
            box = drawbox

        updated = DrawingMutator.update_drawing_properties(
            scene=self._scene,
            drawing_id=drawing_id,
            image=image,
            drawbox=box,
            anchor_offset_y=anchor_offset_y,
            elevation=elevation,
            scale=scale,
            speed=speed,
            draw_shadow=draw_shadow,
            blocks_movement=blocks_movement,
            obstacle_depth_y=obstacle_depth_y,
            obstacle_width=obstacle_width,
        )
        if updated:
            self._set_dirty(is_dirty=True)
            self.drawing_changed.emit(drawing_id)

    def update_drawing_hotspot(
        self,
        *,
        drawing_id: str,
        name: str | None = None,
        walk_to: PixelPoint | None = None,
        actions: dict[str, str] | None = None,
    ) -> None:
        """Update embedded hotspot attributes on a drawing."""
        hs_id = DrawingMutator.update_drawing_hotspot(
            scene=self._scene,
            drawing_id=drawing_id,
            name=name,
            walk_to=walk_to,
            actions=actions,
        )
        if hs_id is not None:
            self._set_dirty(is_dirty=True)
            self.drawing_changed.emit(drawing_id)
            self.hotspot_changed.emit(hs_id)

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

    def list_static_audio_emitters(self) -> list[AudioEmitterModel]:
        """Return all static positional audio emitters in the active scene."""
        return audio_emitter_mutator.list_static_audio_emitters(scene=self._scene)

    def get_static_audio_emitter(self, *, emitter_id: str) -> AudioEmitterModel | None:
        """Look up a static positional audio emitter by ID."""
        return audio_emitter_mutator.get_static_audio_emitter(scene=self._scene, emitter_id=emitter_id)

    def is_audio_emitter_id_unique(self, *, candidate_id: str, exclude_id: str | None = None) -> bool:
        """Check whether candidate_id is non-empty and unique across all scene audio emitters."""
        return audio_emitter_mutator.is_audio_emitter_id_unique(
            scene=self._scene, candidate_id=candidate_id, exclude_id=exclude_id
        )

    def generate_unique_audio_emitter_id(self, *, prefix: str = "emitter") -> str:
        """Generate a unique sequential static audio emitter identifier."""
        return audio_emitter_mutator.generate_unique_audio_emitter_id(scene=self._scene, prefix=prefix)

    def add_static_audio_emitter(self, *, emitter: AudioEmitterModel, index: int | None = None) -> None:
        """Add a static positional audio emitter and notify structure and environment listeners."""
        audio_emitter_mutator.add_static_audio_emitter(scene=self._scene, emitter=emitter, index=index)
        self._set_dirty(is_dirty=True)
        self.scene_structure_changed.emit()
        self.environment_changed.emit()

    def update_static_audio_emitter(self, *, emitter_id: str, updated: AudioEmitterModel) -> bool:
        """Update a static positional audio emitter, migrating visibility and selection on rename."""
        if not audio_emitter_mutator.update_static_audio_emitter(
            scene=self._scene, emitter_id=emitter_id, updated=updated
        ):
            return False
        old_key = f"audio_emitter:{emitter_id}"
        new_key = f"audio_emitter:{updated.id}"
        renamed = emitter_id != updated.id
        if renamed:
            self._visibility.rename_item(old_entity_id=old_key, new_entity_id=new_key)
        self._set_dirty(is_dirty=True)
        if renamed:
            self.scene_structure_changed.emit()
            if self._selected_item_id == old_key:
                self.set_selection(item_id=new_key)
        self.environment_changed.emit()
        return True

    def remove_static_audio_emitter(self, *, emitter_id: str) -> tuple[int, AudioEmitterModel] | None:
        """Remove a static positional audio emitter, clearing selection if active."""
        removed = audio_emitter_mutator.remove_static_audio_emitter(scene=self._scene, emitter_id=emitter_id)
        if removed is None:
            return None
        if self._selected_item_id == f"audio_emitter:{emitter_id}":
            self.set_selection(item_id=None)
        self._set_dirty(is_dirty=True)
        self.scene_structure_changed.emit()
        self.environment_changed.emit()
        return removed

    def get_walkbox(self, *, walkbox_id: str) -> WalkboxModel | None:
        """Look up a WalkboxModel by ID in the active scene."""
        return next((wb for wb in self._scene.player.walkboxes if wb.id == walkbox_id), None)

    def is_walkbox_id_unique(self, *, candidate_id: str, exclude_id: str | None = None) -> bool:
        """Check whether candidate_id is non-empty and unique across player.walkboxes."""
        trimmed = candidate_id.strip()
        if not trimmed:
            return False
        return all(wb.id != trimmed or wb.id == exclude_id for wb in self._scene.player.walkboxes)

    def generate_unique_walkbox_id(self, *, prefix: str = "walkbox") -> str:
        """Generate the lowest unused sequential walkbox ID (walkbox_1, walkbox_2, ...)."""
        existing = {wb.id for wb in self._scene.player.walkboxes}
        idx = 1
        while f"{prefix}_{idx}" in existing:
            idx += 1
        return f"{prefix}_{idx}"

    def add_walkbox(self, *, walkbox: WalkboxModel, index: int | None = None) -> None:
        """Insert a WalkboxModel into player.walkboxes and emit structural and walkbox signals."""
        copy = walkbox.model_copy(deep=True)
        if index is None or index >= len(self._scene.player.walkboxes):
            self._scene.player.walkboxes.append(copy)
        else:
            self._scene.player.walkboxes.insert(max(0, index), copy)
        self._set_dirty(is_dirty=True)
        self.scene_structure_changed.emit()
        self.walkbox_changed.emit()

    def update_walkbox_properties(
        self,
        *,
        walkbox_id: str,
        new_id: str,
        enabled_if: str | None,
    ) -> bool:
        """Update a WalkboxModel's id and enabled_if, preserving selection and visibility on rename."""
        wb = self.get_walkbox(walkbox_id=walkbox_id)
        if wb is None:
            return False
        old_key = f"walkbox:{wb.id}"
        new_key = f"walkbox:{new_id}"
        renamed = wb.id != new_id
        wb.id = new_id
        wb.enabled_if = enabled_if
        if renamed:
            self._visibility.rename_item(old_entity_id=old_key, new_entity_id=new_key)
        self._set_dirty(is_dirty=True)
        if renamed:
            self.scene_structure_changed.emit()
            if self._selected_item_id == old_key:
                self.set_selection(item_id=new_key)
        self.walkbox_changed.emit()
        return True

    def remove_walkbox(self, *, walkbox_id: str) -> tuple[int, WalkboxModel] | None:
        """Remove a WalkboxModel by ID (enforcing min_length=1) and clear dangling selection."""
        walkboxes = self._scene.player.walkboxes
        if len(walkboxes) <= 1:
            return None
        for idx, wb in enumerate(walkboxes):
            if wb.id == walkbox_id:
                removed = walkboxes.pop(idx)
                if self._selected_item_id == f"walkbox:{walkbox_id}":
                    self.set_selection(item_id=None)
                self._set_dirty(is_dirty=True)
                self.scene_structure_changed.emit()
                self.walkbox_changed.emit()
                return (idx, removed)
        return None

    def _set_dirty(self, *, is_dirty: bool) -> None:
        """Set dirty flag and emit dirty_changed if state changed."""
        if self._is_dirty == is_dirty:
            return
        self._is_dirty = is_dirty
        self.dirty_changed.emit(is_dirty)
