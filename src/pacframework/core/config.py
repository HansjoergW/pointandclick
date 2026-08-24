"""Configuration models and factories for the PAC Framework."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class PACGameConfig:
    """Strongly-typed declarative configuration for Point & Click adventure game execution."""

    assets_dir: Path
    scenes_dir: Path
    items_file: Path
    player_spritesheet: Path
    ink_story_file: Path | None = None
    i18n_dir: Path | None = None
    default_language: str = "en"
    screen_width: int = 640
    screen_height: int = 360
    screen_title: str = "Point & Click Adventure"
    starting_scene: str = "room_street"
    player_start_position: tuple[float, float] = (160.0, 90.0)
    initial_items: list[str] = field(default_factory=list)
    fallback_use_item_payload: str = "ink:fallback_use_item"

    @classmethod
    def from_dict(cls, data: dict[str, Any], base_dir: Path | None = None) -> "PACGameConfig":
        """Construct PACGameConfig from a dictionary, resolving relative paths against base_dir.

        Args:
            data: Dictionary containing configuration fields.
            base_dir: Optional base directory to resolve relative paths against.

        Returns:
            Instantiated PACGameConfig.
        """

        def resolve_path(val: str | Path | None) -> Path | None:
            if val is None:
                return None
            p = Path(val)
            if not p.is_absolute() and base_dir is not None:
                return (base_dir / p).resolve()
            return p.resolve()

        assets_dir = resolve_path(data["assets_dir"])
        scenes_dir = resolve_path(data["scenes_dir"])
        items_file = resolve_path(data["items_file"])
        player_spritesheet = resolve_path(data["player_spritesheet"])
        ink_story_file = resolve_path(data.get("ink_story_file"))
        i18n_dir = resolve_path(data.get("i18n_dir"))

        if assets_dir is None or scenes_dir is None or items_file is None or player_spritesheet is None:
            msg = "Missing required directory or file path in config data."
            raise ValueError(msg)

        player_start_pos_data = data.get("player_start_position", (160.0, 90.0))
        if isinstance(player_start_pos_data, list | tuple) and len(player_start_pos_data) == 2:
            player_start_position = (float(player_start_pos_data[0]), float(player_start_pos_data[1]))
        else:
            player_start_position = (160.0, 90.0)

        return cls(
            assets_dir=assets_dir,
            scenes_dir=scenes_dir,
            items_file=items_file,
            player_spritesheet=player_spritesheet,
            ink_story_file=ink_story_file,
            i18n_dir=i18n_dir,
            default_language=str(data.get("default_language", "en")),
            screen_width=int(data.get("screen_width", 640)),
            screen_height=int(data.get("screen_height", 360)),
            screen_title=str(data.get("screen_title", "Point & Click Adventure")),
            starting_scene=str(data.get("starting_scene", "room_street")),
            player_start_position=player_start_position,
            initial_items=list(data.get("initial_items", [])),
            fallback_use_item_payload=str(data.get("fallback_use_item_payload", "ink:fallback_use_item")),
        )
