"""Deterministic YAML serialization for scene models preserving coordinate flow sequences."""

from pathlib import Path
from typing import Any

import yaml

from pacframework.core.interactions.models import EmbeddedHotspotModel, HotspotModel
from pacframework.core.json.loader import load_data_file
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.models import EntranceModel, PlayerSceneModel, SceneModel, SceneryModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class FlowSequence(list[Any]):
    """Marker class indicating a sequence that must be serialized in YAML flow style [x, y]."""


class CustomYamlDumper(yaml.SafeDumper):
    """Custom SafeDumper configured for flow sequences and clean formatting."""


def _flow_sequence_representer(  # ruff: ignore[too-many-positional-arguments]
    dumper: CustomYamlDumper,
    data: FlowSequence,
) -> yaml.Node:
    """YAML representer outputting FlowSequence in compact flow style."""
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=True)


CustomYamlDumper.add_representer(FlowSequence, _flow_sequence_representer)  # type: ignore[reportArgumentType]


class SceneIO:
    """Static serializer for loading and saving scene models to/from YAML definitions."""

    @classmethod
    def load_scene(cls, *, path: Path | str) -> SceneModel:
        """Load and validate a SceneModel from a YAML or JSON file path.

        Args:
            path: Target file path.

        Returns:
            The parsed and validated SceneModel.

        Raises:
            FileNotFoundError: If the target file does not exist.
            ValueError: If file content is not valid YAML/JSON dictionary.
        """
        data = load_data_file(path=path)
        scene = SceneModel.model_validate(data)
        cls._ensure_drawing_ids(scene=scene)
        return scene

    @staticmethod
    def _ensure_drawing_ids(*, scene: SceneModel) -> None:
        """Guarantee all drawings have unique non-empty IDs for editor tracking."""
        counts: dict[str, int] = {}
        for drawing in scene.scenery.drawings:
            draw_type = "drawing"
            if isinstance(drawing, (StaticImageDrawingModel, AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
                draw_type = drawing.draw_type
            counts[draw_type] = counts.get(draw_type, 0) + 1
            if not drawing.id:
                drawing.id = f"{draw_type}_{counts[draw_type]}"

    @staticmethod
    def find_drawing(*, scene: SceneModel, drawing_id: str) -> DrawingBaseModel | None:
        """Find a drawing in scene by ID."""
        for d in scene.scenery.drawings:
            if d.id == drawing_id:
                return d
        return None

    @staticmethod
    def find_hotspot_target(
        *, scene: SceneModel, hotspot_id: str
    ) -> tuple[HotspotModel | EmbeddedHotspotModel, DrawingBaseModel | None] | None:
        """Find the mutable hotspot or embedded drawing hotspot target by ID."""
        for hs in scene.hotspots:
            if hs.id == hotspot_id:
                return (hs, None)

        for d in scene.scenery.drawings:
            if d.hotspot is not None:
                d_id = d.id or "drawing"
                hs_id = d.hotspot.id or d_id
                if hs_id == hotspot_id:
                    return (d.hotspot, d)
        return None

    @staticmethod
    def find_hotspot(*, scene: SceneModel, hotspot_id: str) -> HotspotModel | None:
        """Find a hotspot in scene by ID, including embedded drawing hotspots."""
        for hs in scene.hotspots:
            if hs.id == hotspot_id:
                return hs

        for d in scene.scenery.drawings:
            if d.hotspot is not None:
                d_id = d.id or "drawing"
                hs_id = d.hotspot.id or d_id
                if hs_id == hotspot_id:
                    return d.hotspot.to_hotspot_model(default_id=d_id, default_visible_if=d.visible_if)
        return None

    @classmethod
    def save_scene(cls, *, scene: SceneModel, target_path: Path | str) -> None:
        """Serialize a SceneModel to YAML with compact flow coordinate formatting [x, y].

        Args:
            scene: SceneModel instance to serialize.
            target_path: Destination file path.
        """
        payload = cls.scene_to_dict(scene=scene)
        SceneModel.model_validate(payload)
        out_path = Path(target_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        with out_path.open("w", encoding="utf-8") as f:
            yaml.dump(
                payload,
                f,
                Dumper=CustomYamlDumper,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
            )

    @classmethod
    def scene_to_dict(cls, *, scene: SceneModel) -> dict[str, Any]:
        """Convert a SceneModel to an export dictionary with coordinates converted to FlowSequence.

        Args:
            scene: The SceneModel instance.

        Returns:
            Dictionary payload ready for YAML dumping.
        """
        data = scene.model_dump(exclude_none=True, by_alias=True)
        if scene.scenery and scene.scenery.drawings:
            data["scenery"]["drawings"] = [
                d.model_dump(exclude_none=True, by_alias=True) for d in scene.scenery.drawings
            ]
        return cls._transform_coordinates_to_flow(data=data)

    @classmethod
    def _transform_coordinates_to_flow(cls, *, data: Any) -> Any:
        """Recursively scan data structures and wrap 2D coordinate pairs in FlowSequence."""
        if isinstance(data, dict):
            if set(data.keys()) == {"x", "y"}:
                x_val = data["x"]
                y_val = data["y"]
                x_num = int(x_val) if isinstance(x_val, float) and x_val.is_integer() else x_val
                y_num = int(y_val) if isinstance(y_val, float) and y_val.is_integer() else y_val
                return FlowSequence([x_num, y_num])

            transformed_dict: dict[str, Any] = {}
            for k, v in data.items():
                if k in ("walkbox", "polygon", "drawbox", "waypoints") and isinstance(v, (dict, list)):
                    if isinstance(v, dict) and "vertices" in v and isinstance(v["vertices"], list):
                        transformed_dict[k] = [cls._transform_coordinates_to_flow(data=item) for item in v["vertices"]]
                    elif isinstance(v, list):
                        transformed_dict[k] = [cls._transform_coordinates_to_flow(data=item) for item in v]
                    else:
                        transformed_dict[k] = cls._transform_coordinates_to_flow(data=v)
                else:
                    transformed_dict[k] = cls._transform_coordinates_to_flow(data=v)
            return transformed_dict

        if isinstance(data, list):
            if cls._is_coord_pair(val=data):
                x_val = data[0]
                y_val = data[1]
                x_num = int(x_val) if isinstance(x_val, float) and x_val.is_integer() else x_val
                y_num = int(y_val) if isinstance(y_val, float) and y_val.is_integer() else y_val
                return FlowSequence([x_num, y_num])
            return [cls._transform_coordinates_to_flow(data=item) for item in data]

        return data

    @staticmethod
    def _is_coord_pair(*, val: Any) -> bool:
        """Check if value is a 2-element sequence of numbers [x, y]."""
        return isinstance(val, (list, tuple)) and len(val) == 2 and all(isinstance(n, (int, float)) for n in val)

    @classmethod
    def create_empty_scene(cls, *, scene_id: str, background_path: str = "") -> SceneModel:
        """Generate a valid baseline SceneModel for newly created scenes.

        Args:
            scene_id: The unique scene identifier.
            background_path: Relative path to default background texture.

        Returns:
            A minimal valid SceneModel.
        """
        default_walkbox = Polygon(
            vertices=[
                Point(x=100, y=50),
                Point(x=700, y=50),
                Point(x=700, y=150),
                Point(x=100, y=150),
            ]
        )
        player = PlayerSceneModel(
            start_point=Point(x=400, y=100),
            walkbox=default_walkbox,
            initial_action="wait",
            entrances={"default": EntranceModel(position=Point(x=400, y=100), direction="down")},
        )
        scenery = SceneryModel(
            background_image=background_path,
            foreground_image=None,
            drawings=[],
        )
        return SceneModel(
            id=scene_id,
            player=player,
            scenery=scenery,
            hotspots=[],
            cutscenes={},
        )
