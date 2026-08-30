"""Top-level game configuration model compositing modular sub-configurations."""

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.gameplay_config import GameplayConfig
from pacframework.core.engine.i18n_config import I18nConfig
from pacframework.core.engine.resolution import ResolutionConfig
from pacframework.core.engine.window import WindowConfig


class PACGameConfig(BaseModel):
    """Top-level declarative configuration for Point & Click adventure game execution."""

    assets: AssetConfig = Field(description="Asset directories and file paths.")
    window: WindowConfig = Field(default_factory=WindowConfig, description="Window and display settings.")
    resolution: ResolutionConfig = Field(
        default_factory=ResolutionConfig, description="Virtual canvas resolution and filtering."
    )
    i18n: I18nConfig = Field(default_factory=I18nConfig, description="Internationalization and translation settings.")
    gameplay: GameplayConfig = Field(
        default_factory=GameplayConfig, description="Starting scene, initial items and gameplay parameters."
    )

    @model_validator(mode="before")
    @classmethod
    def _adapt_nested_or_flat_dict(cls, data: Any) -> Any:
        """Allow constructing from flat dictionary or nested dictionary."""
        if not isinstance(data, dict):
            return data

        # Check if structured
        if "assets" in data and isinstance(data["assets"], dict | AssetConfig):
            dict_data = dict(data)
        else:
            # If flat dictionary provided (backwards compatibility / convenience)
            assets_data = {
                "assets_dir": data.get("assets_dir"),
                "scenes_dir": data.get("scenes_dir"),
                "items_file": data.get("items_file"),
                "player_spritesheet": data.get("player_spritesheet"),
                "ink_story_file": data.get("ink_story_file"),
            }
            # Filter None
            assets_data = {k: v for k, v in assets_data.items() if v is not None}

            window_data = {
                "width": data.get("window_width", data.get("screen_width", 1280)),
                "height": data.get("window_height", data.get("screen_height", 720)),
                "title": data.get("screen_title", "Point & Click Adventure"),
                "fullscreen": data.get("fullscreen", False),
            }

            resolution_data = {
                "virtual_width": data.get("virtual_width", data.get("screen_width", 1280)),
                "virtual_height": data.get("virtual_height", data.get("screen_height", 720)),
                "pixel_perfect_filter": data.get("pixel_perfect_filter", True),
            }

            i18n_data = {
                "i18n_dir": data.get("i18n_dir"),
                "default_language": data.get("default_language", "en"),
                "fallback_language": data.get("fallback_language", "en"),
            }

            gameplay_data = {
                "starting_scene": data.get("starting_scene", "room_street"),
                "player_start_position": data.get("player_start_position", (160.0, 90.0)),
                "initial_items": data.get("initial_items", []),
                "fallback_use_item_payload": data.get("fallback_use_item_payload", "ink:fallback_use_item"),
            }

            dict_data = {
                "assets": assets_data,
                "window": window_data,
                "resolution": resolution_data,
                "i18n": i18n_data,
                "gameplay": gameplay_data,
            }

        # Resolve i18n_dir relative to assets_dir and apply conventions
        assets_entry = dict_data.get("assets")
        assets_dir: Path | None = None
        if isinstance(assets_entry, AssetConfig):
            assets_dir = assets_entry.assets_dir
        elif isinstance(assets_entry, dict) and "assets_dir" in assets_entry:
            assets_dir = Path(assets_entry["assets_dir"])

        i18n_entry = dict_data.get("i18n")
        if i18n_entry is None:
            i18n_entry = {}

        if isinstance(i18n_entry, dict) and assets_dir is not None:
            raw_i18n_dir = i18n_entry.get("i18n_dir")
            if raw_i18n_dir is not None:
                p = Path(raw_i18n_dir)
                resolved_i18n = p.resolve() if p.is_absolute() else (assets_dir / p).resolve()
                i18n_entry["i18n_dir"] = resolved_i18n
            else:
                # Convention check: data/i18n or i18n inside assets_dir
                if (assets_dir / "data" / "i18n").is_dir():
                    i18n_entry["i18n_dir"] = (assets_dir / "data" / "i18n").resolve()
                elif (assets_dir / "i18n").is_dir():
                    i18n_entry["i18n_dir"] = (assets_dir / "i18n").resolve()
            dict_data["i18n"] = i18n_entry
        elif isinstance(i18n_entry, I18nConfig) and assets_dir is not None:
            if i18n_entry.i18n_dir is not None and not i18n_entry.i18n_dir.is_absolute():
                i18n_entry.i18n_dir = (assets_dir / i18n_entry.i18n_dir).resolve()
            elif i18n_entry.i18n_dir is None:
                if (assets_dir / "data" / "i18n").is_dir():
                    i18n_entry.i18n_dir = (assets_dir / "data" / "i18n").resolve()
                elif (assets_dir / "i18n").is_dir():
                    i18n_entry.i18n_dir = (assets_dir / "i18n").resolve()

        return dict_data

    # Forwarding properties for clean, boilerplate-free access
    @property
    def assets_dir(self) -> Path:
        """Root directory for assets."""
        return self.assets.assets_dir

    @property
    def scenes_dir(self) -> Path:
        """Directory containing scene JSON definitions."""
        return self.assets.scenes_dir

    @property
    def items_file(self) -> Path:
        """JSON file with item database."""
        return self.assets.items_file

    @property
    def player_spritesheet(self) -> Path:
        """Spritesheet PNG for player entity."""
        return self.assets.player_spritesheet

    @property
    def ink_story_file(self) -> Path | None:
        """Optional compiled Ink story JSON file."""
        return self.assets.ink_story_file

    @property
    def i18n_dir(self) -> Path | None:
        """Directory with localization catalogues."""
        return self.i18n.i18n_dir

    @property
    def default_language(self) -> str:
        """Default UI language."""
        return self.i18n.default_language

    @property
    def window_width(self) -> int:
        """OS window width in pixels."""
        return self.window.width

    @property
    def window_height(self) -> int:
        """OS window height in pixels."""
        return self.window.height

    @property
    def screen_title(self) -> str:
        """Window title."""
        return self.window.title

    @property
    def fullscreen(self) -> bool:
        """Whether fullscreen is requested."""
        return self.window.fullscreen

    @property
    def virtual_width(self) -> int:
        """Virtual canvas width in pixels."""
        return self.resolution.virtual_width

    @property
    def virtual_height(self) -> int:
        """Virtual canvas height in pixels."""
        return self.resolution.virtual_height

    @property
    def pixel_perfect_filter(self) -> bool:
        """Whether pixel-perfect filtering is active."""
        return self.resolution.pixel_perfect_filter

    @property
    def screen_width(self) -> int:
        """Convenience alias for virtual_width."""
        return self.resolution.virtual_width

    @property
    def screen_height(self) -> int:
        """Convenience alias for virtual_height."""
        return self.resolution.virtual_height

    @property
    def starting_scene(self) -> str:
        """ID of starting scene."""
        return self.gameplay.starting_scene

    @property
    def player_start_position(self) -> tuple[float, float]:
        """Initial player position in world space."""
        return self.gameplay.player_start_position

    @property
    def initial_items(self) -> list[str]:
        """Initial inventory item identifiers."""
        return self.gameplay.initial_items

    @property
    def fallback_use_item_payload(self) -> str:
        """Fallback action payload for invalid item uses."""
        return self.gameplay.fallback_use_item_payload

    def get_window_config(self) -> WindowConfig:
        """Extract WindowConfig subset."""
        return self.window

    def get_resolution_config(self) -> ResolutionConfig:
        """Extract ResolutionConfig subset."""
        return self.resolution

    @classmethod
    def from_dict(cls, data: dict[str, Any], base_dir: Path | None = None) -> "PACGameConfig":
        """Construct PACGameConfig from dictionary with optional base directory for relative assets_dir."""
        raw_dict = dict(data)
        if base_dir is not None:
            if "assets" in raw_dict and isinstance(raw_dict["assets"], dict):
                assets_entry = dict(raw_dict["assets"])
                if "assets_dir" in assets_entry:
                    p = Path(assets_entry["assets_dir"])
                    if not p.is_absolute():
                        assets_entry["assets_dir"] = str((base_dir / p).resolve())
                raw_dict["assets"] = assets_entry
            elif "assets_dir" in raw_dict:
                p = Path(raw_dict["assets_dir"])
                if not p.is_absolute():
                    raw_dict["assets_dir"] = str((base_dir / p).resolve())

        return cls.model_validate(raw_dict)

    @classmethod
    def from_json(cls, path: Path | str, base_dir: Path | None = None) -> "PACGameConfig":
        """Load PACGameConfig from a JSON file."""
        config_path = Path(path).resolve()
        if not config_path.is_file():
            msg = f"Configuration file not found: {config_path}"
            raise FileNotFoundError(msg)

        effective_base_dir = base_dir or config_path.parent
        with open(config_path, encoding="utf-8") as f:
            data = json.load(f)

        return cls.from_dict(data, base_dir=effective_base_dir)
