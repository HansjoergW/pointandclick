"""Universal data file loader (JSON & YAML) and SceneLoader."""

import json
from pathlib import Path
from typing import Any

import yaml

from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import InvalidAssetManifestError, SceneNotFoundError

BINARY_IMAGE_EXTENSIONS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp", ".tga", ".ico"})


def load_data_file(*, path: Path | str) -> dict[str, Any]:
    """Load and parse a data file supporting both JSON and YAML transparently.

    Args:
        path: Path to the .json, .yaml, or .yml file.

    Returns:
        Parsed dictionary payload.

    Raises:
        FileNotFoundError: If the target file does not exist.
        InvalidAssetManifestError: If a binary image file is passed instead of a YAML/JSON manifest.
        ValueError: If file content is not a valid dictionary or has an unsupported format.
    """
    target = Path(path).resolve()
    if not target.is_file():
        msg = f"Data file not found at: {target}"
        raise FileNotFoundError(msg)

    suffix = target.suffix.lower()
    if suffix in BINARY_IMAGE_EXTENSIONS:
        raise InvalidAssetManifestError(
            file_path=str(target),
            message=(
                f"Cannot parse binary image '{suffix}' as a text manifest; "
                "provide a companion .yaml/.yml/.json manifest."
            ),
        )
    with target.open(encoding="utf-8") as f:
        if suffix in (".yaml", ".yml"):
            data = yaml.safe_load(f)
        elif suffix == ".json":
            data = json.load(f)
        else:
            # Fallback: try JSON then YAML
            content = f.read()
            try:
                data = json.loads(content)
            except Exception:
                data = yaml.safe_load(content)

    if not isinstance(data, dict):
        msg = f"Data file '{target}' must contain a root dictionary, got {type(data).__name__}"
        raise ValueError(msg)

    return data


class SceneLoader:
    """Stateless loader to find, parse, and validate game scenes from JSON or YAML definitions."""

    @staticmethod
    def find_scene_file(*, scenes_path: Path | str, scene_id: str) -> Path:
        """Locate the scene definition file supporting .yaml, .yml, and .json extensions.

        Args:
            scenes_path: Directory path where scene files are located.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The resolved Path to the scene definition file.

        Raises:
            SceneNotFoundError: If no matching scene file is found.
        """
        dir_path = Path(scenes_path)
        candidates = [
            dir_path / f"{scene_id}.yaml",
            dir_path / f"{scene_id}.yml",
            dir_path / f"{scene_id}.json",
        ]

        for candidate in candidates:
            if candidate.is_file():
                return candidate

        raise SceneNotFoundError(scene_id=scene_id)

    @classmethod
    def load_scene(cls, *, scenes_path: Path | str, scene_id: str) -> SceneModel:
        """Load and validate a SceneModel from the specified directory.

        Args:
            scenes_path: Directory path where scene files are located.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed and validated SceneModel.

        Raises:
            SceneNotFoundError: If the scene file does not exist.
        """
        scene_file = cls.find_scene_file(scenes_path=scenes_path, scene_id=scene_id)
        return cls.load_scene_from_file(path=scene_file)

    @classmethod
    def load_scene_from_file(cls, *, path: Path | str) -> SceneModel:
        """Load and validate a SceneModel directly from a scene file path.

        Args:
            path: Path to the JSON or YAML scene definition file.

        Returns:
            The parsed and validated SceneModel.
        """
        data = load_data_file(path=path)
        return SceneModel.model_validate(data)


__all__ = ["BINARY_IMAGE_EXTENSIONS", "SceneLoader", "load_data_file"]
