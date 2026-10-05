"""Document context managing active scene, selection state, and change signals."""

from collections.abc import Callable
from pathlib import Path

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel, SceneModel


class DocumentContext:
    """State manager for active scene document in pacdesigner."""

    def __init__(self, *, scene: SceneModel | None = None, file_path: Path | str | None = None) -> None:
        """Initialize DocumentContext with an optional SceneModel and path.

        Args:
            scene: Active SceneModel or None.
            file_path: File path on disk.
        """
        self._scene: SceneModel = scene or SceneIO.create_empty_scene(scene_id="new_scene")
        self._file_path: Path | None = Path(file_path).resolve() if file_path else None
        self._is_dirty: bool = False
        self._selected_item_id: str | None = None

        self._on_scene_changed_callbacks: list[Callable[[], None]] = []
        self._on_dirty_changed_callbacks: list[Callable[[bool], None]] = []
        self._on_selection_changed_callbacks: list[Callable[[str | None], None]] = []

    @property
    def scene(self) -> SceneModel:
        """Get the active SceneModel."""
        return self._scene

    @property
    def file_path(self) -> Path | None:
        """Get the current file path."""
        return self._file_path

    @property
    def is_dirty(self) -> bool:
        """Return True if document has unsaved modifications."""
        return self._is_dirty

    @property
    def selected_item_id(self) -> str | None:
        """Get the currently selected item identifier."""
        return self._selected_item_id

    def subscribe_scene_changed(self, *, callback: Callable[[], None]) -> None:
        """Subscribe to scene modifications."""
        self._on_scene_changed_callbacks.append(callback)

    def subscribe_dirty_changed(self, *, callback: Callable[[bool], None]) -> None:
        """Subscribe to dirty state changes."""
        self._on_dirty_changed_callbacks.append(callback)

    def subscribe_selection_changed(self, *, callback: Callable[[str | None], None]) -> None:
        """Subscribe to selection changes."""
        self._on_selection_changed_callbacks.append(callback)

    def set_selection(self, *, item_id: str | None) -> None:
        """Update active selection and notify subscribers.

        Args:
            item_id: ID of selected element ('walkbox', hotspot id, etc.) or None.
        """
        if self._selected_item_id == item_id:
            return
        self._selected_item_id = item_id
        for cb in self._on_selection_changed_callbacks:
            cb(item_id)

    def load_scene(self, *, path: Path | str) -> None:
        """Load a scene from file path and reset dirty state.

        Args:
            path: Target file path.
        """
        self._scene = SceneIO.load_scene(path=path)
        self._file_path = Path(path).resolve()
        self._set_dirty(is_dirty=False)
        self.set_selection(item_id=None)
        self._notify_scene_changed()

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
        self._set_dirty(is_dirty=False)

    def update_walkbox_vertices(self, *, vertices: list[tuple[float, float]]) -> None:
        """Update the walkbox polygon vertices.

        Args:
            vertices: List of (x, y) coordinates.
        """
        points = [Point(x=x, y=y) for x, y in vertices]
        self._scene.player.walkbox = Polygon(vertices=points)
        self._set_dirty(is_dirty=True)
        self._notify_scene_changed()

    def update_hotspot_polygon(self, *, hotspot_id: str, polygon: list[tuple[float, float]]) -> None:
        """Update polygon bounds of a hotspot.

        Args:
            hotspot_id: Hotspot identifier.
            polygon: List of (x, y) coordinates.
        """
        target = self.get_hotspot(hotspot_id=hotspot_id)
        if not target:
            return
        points = [Point(x=x, y=y) for x, y in polygon]
        target.polygon = Polygon(vertices=points)
        self._set_dirty(is_dirty=True)
        self._notify_scene_changed()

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
        self._notify_scene_changed()

    def get_hotspot(self, *, hotspot_id: str) -> HotspotModel | None:
        """Find a hotspot by ID in the active scene.

        Args:
            hotspot_id: Hotspot identifier.

        Returns:
            The HotspotModel if found, else None.
        """
        for hs in self._scene.hotspots:
            if hs.id == hotspot_id:
                return hs
        return None

    def _set_dirty(self, *, is_dirty: bool) -> None:
        """Set dirty flag and notify subscribers if state changed."""
        if self._is_dirty == is_dirty:
            return
        self._is_dirty = is_dirty
        for cb in self._on_dirty_changed_callbacks:
            cb(is_dirty)

    def _notify_scene_changed(self) -> None:
        """Notify all subscribers that scene content has been modified."""
        for cb in self._on_scene_changed_callbacks:
            cb()
