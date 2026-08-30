"""Gameplay rules and initial state configuration model."""

from pydantic import BaseModel, Field


class GameplayConfig(BaseModel):
    """Configuration for starting scene, player initial position and items."""

    starting_scene: str = Field(default="room_street", description="ID of the starting scene.")
    player_start_position: tuple[float, float] = Field(
        default=(160.0, 90.0), description="Initial spawn coordinates (x, y) for player."
    )
    initial_items: list[str] = Field(default_factory=list, description="Item IDs added to player inventory at start.")
    fallback_use_item_payload: str = Field(
        default="ink:fallback_use_item", description="Fallback narrative payload for unmatched item interactions."
    )
