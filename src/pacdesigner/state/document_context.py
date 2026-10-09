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
        self._project_root: Path | None = None
        self._is_dirty: bool = False
        self._selected_item_id: str | None = None
        self._target_dimensions: tuple[int, int] = (1280, 720)
        self._layer_visibility: dict[str, bool] = {
            "background": True,
            "foreground": True,
            "walkbox": True,
            "hotspots": True,
            "drawings": True,
        }

        self._on_scene_changed_callbacks: list[Callable[[], None]] = []
        self._on_dirty_changed_callbacks: list[Callable[[bool], None]] = []
        self._on_selection_changed_callbacks: list[Callable[[str | None], None]] = []
        self._on_project_root_changed_callbacks: list[Callable[[Path | None], None]] = []
        self._on_layer_visibility_changed_callbacks: list[Callable[[str, bool], None]] = []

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

        # Try loading target virtual resolution from game config if present
        if self._project_root:
            cfg_candidates = [
                self._project_root / "assets" / "config" / "game_config.yaml",
                self._project_root / "assets" / "config" / "game_config.json",
                self._project_root / "config" / "game_config.yaml",
            ]
            for cfg_path in cfg_candidates:
                if cfg_path.exists():
                    try:
                        from pacframework.core.engine.game_config import PACGameConfig

                        cfg = PACGameConfig.from_file(path=cfg_path, base_dir=self._project_root)
                        self._target_dimensions = (cfg.resolution.virtual_width, cfg.resolution.virtual_height)
                        break
                    except Exception:
                        pass

        for cb in self._on_project_root_changed_callbacks:
            cb(self._project_root)

    def resolve_asset_path(self, *, relative_path: Path | str) -> Path | None:
        """Resolve a relative asset path against project_root or current scene directory.

        Args:
            relative_path: Relative path string or Path.

        Returns:
            Resolved absolute Path if found or constructed, or None if path is empty.
        """
        path_str = str(relative_path).strip()
        if not path_str:
            return None
        candidate = Path(path_str)
        if candidate.is_absolute():
            return candidate

        # 1. Try resolving against explicit project root
        if self._project_root:
            p = (self._project_root / candidate).resolve()
            if p.exists():
                return p

        # 2. Try resolving against file_path parent
        if self._file_path:
            p = (self._file_path.parent / candidate).resolve()
            if p.exists():
                return p

        # 3. Default fallback to project root or file parent even if not yet existing
        if self._project_root:
            return (self._project_root / candidate).resolve()
        if self._file_path:
            return (self._file_path.parent / candidate).resolve()
        return candidate.resolve()

    def discover_scenes(self) -> list[Path]:
        """Scan active project root for available scene YAML files.

        Returns:
            Sorted list of resolved scene file paths.
        """
        if not self._project_root or not self._project_root.exists():
            return []

        scenes_dir = self._project_root / "assets" / "data" / "scenes"
        search_dirs = [scenes_dir] if scenes_dir.exists() else [self._project_root / "assets", self._project_root]

        found_scenes: set[Path] = set()
        for s_dir in search_dirs:
            if s_dir.exists():
                for p in s_dir.glob("**/*.yaml"):
                    if p.name.startswith("room_") or "scene" in p.name.lower():
                        found_scenes.add(p.resolve())

        return sorted(found_scenes, key=lambda p: p.name)

    def subscribe_project_root_changed(self, *, callback: Callable[[Path | None], None]) -> None:
        """Subscribe to project root changes."""
        self._on_project_root_changed_callbacks.append(callback)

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

    def get_layer_visible(self, *, layer: str) -> bool:
        """Get visibility state of a scene layer.

        Args:
            layer: Layer identifier ('background', 'foreground', 'walkbox', 'hotspots', 'drawings').

        Returns:
            True if layer is visible, False otherwise.
        """
        return self._layer_visibility.get(layer.lower(), True)

    def set_layer_visible(self, *, layer: str, visible: bool) -> None:
        """Set visibility state of a scene layer and notify subscribers.

        Args:
            layer: Layer identifier.
            visible: Whether the layer should be visible.
        """
        canonical_layer = layer.lower()
        if self._layer_visibility.get(canonical_layer) == visible:
            return
        self._layer_visibility[canonical_layer] = visible
        for cb in self._on_layer_visibility_changed_callbacks:
            cb(canonical_layer, visible)

    def subscribe_layer_visibility_changed(self, *, callback: Callable[[str, bool], None]) -> None:
        """Register a callback for layer visibility toggles.

        Args:
            callback: Callback accepting (layer_name, visible).
        """
        self._on_layer_visibility_changed_callbacks.append(callback)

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
