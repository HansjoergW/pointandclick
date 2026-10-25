"""Top-level game configuration model compositing modular sub-configurations."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.audio_config import AudioConfig
from pacframework.core.engine.controls_config import ControlsConfig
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
    audio: AudioConfig = Field(default_factory=AudioConfig, description="Audio mixer bus volumes and settings.")
    gameplay: GameplayConfig = Field(
        default_factory=GameplayConfig, description="Starting scene, initial items and gameplay parameters."
    )
    controls: ControlsConfig = Field(
        default_factory=ControlsConfig, description="Input controls and shortcut keybindings."
    )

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
    def player_sprite(self) -> Path:
        """Sprite manifest YAML or JSON for player entity."""
        return self.assets.player_sprite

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
    def starting_scene(self) -> str:
        """ID of starting scene."""
        return self.gameplay.starting_scene

    @property
    def player_start_position(self) -> tuple[float, float]:
        """Initial spawn coordinates for player."""
        return self.gameplay.player_start_position

    @property
    def save_directory(self) -> Path:
        """Directory for storing savegame files."""
        return Path(self.gameplay.save_directory)

    @property
    def max_slots(self) -> int:
        """Maximum number of save slots."""
        return self.gameplay.max_slots

    @property
    def initial_items(self) -> list[str]:
        """Initial inventory item identifiers."""
        return self.gameplay.initial_items

    @property
    def fallback_use_item_payload(self) -> str:
        """Fallback action payload for invalid item uses."""
        return self.gameplay.fallback_use_item_payload

    def resolve_asset_path(self, *, path_str: str) -> Path:
        """Resolve a relative or absolute asset path against the configured root assets directory.

        Args:
            path_str: String path to an asset (absolute, relative to assets_dir, or containing assets_dir prefix).

        Returns:
            Resolved absolute or assets_dir-relative Path.
        """
        p = Path(path_str)
        if p.is_absolute():
            return p
        root_name = self.assets_dir.name
        if p.parts and p.parts[0] == root_name:
            candidate = self.assets_dir.parent / p
            if candidate.exists():
                return candidate
        return self.assets_dir / p

    def get_window_config(self) -> WindowConfig:
        """Extract WindowConfig subset.

        Returns:
            The WindowConfig instance.
        """
        return self.window

    def get_resolution_config(self) -> ResolutionConfig:
        """Extract ResolutionConfig subset.

        Returns:
            The ResolutionConfig instance.
        """
        return self.resolution

    @classmethod
    def from_dict(cls, *, data: dict[str, Any], base_dir: Path | None = None) -> "PACGameConfig":
        """Construct PACGameConfig from dictionary with optional base directory for relative assets_dir.

        Args:
            data: Dictionary containing configuration sections (assets, window, gameplay, resolution, i18n).
            base_dir: Optional base directory to resolve relative paths against.

        Returns:
            The loaded and validated PACGameConfig instance.
        """
        raw_dict = dict(data)
        effective_assets_dir: Path | None = None

        if "assets" in raw_dict and isinstance(raw_dict["assets"], dict):
            assets_entry = dict(raw_dict["assets"])
            if "assets_dir" in assets_entry:
                p = Path(assets_entry["assets_dir"])
                if not p.is_absolute() and base_dir is not None:
                    p = (base_dir / p).resolve()
                assets_entry["assets_dir"] = str(p)
                effective_assets_dir = p
            raw_dict["assets"] = assets_entry

        if "i18n" in raw_dict and isinstance(raw_dict["i18n"], dict):
            i18n_entry = dict(raw_dict["i18n"])
            if "i18n_dir" in i18n_entry and i18n_entry["i18n_dir"] is not None:
                p = Path(i18n_entry["i18n_dir"])
                if not p.is_absolute():
                    # Resolve relative to assets_dir if available, else base_dir
                    if effective_assets_dir is not None:
                        p = (effective_assets_dir / p).resolve()
                    elif base_dir is not None:
                        p = (base_dir / p).resolve()
                i18n_entry["i18n_dir"] = str(p)
            raw_dict["i18n"] = i18n_entry

        return cls.model_validate(raw_dict)

    @classmethod
    def from_file(cls, *, path: Path | str, base_dir: Path | None = None) -> "PACGameConfig":
        """Load PACGameConfig from a YAML or JSON configuration file.

        Args:
            path: Path to the configuration file (.json, .yaml, .yml).
            base_dir: Optional base directory to resolve relative paths against.

        Returns:
            The loaded and validated PACGameConfig instance.

        Raises:
            FileNotFoundError: If the configuration file does not exist.
        """
        from pacframework.core.json.loader import load_data_file

        config_path = Path(path).resolve()
        data = load_data_file(path=config_path)
        effective_base_dir = base_dir or config_path.parent

        return cls.from_dict(data=data, base_dir=effective_base_dir)

    @classmethod
    def find_config_in_project(cls, *, project_root: Path) -> Path:
        """Locate the canonical game configuration file in a project directory.

        Args:
            project_root: Root directory of the game project.

        Returns:
            Resolved Path to game_config.yaml or game_config.json.

        Raises:
            FileNotFoundError: If no configuration file can be found.
        """
        for rel_candidate in [
            Path("assets") / "config" / "game_config.yaml",
            Path("assets") / "config" / "game_config.json",
            Path("config") / "game_config.yaml",
            Path("config") / "game_config.json",
        ]:
            candidate = project_root / rel_candidate
            if candidate.is_file():
                return candidate
        msg = f"No game_config.(yaml|json) found under project root: {project_root}"
        raise FileNotFoundError(msg)
