"""Savegame data models — Strictly typed representations of save state and metadata."""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class SaveMetadataModel(BaseModel):
    """Header and display metadata for a saved game state."""

    slot_id: str = Field(description="Unique identifier for the save slot (e.g. 'slot_01', 'quicksave').")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="UTC timestamp when the savegame was created or updated.",
    )
    playtime_seconds: float = Field(default=0.0, description="Total elapsed playtime in seconds.")
    scene_title: str = Field(default="", description="Human-readable title or key of the current scene.")
    scene_id: str = Field(description="Identifier of the current scene.")
    thumbnail_file: str | None = Field(default=None, description="Filename of the companion screenshot thumbnail.")


class SaveGameDataModel(BaseModel):
    """Complete serialized game state payload."""

    metadata: SaveMetadataModel = Field(description="Display and indexing metadata.")
    scene_id: str = Field(description="Identifier of the active scene.")
    player_position: tuple[float, float] = Field(description="Player world coordinates (x, y).")
    player_facing: str | float = Field(default="down", description="Player direction or facing angle.")
    inventory: list[str] = Field(default_factory=list, description="List of currently held item identifiers.")
    ink_state: str | dict[str, Any] = Field(description="Serialized Ink narrative state (JSON string or dict).")
    custom_data: dict[str, Any] = Field(
        default_factory=dict, description="Arbitrary custom key-value pairs for game-specific logic."
    )


# Type aliases for clean public API
SaveMetadata = SaveMetadataModel
SaveGameData = SaveGameDataModel
