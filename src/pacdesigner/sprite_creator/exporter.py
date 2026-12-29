"""Definition loader and spritesheet/manifest exporter for the LPC Sprite Creator."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from pacframework.core.assets.lpc_credits import export_lpc_character_credits
from pacframework.rendering.animation.models import dump_sprite_manifest_yaml

logger = logging.getLogger(__name__)

_DIRECTIONS: tuple[tuple[str, int], ...] = (
    ("north", 0),
    ("west", 1),
    ("south", 2),
    ("east", 3),
)


@dataclass(frozen=True, kw_only=True)
class ExportResult:
    """Paths and credit attribution metadata produced by exporting an LPC sprite."""

    sheet_path: Path
    definition_path: Path
    manifest_path: Path
    credits_csv_path: Path | None = None
    credits_txt_path: Path | None = None
    unmatched_credit_layers: tuple[str, ...] = ()
    credits_skipped_reason: str | None = None


def load_definition(*, path: Path) -> tuple[str, list[str]]:
    """Load character_id and ordered layer paths from a *_definition.yaml file."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return path.stem.removesuffix("_definition"), []
    char_id = str(raw.get("character_id") or path.stem.removesuffix("_definition"))
    layers_raw = raw.get("layers", [])
    layers = [str(item) for item in layers_raw] if isinstance(layers_raw, list) else []
    return char_id, layers


def build_sprite_manifest(*, character_id: str, include_extended: bool = False) -> dict[str, Any]:
    """Build the framework animation manifest dictionary for an LPC spritesheet."""
    animations: dict[str, dict[str, Any]] = {}

    for direction, offset in _DIRECTIONS:
        animations[f"idle_{direction}"] = {"frames": [[0, 8 + offset]], "fps": 1.0, "loop": True}

    for direction, offset in _DIRECTIONS:
        animations[f"wait_{direction}"] = {
            "frames": [[0, offset], [0, offset], [0, offset], [1, offset]],
            "fps": 2.0,
            "loop": True,
        }

    animations["loop"] = {
        "frames": [[0, 10], [0, 11], [0, 8], [0, 9]],
        "fps": 2.0,
        "loop": True,
    }

    for direction, offset in _DIRECTIONS:
        row = 8 + offset
        animations[f"walk_{direction}"] = {
            "frames": [[col, row] for col in range(9)],
            "fps": 8.0,
            "loop": True,
        }

    if include_extended:
        for direction, offset in _DIRECTIONS:
            animations[f"spellcast_{direction}"] = {
                "frames": [[col, offset] for col in range(7)],
                "fps": 8.0,
                "loop": False,
            }
            animations[f"thrust_{direction}"] = {
                "frames": [[col, 4 + offset] for col in range(8)],
                "fps": 8.0,
                "loop": False,
            }
            animations[f"slash_{direction}"] = {
                "frames": [[col, 12 + offset] for col in range(6)],
                "fps": 10.0,
                "loop": False,
            }
            animations[f"shoot_{direction}"] = {
                "frames": [[col, 16 + offset] for col in range(13)],
                "fps": 10.0,
                "loop": False,
            }
        animations["hurt"] = {
            "frames": [[col, 20] for col in range(6)],
            "fps": 8.0,
            "loop": False,
        }

    return {
        "sprite_id": character_id,
        "image": f"{character_id}_sheet.png",
        "frame_size": {"width": 64, "height": 64},
        "animations": animations,
    }


def export_sprite(
    *,
    character_id: str,
    assets_dir: Path,
    output_dir: Path,
    layers: list[str],
    include_extended: bool = False,
) -> ExportResult:
    """Export <id>_sheet.png, <id>_definition.yaml, and <id>.yaml into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sheet_path = output_dir / f"{character_id}_sheet.png"
    definition_path = output_dir / f"{character_id}_definition.yaml"
    manifest_path = output_dir / f"{character_id}.yaml"

    definition_data = {
        "character_id": character_id,
        "assets_dir": str(assets_dir),
        "output_path": str(sheet_path),
        "layers": layers,
    }
    definition_path.write_text(yaml.safe_dump(definition_data, sort_keys=False), encoding="utf-8")

    manifest_data = build_sprite_manifest(character_id=character_id, include_extended=include_extended)
    manifest_path.write_text(dump_sprite_manifest_yaml(manifest_data=manifest_data), encoding="utf-8")

    _run_lpcg_build(
        character_id=character_id,
        assets_dir=assets_dir,
        sheet_path=sheet_path,
        layers=layers,
    )
    credits_result = export_lpc_character_credits(
        character_id=character_id,
        assets_dir=assets_dir,
        layers=layers,
        output_dir=output_dir,
    )
    return ExportResult(
        sheet_path=sheet_path,
        definition_path=definition_path,
        manifest_path=manifest_path,
        credits_csv_path=credits_result.csv_path,
        credits_txt_path=credits_result.txt_path,
        unmatched_credit_layers=credits_result.unmatched_layers,
        credits_skipped_reason=credits_result.skipped_reason,
    )


def _run_lpcg_build(
    *,
    character_id: str,
    assets_dir: Path,
    sheet_path: Path,
    layers: list[str],
) -> None:
    """Invoke the lpcg-builder wrapper script to composite the spritesheet PNG."""
    script_path = Path(".agents/skills/lpcg-builder/scripts/build_lpc_character.py")
    payload = {
        "character_id": character_id,
        "assets_dir": str(assets_dir),
        "output_path": str(sheet_path),
        "layers": layers,
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8", delete=False) as tmp:
        json.dump(payload, tmp, indent=2)
        tmp_path = Path(tmp.name)

    try:
        subprocess.run(
            args=[sys.executable, str(script_path), "--config", str(tmp_path)],
            check=True,
            capture_output=True,
            text=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)
