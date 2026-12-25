"""Project asset resolver and Scene Bundle discovery utilities for pacdesigner."""

from pathlib import Path

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.json.loader import (
    SCENE_FILE_NAMES,
    ZONE_NAME_PATTERN,
    SceneBundleInfo,
    SceneLoader,
)


class ProjectResolver:
    """Handles project root asset path resolution, Scene Bundle discovery, and path formatting."""

    @staticmethod
    def load_target_dimensions(*, project_root: Path) -> tuple[int, int] | None:
        """Attempt to load target virtual resolution from game config.

        Args:
            project_root: Project root folder path.

        Returns:
            Tuple of (virtual_width, virtual_height) or None if config not found.
        """
        cfg_candidates = [
            project_root / "assets" / "config" / "game_config.yaml",
            project_root / "assets" / "config" / "game_config.json",
            project_root / "config" / "game_config.yaml",
        ]
        for cfg_path in cfg_candidates:
            if cfg_path.exists():
                try:
                    cfg = PACGameConfig.from_file(path=cfg_path, base_dir=project_root)
                    return (cfg.resolution.virtual_width, cfg.resolution.virtual_height)
                except Exception:
                    pass
        return None

    @staticmethod
    def resolve_asset_path(
        *,
        relative_path: Path | str,
        project_root: Path | None,
        file_path: Path | None,
    ) -> Path | None:
        """Resolve a relative asset path using Scene-Local-First semantics.

        Args:
            relative_path: Relative path string or Path.
            project_root: Optional project root path.
            file_path: Optional active scene file path (whose parent is the Scene Bundle directory).

        Returns:
            Resolved absolute Path if constructed, or None if path is empty.
        """
        path_str = str(relative_path).strip()
        if not path_str:
            return None
        candidate = Path(path_str)
        if candidate.is_absolute():
            return candidate

        is_shared_prefixed = bool(candidate.parts) and candidate.parts[0] == "shared"

        # 1. Scene-local-first (unless explicitly prefixed with shared/)
        if not is_shared_prefixed and file_path is not None:
            local_p = (file_path.parent / candidate).resolve()
            if local_p.exists():
                return local_p

        # 2. Try resolving against project_root/assets and project_root
        if project_root is not None:
            assets_p = (project_root / "assets" / candidate).resolve()
            if assets_p.exists():
                return assets_p
            root_p = (project_root / candidate).resolve()
            if root_p.exists():
                return root_p

        # 3. Fallback when file does not yet exist on disk
        if project_root is not None:
            if is_shared_prefixed:
                return (project_root / "assets" / candidate).resolve()
            return (project_root / candidate).resolve()
        if file_path is not None:
            return (file_path.parent / candidate).resolve()
        return candidate.resolve()

    @staticmethod
    def discover_scene_bundles(*, project_root: Path | None) -> list[SceneBundleInfo]:
        """Discover all Scene Bundles under `<project_root>/assets/scenes/` (0 or 1 Zone level).

        Args:
            project_root: Project root path.

        Returns:
            Sorted list of SceneBundleInfo instances.
        """
        if not project_root or not project_root.exists():
            return []
        scenes_dir = project_root / "assets" / "scenes"
        if not scenes_dir.is_dir():
            return []
        return SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)

    @staticmethod
    def discover_scenes(*, project_root: Path | None) -> list[Path]:
        """Scan active project root for available Scene Bundle definition files.

        Args:
            project_root: Project root path.

        Returns:
            Sorted list of resolved scene file paths.
        """
        return [
            bundle.scene_file.resolve() for bundle in ProjectResolver.discover_scene_bundles(project_root=project_root)
        ]

    @staticmethod
    def list_zones(*, project_root: Path | None) -> list[str]:
        """Return sorted unique Zone directory names present under `<project_root>/assets/scenes/`.

        Args:
            project_root: Project root path.

        Returns:
            Sorted list of valid Zone names.
        """
        if not project_root or not project_root.exists():
            return []
        scenes_dir = project_root / "assets" / "scenes"
        if not scenes_dir.is_dir():
            return []

        zones: set[str] = {
            bundle.zone for bundle in ProjectResolver.discover_scene_bundles(project_root=project_root) if bundle.zone
        }
        for child in scenes_dir.iterdir():
            if not child.is_dir():
                continue
            has_direct_scene = any((child / name).is_file() for name in SCENE_FILE_NAMES)
            if not has_direct_scene and ZONE_NAME_PATTERN.match(child.name):
                zones.add(child.name)
        return sorted(zones)

    @staticmethod
    def format_bundle_label(*, bundle: SceneBundleInfo) -> str:
        """Format a Scene Bundle for display in the toolbar scene switcher.

        Args:
            bundle: Discovered SceneBundleInfo.

        Returns:
            `"<zone> / <scene_id>"` when grouped in a Zone, otherwise `"<scene_id>"`.
        """
        if bundle.zone:
            return f"{bundle.zone} / {bundle.scene_id}"
        return bundle.scene_id

    @staticmethod
    def format_asset_path(
        *,
        target_path: Path,
        project_root: Path | None,
        scene_bundle_dir: Path | None = None,
    ) -> str:
        """Serialize an asset file path as scene-local when inside the active bundle, else assets/-relative.

        Args:
            target_path: Absolute or relative path to the selected asset file.
            project_root: Active project root directory.
            scene_bundle_dir: Optional active Scene Bundle directory.

        Returns:
            POSIX relative path string suitable for storage in `scene.yaml`.
        """
        resolved_target = target_path.resolve()
        if scene_bundle_dir is not None:
            resolved_bundle = scene_bundle_dir.resolve()
            if resolved_bundle in resolved_target.parents:
                return resolved_target.relative_to(resolved_bundle).as_posix()

        if project_root is not None:
            assets_root = (project_root / "assets").resolve()
            if assets_root in resolved_target.parents:
                return resolved_target.relative_to(assets_root).as_posix()
            resolved_root = project_root.resolve()
            if resolved_root in resolved_target.parents:
                return resolved_target.relative_to(resolved_root).as_posix()

        return resolved_target.as_posix()
