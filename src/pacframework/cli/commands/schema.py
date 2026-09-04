"""CLI command group and commands for schema generation and export."""

import json
from pathlib import Path
from typing import Any

import click
from pydantic import BaseModel

from pacframework.core.assets.models import AssetCatalogModel
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.i18n.models import I18nManifest
from pacframework.core.inventory.models import InventoryDatabaseModel
from pacframework.core.scene.models import SceneModel
from pacframework.rendering.animation.models import SpriteManifestModel

SCHEMA_REGISTRY: dict[str, tuple[type[BaseModel], str, str]] = {
    "scene": (SceneModel, "scene.schema.json", "Point & Click Scene Definition"),
    "game_config": (PACGameConfig, "game_config.schema.json", "Point & Click Engine Game Configuration"),
    "inventory": (InventoryDatabaseModel, "inventory.schema.json", "Point & Click Item Database"),
    "sprite": (SpriteManifestModel, "sprite.schema.json", "Sprite-Sheet Manifest"),
    "i18n": (I18nManifest, "i18n.schema.json", "Point & Click Localization Manifest"),
    "asset": (AssetCatalogModel, "asset.schema.json", "Point & Click Asset Catalog"),
}


CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(
    name="schema",
    context_settings=CONTEXT_SETTINGS,
    help="Manage and export JSON schemas generated from Pydantic models.",
)
def schema_group() -> None:
    """Schema sub-commands."""


@schema_group.command(name="export", help="Export JSON schemas for data definitions to a directory.")
@click.option(
    "-o",
    "--out-dir",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
    default=Path("data/schemas"),
    help="Target directory to write JSON schema files (default: data/schemas).",
)
@click.option(
    "-s",
    "--schema",
    "schema_name",
    type=click.Choice(sorted(list(SCHEMA_REGISTRY.keys())), case_sensitive=False),
    default=None,
    help="Optional specific schema to export. If omitted, all schemas are exported.",
)
def export_cmd(*, out_dir: Path, schema_name: str | None) -> None:
    """Export Pydantic models as standard JSON Schemas."""
    out_dir.mkdir(parents=True, exist_ok=True)

    targets: dict[str, tuple[type[BaseModel], str, str]] = {}
    if schema_name is not None:
        key = schema_name.lower()
        if key in SCHEMA_REGISTRY:
            targets[key] = SCHEMA_REGISTRY[key]
    else:
        targets = SCHEMA_REGISTRY

    exported_files: list[Path] = []
    for name, (model_cls, filename, title) in targets.items():
        schema_dict: dict[str, Any] = model_cls.model_json_schema()
        # Ensure canonical schema metadata
        schema_dict["$schema"] = "http://json-schema.org/draft-07/schema#"
        schema_dict["$id"] = filename
        if "title" not in schema_dict or not schema_dict["title"]:
            schema_dict["title"] = title

        target_file = out_dir / filename
        target_file.write_text(json.dumps(schema_dict, indent=2) + "\n", encoding="utf-8")
        exported_files.append(target_file)
        click.echo(f"Exported schema '{name}' -> {target_file}")

    click.echo(f"Successfully exported {len(exported_files)} schema(s) to '{out_dir}'.")


__all__ = ["SCHEMA_REGISTRY", "export_cmd", "schema_group"]
