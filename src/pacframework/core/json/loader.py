"""Universal data file loader (JSON & YAML) and SceneLoader."""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import InvalidAssetManifestError, SceneNotFoundError

BINARY_IMAGE_EXTENSIONS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp", ".tga", ".ico"})
SCENE_FILE_NAMES: tuple[str, ...] = ("scene.yaml", "scene.yml", "scene.json")
ZONE_NAME_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9_-]+$")


@dataclass(frozen=True, kw_only=True)
class SceneBundleInfo:
    """Metadata describing a discovered Scene Bundle directory."""

    scene_id: str
    scene_file: Path
    bundle_dir: Path
    zone: str | None = None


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
    """Stateless loader to discover, parse, and validate Scene Bundles from JSON or YAML definitions."""

    @staticmethod
    def _collect_bundle_scene_files(*, bundle_dir: Path) -> list[Path]:
        """Return all scene.{yaml,yml,json} files directly inside bundle_dir."""
        return [bundle_dir / name for name in SCENE_FILE_NAMES if (bundle_dir / name).is_file()]

    @classmethod
    def _scan_zone_directory(
        cls,
        *,
        root: Path,
        zone_dir: Path,
        seen_ids: dict[str, Path],
        bundles: list[SceneBundleInfo],
    ) -> None:
        """Scan a single candidate Zone directory (1 level deep) for Scene Bundles."""
        for sub in sorted(zone_dir.iterdir(), key=lambda p: p.name):
            if not sub.is_dir():
                continue
            sub_files = cls._collect_bundle_scene_files(bundle_dir=sub)
            if len(sub_files) > 1:
                names = ", ".join(p.name for p in sub_files)
                msg = f"Scene Bundle '{sub}' contains multiple scene definition files: {names}."
                raise ValueError(msg)
            if len(sub_files) == 1:
                if not ZONE_NAME_PATTERN.match(zone_dir.name):
                    msg = (
                        f"Invalid Zone directory name '{zone_dir.name}' under '{root}'. "
                        "Zone names must match ^[A-Za-z0-9_-]+$."
                    )
                    raise ValueError(msg)
                cls._register_bundle(
                    scene_id=sub.name,
                    scene_file=sub_files[0],
                    bundle_dir=sub,
                    zone=zone_dir.name,
                    seen_ids=seen_ids,
                    bundles=bundles,
                )

    @staticmethod
    def _register_bundle(
        *,
        scene_id: str,
        scene_file: Path,
        bundle_dir: Path,
        zone: str | None,
        seen_ids: dict[str, Path],
        bundles: list[SceneBundleInfo],
    ) -> None:
        """Register a discovered Scene Bundle while enforcing global scene_id uniqueness."""
        if scene_id in seen_ids:
            msg = (
                f"Duplicate scene_id '{scene_id}' discovered in '{bundle_dir}' "
                f"(already defined in '{seen_ids[scene_id]}')."
            )
            raise ValueError(msg)
        seen_ids[scene_id] = bundle_dir
        bundles.append(
            SceneBundleInfo(
                scene_id=scene_id,
                scene_file=scene_file,
                bundle_dir=bundle_dir,
                zone=zone,
            )
        )

    @classmethod
    def discover_scene_bundles(cls, *, scenes_path: Path | str) -> list[SceneBundleInfo]:
        """Discover all Scene Bundles at 0 or 1 Zone level beneath scenes_path.

        Args:
            scenes_path: Root scenes directory (e.g. `<assets_dir>/scenes`).

        Returns:
            List of SceneBundleInfo sorted by (zone or "", scene_id).

        Raises:
            ValueError: If a bundle contains multiple scene definition formats, a Zone name is
                invalid, or duplicate scene_ids exist across Zones.
        """
        root = Path(scenes_path)
        if not root.is_dir():
            return []

        bundles: list[SceneBundleInfo] = []
        seen_ids: dict[str, Path] = {}

        for child in sorted(root.iterdir(), key=lambda p: p.name):
            if not child.is_dir():
                continue
            direct_files = cls._collect_bundle_scene_files(bundle_dir=child)
            if len(direct_files) > 1:
                names = ", ".join(p.name for p in direct_files)
                msg = f"Scene Bundle '{child}' contains multiple scene definition files: {names}."
                raise ValueError(msg)
            if len(direct_files) == 1:
                cls._register_bundle(
                    scene_id=child.name,
                    scene_file=direct_files[0],
                    bundle_dir=child,
                    zone=None,
                    seen_ids=seen_ids,
                    bundles=bundles,
                )
            else:
                cls._scan_zone_directory(root=root, zone_dir=child, seen_ids=seen_ids, bundles=bundles)

        bundles.sort(key=lambda b: (b.zone or "", b.scene_id))
        return bundles

    @classmethod
    def find_scene_bundle(cls, *, scenes_path: Path | str, scene_id: str) -> SceneBundleInfo:
        """Locate a Scene Bundle by globally unique scene_id across optional Zones.

        Args:
            scenes_path: Root scenes directory where Scene Bundles reside.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The matching SceneBundleInfo.

        Raises:
            SceneNotFoundError: If no matching Scene Bundle is found.
            ValueError: If bundle discovery encounters duplicate IDs or multi-format conflicts.
        """
        for bundle in cls.discover_scene_bundles(scenes_path=scenes_path):
            if bundle.scene_id == scene_id:
                return bundle
        raise SceneNotFoundError(scene_id=scene_id)

    @classmethod
    def find_scene_file(cls, *, scenes_path: Path | str, scene_id: str) -> Path:
        """Locate the scene definition file supporting .yaml, .yml, and .json extensions.

        Args:
            scenes_path: Directory path where Scene Bundles are located.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The resolved Path to the scene definition file.

        Raises:
            SceneNotFoundError: If no matching scene file is found.
        """
        return cls.find_scene_bundle(scenes_path=scenes_path, scene_id=scene_id).scene_file

    @classmethod
    def load_scene(cls, *, scenes_path: Path | str, scene_id: str) -> SceneModel:
        """Load and validate a SceneModel from the specified scenes directory.

        Args:
            scenes_path: Directory path where Scene Bundles are located.
            scene_id: The scene identifier (e.g. 'room_street').

        Returns:
            The parsed and validated SceneModel.

        Raises:
            SceneNotFoundError: If the Scene Bundle does not exist.
            ValueError: If scene.id does not match the bundle directory name.
        """
        bundle = cls.find_scene_bundle(scenes_path=scenes_path, scene_id=scene_id)
        scene = cls.load_scene_from_file(path=bundle.scene_file)
        if scene.id != bundle.bundle_dir.name:
            msg = (
                f"Scene ID mismatch in '{bundle.scene_file}': "
                f"scene.id='{scene.id}' does not match Scene Bundle directory '{bundle.bundle_dir.name}'."
            )
            raise ValueError(msg)
        return scene

    @classmethod
    def load_scene_from_file(cls, *, path: Path | str) -> SceneModel:
        """Load and validate a SceneModel directly from a scene file path.

        Args:
            path: Path to the JSON or YAML scene definition file.

        Returns:
            The parsed and validated SceneModel.

        Raises:
            ValueError: If a Scene Bundle file's scene.id does not match its parent directory name.
        """
        target = Path(path).resolve()
        data = load_data_file(path=target)
        scene = SceneModel.model_validate(data)
        if target.name in SCENE_FILE_NAMES and scene.id != target.parent.name:
            msg = (
                f"Scene ID mismatch in '{target}': "
                f"scene.id='{scene.id}' does not match Scene Bundle directory '{target.parent.name}'."
            )
            raise ValueError(msg)
        return scene


__all__ = [
    "BINARY_IMAGE_EXTENSIONS",
    "SCENE_FILE_NAMES",
    "ZONE_NAME_PATTERN",
    "SceneBundleInfo",
    "SceneLoader",
    "load_data_file",
]
