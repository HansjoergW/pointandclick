"""Manager for per-scene editor state persistence under .pac/scenes/<scene_id>.json."""

import json
import logging
from pathlib import Path

from pacdesigner.state.workspace_models import (
    CameraConfigModel,
    GuidesConfigModel,
    SceneEditorConfigModel,
)

logger = logging.getLogger(__name__)


class SceneSettingsManager:
    """Manages loading and saving of per-scene configuration in .pac/scenes/."""

    def __init__(self, *, project_root: Path) -> None:
        """Initialize scene settings manager for a specific project root."""
        self._project_root = project_root
        self._scenes_dir = project_root / ".pac" / "scenes"

    @property
    def scenes_dir(self) -> Path:
        """Return .pac/scenes directory path."""
        return self._scenes_dir

    def ensure_scenes_dir(self) -> None:
        """Ensure .pac/scenes directory exists."""
        self._scenes_dir.mkdir(parents=True, exist_ok=True)

    def get_scene_config_path(self, *, scene_id: str) -> Path:
        """Return file path for a specific scene's editor configuration."""
        safe_id = "".join(c for c in scene_id if c.isalnum() or c in ("-", "_"))
        if not safe_id:
            safe_id = "default"
        return self._scenes_dir / f"{safe_id}.json"

    def load_scene_config(self, *, scene_id: str) -> SceneEditorConfigModel:
        """Load scene editor configuration from disk or create default."""
        file_path = self.get_scene_config_path(scene_id=scene_id)
        if not file_path.is_file():
            return SceneEditorConfigModel(scene_id=scene_id)

        try:
            raw_text = file_path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
            if not isinstance(data, dict):
                logger.warning("Corrupted scene config for %s (not a dict), using defaults", scene_id)
                return SceneEditorConfigModel(scene_id=scene_id)
            return SceneEditorConfigModel.from_dict(data=data, scene_id=scene_id)
        except (OSError, json.JSONDecodeError, ValueError) as err:
            logger.warning("Failed to load scene config for %s: %s. Using defaults.", scene_id, err)
            return SceneEditorConfigModel(scene_id=scene_id)

    def save_scene_config(self, *, config: SceneEditorConfigModel) -> None:
        """Persist scene editor configuration to disk."""
        self.ensure_scenes_dir()
        file_path = self.get_scene_config_path(scene_id=config.scene_id)
        payload = config.to_dict()
        try:
            raw_json = json.dumps(payload, indent=2, sort_keys=True)
            file_path.write_text(raw_json, encoding="utf-8")
        except OSError:
            logger.exception("Failed to save scene config for %s", config.scene_id)

    def update_and_save(
        self,
        *,
        scene_id: str,
        camera: CameraConfigModel | None = None,
        guides: GuidesConfigModel | None = None,
    ) -> SceneEditorConfigModel:
        """Load existing config, update provided sections, and persist."""
        cfg = self.load_scene_config(scene_id=scene_id)
        if camera is not None:
            cfg.camera = camera
        if guides is not None:
            cfg.guides = guides
        self.save_scene_config(config=cfg)
        return cfg
