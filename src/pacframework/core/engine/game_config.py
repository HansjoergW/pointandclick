"""Game configuration and bootstrapping data structures."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig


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
    virtual_width: int = 1280
    virtual_height: int = 720
    window_width: int = 1280
    window_height: int = 720
    fullscreen: bool = False
    pixel_perfect_filter: bool = True
    screen_width: int = 1280
    screen_height: int = 720
    screen_title: str = "Point & Click Adventure"
    starting_scene: str = "room_street"
    player_start_position: tuple[float, float] = (160.0, 90.0)
    initial_items: list[str] = field(default_factory=list)
    fallback_use_item_payload: str = "ink:fallback_use_item"

    def get_window_config(self) -> WindowConfig:
        """Extract WindowConfig subset from game configuration."""
        return WindowConfig(
            width=self.window_width,
            height=self.window_height,
            title=self.screen_title,
            fullscreen=self.fullscreen,
        )

    def get_resolution_config(self) -> ResolutionConfig:
        """Extract ResolutionConfig subset from game configuration."""
        return ResolutionConfig(
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            pixel_perfect_filter=self.pixel_perfect_filter,
        )

    def __post_init__(self) -> None:
        """Synchronize legacy screen_width / screen_height with virtual_width / virtual_height."""
        if self.virtual_width == 1280 and self.screen_width != 1280:
            self.virtual_width = self.screen_width
            self.window_width = self.screen_width
        if self.virtual_height == 720 and self.screen_height != 720:
            self.virtual_height = self.screen_height
            self.window_height = self.screen_height

    @classmethod
    def from_dict(cls, data: dict[str, Any], base_dir: Path | None = None) -> "PACGameConfig":
        """Construct PACGameConfig from a dictionary, resolving relative paths against base_dir."""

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

        raw_screen_width = int(data.get("screen_width", 1280))
        raw_screen_height = int(data.get("screen_height", 720))
        virtual_width = int(data.get("virtual_width", raw_screen_width))
        virtual_height = int(data.get("virtual_height", raw_screen_height))
        window_width = int(data.get("window_width", raw_screen_width))
        window_height = int(data.get("window_height", raw_screen_height))
        fullscreen = bool(data.get("fullscreen", False))
        pixel_perfect_filter = bool(data.get("pixel_perfect_filter", True))

        return cls(
            assets_dir=assets_dir,
            scenes_dir=scenes_dir,
            items_file=items_file,
            player_spritesheet=player_spritesheet,
            ink_story_file=ink_story_file,
            i18n_dir=i18n_dir,
            default_language=str(data.get("default_language", "en")),
            virtual_width=virtual_width,
            virtual_height=virtual_height,
            window_width=window_width,
            window_height=window_height,
            fullscreen=fullscreen,
            pixel_perfect_filter=pixel_perfect_filter,
            screen_width=virtual_width,
            screen_height=virtual_height,
            screen_title=str(data.get("screen_title", "Point & Click Adventure")),
            starting_scene=str(data.get("starting_scene", "room_street")),
            player_start_position=player_start_position,
            initial_items=list(data.get("initial_items", [])),
            fallback_use_item_payload=str(data.get("fallback_use_item_payload", "ink:fallback_use_item")),
        )
