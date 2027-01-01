"""Top-level game configuration model compositing modular sub-configurations."""

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.cursor_config import CursorConfig


class ResolutionConfig(BaseModel):
    """Configuration for virtual game resolution and scaling."""

    virtual_width: int = Field(default=1280, ge=1, description="Target virtual resolution width in pixels.")
    virtual_height: int = Field(default=720, ge=1, description="Target virtual resolution height in pixels.")
    pixel_perfect_filter: bool = Field(default=True, description="Whether to apply pixel-perfect texture filtering.")


class WindowConfig(BaseModel):
    """Configuration for application window settings."""

    width: int = Field(default=1280, ge=1, description="Initial window width in pixels.")
    height: int = Field(default=720, ge=1, description="Initial window height in pixels.")
    title: str = Field(default="Point & Click Adventure", description="Window title.")
    fullscreen: bool = Field(default=False, description="Whether to start in fullscreen mode.")


class ControlsConfig(BaseModel):
    """Declarative keybinding configuration mapping logical action IDs to key strings."""

    keybindings: dict[str, str] = Field(
        default_factory=lambda: {
            "quick_save": "F5",
            "quick_load": "F9",
            "toggle_debug": "F3",
            "toggle_fullscreen": "F11",
            "toggle_pause": "P",
        },
        description="Map of logical action IDs to key names or combinations (e.g., 'F5', 'CTRL+S').",
    )


class GameplayConfig(BaseModel):
    """Configuration for starting scene, player initial position, items, and savegame settings."""

    starting_scene: str = Field(default="intro_scene", description="ID of the starting scene.")
    player_start_position: tuple[float, float] = Field(
        default=(160.0, 90.0), description="Initial spawn coordinates (x, y) for player."
    )
    initial_items: list[str] = Field(default_factory=list, description="Item IDs added to player inventory at start.")
    fallback_use_item_payload: str = Field(
        default="ink:fallback_use_item", description="Fallback narrative payload for unmatched item interactions."
    )
    fallback_combine_item_payload: str | None = Field(
        default=None,
        description=(
            "Optional fallback narrative payload for unmatched item-on-item combinations "
            "(falls back to fallback_use_item_payload when None)."
        ),
    )
    interaction_mode: Literal["single_click", "two_button"] = Field(
        default="two_button",
        description="Pointer interaction mode: 'two_button' (LMB primary, RMB look/deselect) or 'single_click'.",
    )
    walk_to_on_look: bool = Field(
        default=False,
        description="Whether right-click 'look' interactions walk to the hotspot's walk_to waypoint before firing.",
    )
    fallback_look_payload: str | None = Field(
        default=None,
        description="Optional fallback action payload when examining a hotspot or item without a 'look' action.",
    )
    save_directory: str = Field(default="saves", description="Directory path for storing savegame files.")
    max_slots: int = Field(default=10, description="Maximum number of player savegame slots.")
    allow_scene_transitions: bool = Field(
        default=True, description="Whether runtime scene transitions between rooms are permitted."
    )
    allow_menu: bool = Field(
        default=True, description="Whether the top menu bar and pause/save/load menu modals are enabled."
    )
    scene_file_override: Path | None = Field(
        default=None, description="Optional explicit scene file path overriding initial scene lookup."
    )
    scene_bundle_dir: Path | None = Field(
        default=None,
        description="Optional explicit Scene Bundle directory for staged scene_file_override resolution.",
    )


