"""Asset path configuration model with automatic relative resolution and default paths."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator


def _resolve_candidate_file(*, base_path: Path, candidates: list[Path], fallback: Path) -> Path:
    for candidate in candidates:
        candidate_path = (base_path / candidate).resolve()
        if candidate_path.is_file():
            return candidate_path
    return (base_path / fallback).resolve()


class AssetConfig(BaseModel):
    """Configuration for game asset directories and key asset files."""

    assets_dir: Path = Field(description="Root directory for all game assets.")
    scenes_dir: Path = Field(
        default_factory=lambda: Path("data") / "scenes",
        description="Directory containing scene JSON files.",
    )
    items_file: Path = Field(
        default_factory=lambda: Path("data") / "items.json",
        description="JSON file containing item definitions.",
    )
    player_spritesheet: Path = Field(
        default_factory=lambda: Path("sprites") / "player" / "player_sheet.png",
        description="Main player spritesheet PNG.",
    )
    ink_story_file: Path | None = Field(
        default=None,
        description="Compiled Ink story JSON file (defaults to story/main_story.json if present).",
    )

    @model_validator(mode="before")
    @classmethod
    def _resolve_paths(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Resolve all paths relative to assets_dir and apply standard conventions.

        Raises:
            ValueError: If 'assets_dir' is missing in the data dict.
        """
        if not isinstance(data, dict):
            return data

        assets_dir_raw = data.get("assets_dir")
        if assets_dir_raw is None:
            msg = "'assets_dir' is required in AssetConfig."
            raise ValueError(msg)

        assets_path = Path(assets_dir_raw)

        def resolve(*, val: Any, default_relative: Path | None = None) -> Path | None:
            if val is not None:
                p = Path(val)
                return p if p.is_absolute() else (assets_path / p).resolve()
            if default_relative is not None:
                return (assets_path / default_relative).resolve()
            return None

        # Resolve scenes_dir
        scenes_val = data.get("scenes_dir")
        if scenes_val is None:
            resolved_scenes = (
                (assets_path / "scenes").resolve()
                if (assets_path / "scenes").is_dir()
                else (assets_path / "data" / "scenes").resolve()
            )
        else:
            resolved_scenes = resolve(val=scenes_val)

        # Resolve items_file
        items_val = data.get("items_file")
        if items_val is None:
            resolved_items = _resolve_candidate_file(
                base_path=assets_path,
                candidates=[
                    Path("items.yaml"),
                    Path("items.yml"),
                    Path("items.json"),
                    Path("data") / "items.yaml",
                    Path("data") / "items.yml",
                    Path("data") / "items.json",
                ],
                fallback=Path("data") / "items.json",
            )
        else:
            resolved_items = resolve(val=items_val)

        # Resolve player_spritesheet and story
        spritesheet_val = data.get("player_spritesheet")
        resolved_spritesheet = resolve(val=spritesheet_val, default_relative=Path("sprites/player/player_sheet.png"))

        story_val = data.get("ink_story_file")
        if story_val is None:
            candidate = (assets_path / "story" / "main_story.json").resolve()
            resolved_story = candidate if candidate.is_file() else None
        else:
            resolved_story = resolve(val=story_val)

        return {
            **data,
            "assets_dir": assets_path.resolve(),
            "scenes_dir": resolved_scenes,
            "items_file": resolved_items,
            "player_spritesheet": resolved_spritesheet,
            "ink_story_file": resolved_story,
        }
