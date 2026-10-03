"""ProjectRootContext resolving game project directory, configuration, and scenes."""

from dataclasses import dataclass
from pathlib import Path

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.json.loader import load_data_file


@dataclass(slots=True, kw_only=True)
class ProjectRootContext:
    """Encapsulates the detected or explicit game project root directory and configuration."""

    root_path: Path
    game_config: PACGameConfig | None = None
    assets_dir: Path
    scenes_dir: Path
    items_path: Path | None = None

    @classmethod
    def detect_project_root(cls, *, search_start: Path | str) -> Path:
        """Find the root directory of a game project by traversing upward.

        Checks for markers like 'assets/config/game_config.yaml', 'assets/config/game_config.json',
        'config/game_config.yaml', or 'pyproject.toml'. Falls back to search_start if none found.

        Args:
            search_start: Initial file or directory path.

        Returns:
            Resolved Path representing the detected project root.
        """
        start = Path(search_start).resolve()
        current = start if start.is_dir() else start.parent

        candidate = current
        while True:
            # Check if candidate has assets/config/game_config.*
            if (candidate / "assets" / "config" / "game_config.yaml").is_file():
                return candidate
            if (candidate / "assets" / "config" / "game_config.json").is_file():
                return candidate
            if (candidate / "assets" / "data" / "scenes").is_dir():
                return candidate

            # Check if candidate itself is assets/ and parent has assets/config/game_config.*
            if candidate.name == "assets" and (
                (candidate / "config" / "game_config.yaml").is_file()
                or (candidate / "config" / "game_config.json").is_file()
            ):
                return candidate.parent

            # Check if candidate has config/game_config.* directly
            if (candidate / "config" / "game_config.yaml").is_file():
                return candidate
            if (candidate / "config" / "game_config.json").is_file():
                return candidate

            # Stop if we hit root
            parent = candidate.parent
            if parent == candidate:
                break
            candidate = parent

        return current

    @classmethod
    def _parse_game_config(cls, *, cfg_file: Path, root: Path) -> PACGameConfig | None:
        """Attempt to load and validate PACGameConfig from a file."""
        if not cfg_file.is_file():
            return None
        try:
            data = load_data_file(path=cfg_file)
            if not isinstance(data, dict):
                return None
            if "assets" in data and isinstance(data["assets"], dict):
                raw_assets = data["assets"].get("assets_dir", "assets")
                raw_assets_path = Path(raw_assets)
                if not raw_assets_path.is_absolute():
                    data["assets"]["assets_dir"] = str(root / raw_assets_path)
            return PACGameConfig.model_validate(data)
        except Exception:
            return None

    @classmethod
    def from_path(cls, *, path: Path | str | None = None) -> "ProjectRootContext":
        """Construct ProjectRootContext from an explicit path or auto-detection.

        Args:
            path: Optional directory or file path. If None, uses current working directory.

        Returns:
            Constructed ProjectRootContext.
        """
        target = Path(path).resolve() if path is not None else Path.cwd()
        root = cls.detect_project_root(search_start=target)

        # Look for game config
        config_candidates = [
            root / "assets" / "config" / "game_config.yaml",
            root / "assets" / "config" / "game_config.json",
            root / "config" / "game_config.yaml",
            root / "config" / "game_config.json",
        ]

        game_config: PACGameConfig | None = None
        for cfg_file in config_candidates:
            game_config = cls._parse_game_config(cfg_file=cfg_file, root=root)
            if game_config is not None:
                break

        if game_config is not None:
            assets_dir = game_config.assets.assets_dir
            scenes_dir = game_config.assets.scenes_dir
            items_path = game_config.assets.items_file if game_config.assets.items_file.is_file() else None
        else:
            # Fallback conventions
            assets_dir = (root / "assets") if (root / "assets").is_dir() else root
            if (assets_dir / "data" / "scenes").is_dir():
                scenes_dir = assets_dir / "data" / "scenes"
            elif (root / "data" / "scenes").is_dir():
                scenes_dir = root / "data" / "scenes"
            elif (root / "scenes").is_dir():
                scenes_dir = root / "scenes"
            else:
                scenes_dir = assets_dir / "data" / "scenes"

            items_candidates = [
                assets_dir / "data" / "items.yaml",
                assets_dir / "data" / "items.json",
                assets_dir / "items.json",
                root / "data" / "items.yaml",
                root / "data" / "items.json",
            ]
            items_path = next((p for p in items_candidates if p.is_file()), None)

        return cls(
            root_path=root,
            game_config=game_config,
            assets_dir=assets_dir,
            scenes_dir=scenes_dir,
            items_path=items_path,
        )

    def discover_scenes(self) -> list[tuple[str, Path]]:
        """Scan the project scenes directory for all scene definition files.

        Returns:
            Alphabetically sorted list of (scene_id, file_path) tuples.
        """
        scenes: list[tuple[str, Path]] = []
        if not self.scenes_dir.is_dir():
            return scenes

        for ext in ("*.yaml", "*.yml", "*.json"):
            for scene_file in self.scenes_dir.glob(ext):
                if scene_file.is_file():
                    # Clean scene_id from stem
                    scene_id = scene_file.stem.replace(".scene", "")
                    scenes.append((scene_id, scene_file))

        # Sort uniquely by scene_id
        unique_scenes = {sid: p for sid, p in scenes}
        return sorted(unique_scenes.items(), key=lambda item: item[0])
