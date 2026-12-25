"""Data models for scene designer preview configuration."""

from typing import Any

from pydantic import BaseModel, Field


class PreviewConfigModel(BaseModel):
    """Configuration profile for launching a subprocess scene preview."""

    scene_id: str = Field(description="Target scene identifier to preview.")
    scene_file_path: str | None = Field(
        default=None,
        description="Optional absolute or project-relative path to scene file.",
    )
    scene_bundle_dir: str | None = Field(
        default=None,
        description="Optional absolute path to the owning Scene Bundle directory for staged preview resolution.",
    )
    entrance_id: str | None = Field(
        default=None,
        description="Optional entrance ID to spawn player at.",
    )
    spawn_position: tuple[float, float] | None = Field(
        default=None,
        description="Optional custom spawn position (x, y) overriding entrance.",
    )
    player_facing: str = Field(
        default="down",
        description="Initial player facing direction (e.g. 'down', 'up', 'left', 'right').",
    )
    inventory: list[str] = Field(
        default_factory=list,
        description="List of item IDs to place into player inventory upon launch.",
    )
    narrative_variables: dict[str, Any] = Field(
        default_factory=dict,
        description="Key-value mapping of story variables injected into narrative runner.",
    )
    isolate_scene: bool = Field(
        default=True,
        description="Whether to suppress scene change transitions during preview.",
    )
    disable_menu: bool = Field(
        default=True,
        description="Whether to disable in-game menu chrome and modals during preview.",
    )
    initial_cutscene_override: str | None = Field(
        default=None,
        description="Optional cutscene ID to trigger immediately upon preview launch.",
    )
