"""Project asset resolver and scene discovery utilities for pacdesigner."""

from pathlib import Path

from pacframework.core.engine.game_config import PACGameConfig


class ProjectResolver:
    """Handles project root asset path resolution and scene file discovery."""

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
        """Resolve a relative asset path against project_root or current scene directory.

        Args:
            relative_path: Relative path string or Path.
            project_root: Optional project root path.
            file_path: Optional active scene file path.

        Returns:
            Resolved absolute Path if constructed, or None if path is empty.
        """
        path_str = str(relative_path).strip()
        if not path_str:
            return None
        candidate = Path(path_str)
        if candidate.is_absolute():
            return candidate

        # 1. Try resolving against explicit project root
        if project_root is not None:
            p = (project_root / candidate).resolve()
            if p.exists():
                return p

        # 2. Try resolving against file_path parent
        if file_path is not None:
            p = (file_path.parent / candidate).resolve()
            if p.exists():
                return p

        # 3. Default fallback to project root or file parent even if not yet existing
        if project_root is not None:
            return (project_root / candidate).resolve()
        if file_path is not None:
            return (file_path.parent / candidate).resolve()
        return candidate.resolve()

    @staticmethod
    def discover_scenes(*, project_root: Path | None) -> list[Path]:
        """Scan active project root for available scene YAML files.

        Args:
            project_root: Project root path.

        Returns:
            Sorted list of resolved scene file paths.
        """
        if not project_root or not project_root.exists():
            return []

        scenes_dir = project_root / "assets" / "data" / "scenes"
        search_dirs = [scenes_dir] if scenes_dir.exists() else [project_root / "assets", project_root]

        found_scenes: set[Path] = set()
        for s_dir in search_dirs:
            if s_dir.exists():
                for p in s_dir.glob("**/*.yaml"):
                    if p.name.startswith("room_") or "scene" in p.name.lower():
                        found_scenes.add(p.resolve())

        return sorted(found_scenes)
