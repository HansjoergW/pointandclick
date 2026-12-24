"""Data models for pacdesigner workspace configuration and per-scene editor state."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class WindowStateModel:
    """Window geometry, maximized state, and splitter positions."""

    is_maximized: bool = False
    geometry_b64: str = ""
    splitter_sizes: list[int] = field(default_factory=lambda: [250, 800, 300])

    def to_dict(self) -> dict[str, Any]:
        """Serialize window state model to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, *, data: dict[str, Any]) -> "WindowStateModel":
        """Deserialize window state model from dictionary."""
        return cls(
            is_maximized=bool(data.get("is_maximized")),
            geometry_b64=str(data.get("geometry_b64", "")),
            splitter_sizes=list(data.get("splitter_sizes", [250, 800, 300])),
        )


@dataclass(slots=True)
class PaneVisibilityModel:
    """Visibility settings for major application panes."""

    hierarchy_visible: bool = True
    inspector_visible: bool = True
    game_pane_visible: bool = True
    guide_pane_visible: bool = True
    edit_pane_visible: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Serialize pane visibility model to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, *, data: dict[str, Any]) -> "PaneVisibilityModel":
        """Deserialize pane visibility model from dictionary."""
        return cls(
            hierarchy_visible=bool(data.get("hierarchy_visible", True)),
            inspector_visible=bool(data.get("inspector_visible", True)),
            game_pane_visible=bool(data.get("game_pane_visible", True)),
            guide_pane_visible=bool(data.get("guide_pane_visible", True)),
            edit_pane_visible=bool(data.get("edit_pane_visible", True)),
        )


@dataclass(slots=True)
class WorkspaceConfigModel:
    """Root configuration for a .pac workspace."""

    version: int = 1
    last_opened_scene: str | None = None
    recent_scenes: list[str] = field(default_factory=list)
    window: WindowStateModel = field(default_factory=WindowStateModel)
    panes: PaneVisibilityModel = field(default_factory=PaneVisibilityModel)
    lpc_spritesheets_dir: str = "localtools/lpc-spritesheets/"

    def to_dict(self) -> dict[str, Any]:
        """Serialize workspace config to dictionary."""
        return {
            "version": self.version,
            "last_opened_scene": self.last_opened_scene,
            "recent_scenes": list(self.recent_scenes),
            "window": self.window.to_dict(),
            "panes": self.panes.to_dict(),
            "lpc_spritesheets_dir": self.lpc_spritesheets_dir,
        }

    @classmethod
    def from_dict(cls, *, data: dict[str, Any]) -> "WorkspaceConfigModel":
        """Deserialize workspace config from dictionary."""
        window_data = data.get("window", {})
        panes_data = data.get("panes", {})
        return cls(
            version=int(data.get("version", 1)),
            last_opened_scene=data.get("last_opened_scene"),
            recent_scenes=list(data.get("recent_scenes", [])),
            window=WindowStateModel.from_dict(data=window_data if isinstance(window_data, dict) else {}),
            panes=PaneVisibilityModel.from_dict(data=panes_data if isinstance(panes_data, dict) else {}),
            lpc_spritesheets_dir=str(data.get("lpc_spritesheets_dir", "localtools/lpc-spritesheets/")),
        )


@dataclass(slots=True)
class CameraConfigModel:
    """Scene canvas camera viewport settings."""

    center_x: float = 0.0
    center_y: float = 0.0
    zoom: float = 1.0
    camera_x: float = 0.0
    camera_y: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize camera config to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, *, data: dict[str, Any]) -> "CameraConfigModel":
        """Deserialize camera config from dictionary."""
        return cls(
            center_x=float(data.get("center_x", 0.0)),
            center_y=float(data.get("center_y", 0.0)),
            zoom=float(data.get("zoom", 1.0)),
            camera_x=float(data.get("camera_x", 0.0)),
            camera_y=float(data.get("camera_y", 0.0)),
        )


@dataclass(slots=True)
class GuidesConfigModel:
    """Guide layers and grid configuration for a scene."""

    background_visible: bool = True
    foreground_visible: bool = False
    walkbox_visible: bool = True
    hotspots_visible: bool = True
    drawings_visible: bool = True
    perspective_lines_visible: bool = True
    exits_visible: bool = True
    grid_visible: bool = False
    grid_spacing: int = 32
    snap_to_grid: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Serialize guides config to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, *, data: dict[str, Any]) -> "GuidesConfigModel":
        """Deserialize guides config from dictionary."""
        return cls(
            background_visible=bool(data.get("background_visible", True)),
            foreground_visible=bool(data.get("foreground_visible")),
            walkbox_visible=bool(data.get("walkbox_visible", True)),
            hotspots_visible=bool(data.get("hotspots_visible", True)),
            drawings_visible=bool(data.get("drawings_visible", True)),
            perspective_lines_visible=bool(data.get("perspective_lines_visible", True)),
            exits_visible=bool(data.get("exits_visible", True)),
            grid_visible=bool(data.get("grid_visible")),
            grid_spacing=int(data.get("grid_spacing", 32)),
            snap_to_grid=bool(data.get("snap_to_grid")),
        )


@dataclass(slots=True)
class SceneEditorConfigModel:
    """Per-scene editor session configuration."""

    scene_id: str
    version: int = 1
    camera: CameraConfigModel = field(default_factory=CameraConfigModel)
    guides: GuidesConfigModel = field(default_factory=GuidesConfigModel)
    preview_config: dict[str, Any] | None = None
    hidden_game_entities: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize scene editor config to dictionary."""
        data: dict[str, Any] = {
            "version": self.version,
            "scene_id": self.scene_id,
            "camera": self.camera.to_dict(),
            "guides": self.guides.to_dict(),
        }
        if self.preview_config is not None:
            data["preview_config"] = self.preview_config
        if self.hidden_game_entities:
            data["hidden_game_entities"] = list(self.hidden_game_entities)
        return data

    @classmethod
    def from_dict(cls, *, data: dict[str, Any], scene_id: str) -> "SceneEditorConfigModel":
        """Deserialize scene editor config from dictionary."""
        cam_data = data.get("camera", {})
        guides_data = data.get("guides", {})
        raw_preview = data.get("preview_config")
        raw_hidden = data.get("hidden_game_entities")
        hidden_ids = [str(item) for item in raw_hidden] if isinstance(raw_hidden, list) else []
        return cls(
            scene_id=scene_id,
            version=int(data.get("version", 1)),
            camera=CameraConfigModel.from_dict(data=cam_data if isinstance(cam_data, dict) else {}),
            guides=GuidesConfigModel.from_dict(data=guides_data if isinstance(guides_data, dict) else {}),
            preview_config=dict(raw_preview) if isinstance(raw_preview, dict) else None,
            hidden_game_entities=hidden_ids,
        )
