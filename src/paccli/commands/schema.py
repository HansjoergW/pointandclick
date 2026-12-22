import json
from pathlib import Path
from typing import Any

import click
import yaml
from pydantic import BaseModel

from pacframework.core.assets.models import AssetCatalogModel
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.i18n.models import I18nManifest
from pacframework.core.inventory.models import InventoryDatabaseModel
from pacframework.core.scene.models import SceneModel
from pacframework.rendering.animation.models import SpriteManifestModel
from pacframework.rendering.object_sheet import ObjectSheetManifestModel

SCHEMA_REGISTRY: dict[str, tuple[type[BaseModel], str, str]] = {
    "scene": (SceneModel, "scene.schema", "Point & Click Scene Definition"),
    "game_config": (PACGameConfig, "game_config.schema", "Point & Click Engine Game Configuration"),
    "inventory": (InventoryDatabaseModel, "inventory.schema", "Point & Click Item Database"),
    "sprite": (SpriteManifestModel, "sprite.schema", "Sprite-Sheet Manifest"),
    "object_sheet": (ObjectSheetManifestModel, "object_sheet.schema", "Object-Sheet Manifest"),
    "i18n": (I18nManifest, "i18n.schema", "Point & Click Localization Manifest"),
    "asset": (AssetCatalogModel, "asset.schema", "Point & Click Asset Catalog"),
}


CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(
    name="schema",
    context_settings=CONTEXT_SETTINGS,
    help="Manage and export JSON and YAML schemas generated from Pydantic models.",
)
def schema_group() -> None:
    """Command group for managing and exporting JSON/YAML validation schemas."""


@schema_group.command(name="export", help="Export schemas for data definitions to a directory.")
@click.option(
    "-o",
    "--out-dir",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
    default=Path("data/schemas"),
    help="Target directory to write schema files (default: data/schemas).",
)
@click.option(
    "-s",
    "--schema",
    "schema_name",
    type=click.Choice(sorted(list(SCHEMA_REGISTRY.keys())), case_sensitive=False),
    default=None,
    help="Optional specific schema to export. If omitted, all schemas are exported.",
)
@click.option(
    "-f",
    "--format",
    "schema_format",
    type=click.Choice(["json", "yaml"], case_sensitive=False),
    default="json",
    help="Output format: json or yaml (default: json).",
)
def export_cmd(*, out_dir: Path, schema_name: str | None, schema_format: str = "json") -> None:
    """Export Pydantic models as standard JSON or YAML Schemas.

    Args:
        out_dir: Output directory where schema files will be saved.
        schema_name: Optional single schema identifier to export.
        schema_format: Output format ('json' or 'yaml').
    """
    out_dir.mkdir(parents=True, exist_ok=True)

    targets: dict[str, tuple[type[BaseModel], str, str]] = {}
    if schema_name is not None:
        key = schema_name.lower()
        if key in SCHEMA_REGISTRY:
            targets[key] = SCHEMA_REGISTRY[key]
    else:
        targets = SCHEMA_REGISTRY

    is_yaml = schema_format.lower() == "yaml"
    ext = ".yaml" if is_yaml else ".json"

    exported_files: list[Path] = []
    for name, (model_cls, file_stem, title) in targets.items():
        filename = f"{file_stem}{ext}"
        schema_dict: dict[str, Any] = model_cls.model_json_schema()
        # Ensure canonical schema metadata
        schema_dict["$schema"] = "http://json-schema.org/draft-07/schema#"
        schema_dict["$id"] = filename
        if "title" not in schema_dict or not schema_dict["title"]:
            schema_dict["title"] = title

        target_file = out_dir / filename
        if is_yaml:
            target_file.write_text(yaml.safe_dump(schema_dict, sort_keys=False), encoding="utf-8")
        else:
            target_file.write_text(json.dumps(schema_dict, indent=2) + "\n", encoding="utf-8")

        exported_files.append(target_file)
        click.echo(f"Exported schema '{name}' -> {target_file}")

    click.echo(f"Successfully exported {len(exported_files)} schema(s) to '{out_dir}'.")


__all__ = ["SCHEMA_REGISTRY", "export_cmd", "schema_group"]
