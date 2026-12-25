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
    shared_dir: Path = Field(
        default_factory=lambda: Path("shared"),
        description="Directory containing cross-scene Shared Core assets.",
    )
    scenes_dir: Path = Field(
        default_factory=lambda: Path("scenes"),
        description="Directory containing Scene Bundles.",
    )
    items_file: Path = Field(
        default_factory=lambda: Path("shared") / "inventory" / "items.yaml",
        description="YAML or JSON file containing item definitions.",
    )
    player_sprite: Path = Field(
        default_factory=lambda: Path("shared") / "sprites" / "player" / "player.yaml",
        description="Main player sprite manifest YAML or JSON.",
    )
    ink_story_file: Path | None = Field(
        default=None,
        description="Compiled Ink story JSON file (defaults to shared/story/main_story.json if present).",
    )

    @model_validator(mode="before")
    @classmethod
    def _resolve_paths(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Resolve all paths relative to assets_dir and apply Scene-Bundle + Shared-Core conventions.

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

        # Resolve shared_dir and scenes_dir
        resolved_shared = resolve(val=data.get("shared_dir"), default_relative=Path("shared"))
        resolved_scenes = resolve(val=data.get("scenes_dir"), default_relative=Path("scenes"))

        # Resolve items_file
        items_val = data.get("items_file")
        if items_val is None:
            resolved_items = _resolve_candidate_file(
                base_path=assets_path,
                candidates=[
                    Path("shared") / "inventory" / "items.yaml",
                    Path("shared") / "inventory" / "items.yml",
                    Path("shared") / "inventory" / "items.json",
                ],
                fallback=Path("shared") / "inventory" / "items.yaml",
            )
        else:
            resolved_items = resolve(val=items_val)

        # Resolve player_sprite and story
        sprite_val = data.get("player_sprite") or data.get("player_spritesheet")
        resolved_sprite = resolve(
            val=sprite_val,
            default_relative=Path("shared") / "sprites" / "player" / "player.yaml",
        )

        story_val = data.get("ink_story_file")
        if story_val is None:
            candidate = (assets_path / "shared" / "story" / "main_story.json").resolve()
            resolved_story = candidate if candidate.is_file() else None
        else:
            resolved_story = resolve(val=story_val)

        return {
            **data,
            "assets_dir": assets_path.resolve(),
            "shared_dir": resolved_shared,
            "scenes_dir": resolved_scenes,
            "items_file": resolved_items,
            "player_sprite": resolved_sprite,
            "ink_story_file": resolved_story,
        }