class I18nConfig(BaseModel):
    """Configuration for internationalization and localization."""

    i18n_dir: Path | None = Field(default=None, description="Directory containing translation manifests.")
    default_language: str = Field(default="en", description="Default ISO 639-1 language code.")
    fallback_language: str = Field(default="en", description="Fallback language code if key is missing.")

    @model_validator(mode="before")
    @classmethod
    def _resolve_paths(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Resolve path to absolute if given as relative or string."""
        if not isinstance(data, dict):
            return data

        raw_i18n = data.get("i18n_dir")
        if raw_i18n is not None:
            p = Path(raw_i18n)
            data["i18n_dir"] = p.resolve()
        return data


class AudioConfig(BaseModel):
    """Audio bus settings and volume levels."""

    master_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Master volume multiplier.")
    music_volume: float = Field(default=0.8, ge=0.0, le=1.0, description="Music bus volume multiplier.")
    ambience_volume: float = Field(default=0.7, ge=0.0, le=1.0, description="Ambience bus volume multiplier.")
    sfx_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="SFX bus volume multiplier.")
    ui_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="UI bus volume multiplier.")
    voice_volume: float = Field(default=1.0, ge=0.0, le=1.0, description="Voice bus volume multiplier.")
    ui_click_sound: str | None = Field(default=None, description="Optional relative path to default UI click sound.")
    puzzle_solved_sound: str | None = Field(
        default=None, description="Optional relative path to victory / puzzle solved jingle."
    )
    action_failed_sound: str | None = Field(
        default=None, description="Optional relative path to failure / cannot do jingle."
    )
    preload_sounds: list[str] = Field(
        default_factory=list, description="List of relative sound paths to preload on startup."
    )
    mute: bool = Field(default=False, description="Global master mute toggle.")


class MainMenuConfig(BaseModel):
    """Configuration for the default startup main menu view."""

    enabled: bool = Field(default=True, description="Whether the startup main menu is enabled.")
    title: str | None = Field(
        default=None, description="Optional title text override displayed on the main menu (defaults to window.title)."
    )
    background_image: str | None = Field(
        default=None, description="Optional relative path under assets_dir for the main menu background image."
    )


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
    main_menu: MainMenuConfig = Field(default_factory=MainMenuConfig, description="Startup main menu configuration.")
    cursor: CursorConfig = Field(
        default_factory=CursorConfig, description="Context-aware hover cursor and world tooltip configuration."
    )

    @model_validator(mode="after")
    def _apply_default_i18n_dir(self) -> "PACGameConfig":
        """Default i18n_dir to <shared_dir>/i18n when omitted and a manifest exists there."""
        if self.i18n.i18n_dir is None:
            candidate_dir = (self.assets.shared_dir / "i18n").resolve()
            if any((candidate_dir / f"i18n_manifest.{ext}").is_file() for ext in ("yaml", "yml", "json")):
                self.i18n.i18n_dir = candidate_dir
        return self

    # Forwarding properties for clean, boilerplate-free access
    @property
    def assets_dir(self) -> Path:
        """Root directory for assets."""
        return self.assets.assets_dir

    @property
    def shared_dir(self) -> Path:
        """Directory containing cross-scene Shared Core assets."""
        return self.assets.shared_dir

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

    @property
    def fallback_combine_item_payload(self) -> str | None:
        """Optional fallback action payload for unmatched item-on-item combinations."""
        return self.gameplay.fallback_combine_item_payload

    @property
    def fallback_look_payload(self) -> str | None:
        """Optional fallback action payload when examining a hotspot or item without a look action."""
        return self.gameplay.fallback_look_payload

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

    def resolve_scene_asset_path(
        self,
        *,
        asset_path: str | Path,
        scene_bundle_dir: Path | None = None,
    ) -> Path:
        """Resolve a scene-declared asset path using Scene-Local-First semantics.

        Checks `<scene_bundle_dir>/<asset_path>` first (unless prefixed with `shared/`),
        then falls back to `<assets_dir>/<asset_path>`. Rejects relative paths that
        escape `assets_dir` via `..`.

        Args:
            asset_path: Relative or absolute asset path declared inside a scene.
            scene_bundle_dir: Optional owning Scene Bundle directory.

        Returns:
            Resolved Path to the target asset.

        Raises:
            ValueError: If a relative path escapes `assets_dir` via `..` traversal.
        """
        p = Path(asset_path)
        if p.is_absolute():
            return p

        assets_root = self.assets_dir.resolve()
        is_shared_prefixed = bool(p.parts) and p.parts[0] == "shared"

        def _within_assets(*, candidate: Path) -> bool:
            return candidate == assets_root or assets_root in candidate.parents

        if not is_shared_prefixed and scene_bundle_dir is not None:
            bundle_root = Path(scene_bundle_dir).resolve()
            local_candidate = (bundle_root / p).resolve()
            if ".." in p.parts and not _within_assets(candidate=local_candidate):
                msg = f"Asset path '{asset_path}' escapes assets_dir '{assets_root}'."
                raise ValueError(msg)
            if local_candidate.exists():
                return local_candidate

        root_name = assets_root.name
        if p.parts and p.parts[0] == root_name:
            prefixed = (assets_root.parent / p).resolve()
            if not _within_assets(candidate=prefixed):
                msg = f"Asset path '{asset_path}' escapes assets_dir '{assets_root}'."
                raise ValueError(msg)
            if prefixed.exists():
                return prefixed

        fallback = (assets_root / p).resolve()
        if not _within_assets(candidate=fallback):
            msg = f"Asset path '{asset_path}' escapes assets_dir '{assets_root}'."
            raise ValueError(msg)
        return fallback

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
