import json
from pathlib import Path

from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import SceneNotFoundError


class SceneLoader:
    """Stateless loader to parse and validate game scenes from JSON definitions."""

    @staticmethod
    def load_scene(*, scenes_path: Path | str, scene_id: str) -> SceneModel:
        """Load and validate a SceneModel from the specified directory.

        Args:
            scenes_path: Directory path where scene JSON files are located.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        scene_file = Path(scenes_path) / f"{scene_id}.json"
        if not scene_file.exists():
            raise SceneNotFoundError(scene_id=scene_id)

        with open(scene_file, encoding="utf-8") as f:
            data = json.load(f)
            return SceneModel.model_validate(data)
