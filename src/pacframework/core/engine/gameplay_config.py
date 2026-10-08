"""Gameplay rules and initial state configuration model."""

from pydantic import BaseModel, Field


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
    save_directory: str = Field(default="saves", description="Directory path for storing savegame files.")
    max_slots: int = Field(default=10, description="Maximum number of player savegame slots.")
    allow_scene_transitions: bool = Field(
        default=True, description="Whether runtime scene transitions between rooms are permitted."
    )
