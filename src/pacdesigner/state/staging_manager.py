"""Manager for scene staging and transient preview artifacts under .pac/staging/."""

import logging
import shutil
from pathlib import Path

from pacdesigner.state.scene_io import SceneIO
from pacframework.core.scene.models import SceneModel

logger = logging.getLogger(__name__)


class StagingManager:
    """Manages creation, synchronization, and cleanup of shadow staging files for preview runs."""

    def __init__(self, *, project_root: Path) -> None:
        """Initialize staging manager for a given project root."""
        self._project_root = project_root
        self._staging_dir = project_root / ".pac" / "staging"
        self._staged_assets_dir = self._staging_dir / "assets"

    @property
    def staging_dir(self) -> Path:
        """Return .pac/staging directory path."""
        return self._staging_dir

    @property
    def staged_assets_dir(self) -> Path:
        """Return .pac/staging/assets directory path."""
        return self._staged_assets_dir

    def ensure_staging_dirs(self) -> None:
        """Ensure staging directories exist."""
        self._staging_dir.mkdir(parents=True, exist_ok=True)
        self._staged_assets_dir.mkdir(parents=True, exist_ok=True)

    def get_staged_scene_path(self, *, scene_id: str) -> Path:
        """Return path for a staged scene YAML file."""
        safe_id = "".join(c for c in scene_id if c.isalnum() or c in ("-", "_"))
        if not safe_id:
            safe_id = "default"
        return self._staging_dir / f"{safe_id}.staged.yaml"

    def stage_scene(self, *, scene: SceneModel) -> Path:
        """Serialize in-memory scene to a staged YAML file."""
        self.ensure_staging_dirs()
        staged_path = self.get_staged_scene_path(scene_id=scene.id)
        SceneIO.save_scene(scene=scene, target_path=staged_path)
        logger.info("Staged scene %s to %s", scene.id, staged_path)
        return staged_path

    def stage_asset_copy(self, *, source_path: Path, relative_dest_name: str) -> Path:
        """Copy an uncommitted or temporary asset file into .pac/staging/assets/."""
        self.ensure_staging_dirs()
        dest_path = self._staged_assets_dir / relative_dest_name
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, dest_path)
        logger.info("Staged asset from %s to %s", source_path, dest_path)
        return dest_path

    def clean_staged_scene(self, *, scene_id: str) -> None:
        """Remove a specific staged scene file if present."""
        staged_path = self.get_staged_scene_path(scene_id=scene_id)
        if staged_path.is_file():
            try:
                staged_path.unlink()
                logger.info("Cleaned staged scene %s", staged_path)
            except OSError:
                logger.exception("Failed to delete staged scene file: %s", staged_path)

    def clean_all(self) -> None:
        """Clean all files in .pac/staging/."""
        if not self._staging_dir.exists():
            return
        for item in self._staging_dir.iterdir():
            try:
                if item.is_file() or item.is_symlink():
                    item.unlink()
                elif item.is_dir():
                    shutil.rmtree(item)
            except OSError:
                logger.exception("Failed to delete staging item: %s", item)
        logger.info("Cleaned all staging artifacts under %s", self._staging_dir)
