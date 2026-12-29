"""CLI command group for sprite management and LPC generation."""

from pathlib import Path
from typing import Any

import click
import yaml

from pacframework.core.assets.lpc_credits import export_lpc_character_credits
from pacframework.rendering.animation.models import (
    AnimationConfigModel,
    FrameSizeModel,
    SpriteManifestModel,
    dump_sprite_manifest_yaml,
)

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


def generate_lpc_manifest_dict(*, character_id: str, image_filename: str) -> dict[str, Any]:
    """Generates a standard LPC sprite manifest dictionary.

    Args:
        character_id: Unique identifier for the character.
        image_filename: Basename or relative path of the spritesheet image file.

    Returns:
        Dictionary conforming to SpriteManifestModel.
    """
    manifest = SpriteManifestModel(
        sprite_id=character_id,
        image=image_filename,
        frame_size=FrameSizeModel(width=64, height=64),
        animations={
            # 1-Frame Idle Keyframes (Column 0 of walk rows)
            "idle_north": AnimationConfigModel(frames=[[0, 8]], fps=1.0, loop=True),
            "idle_west": AnimationConfigModel(frames=[[0, 9]], fps=1.0, loop=True),
            "idle_south": AnimationConfigModel(frames=[[0, 10]], fps=1.0, loop=True),
            "idle_east": AnimationConfigModel(frames=[[0, 11]], fps=1.0, loop=True),
            # Multi-Frame Wait Sequences (Cast rows 0..3)
            "wait_north": AnimationConfigModel(frames=[[0, 0], [0, 0], [0, 0], [1, 0]], fps=2.0, loop=True),
            "wait_west": AnimationConfigModel(frames=[[0, 1], [0, 1], [0, 1], [1, 1]], fps=2.0, loop=True),
            "wait_south": AnimationConfigModel(frames=[[0, 2], [0, 2], [0, 2], [1, 2]], fps=2.0, loop=True),
            "wait_east": AnimationConfigModel(frames=[[0, 3], [0, 3], [0, 3], [1, 3]], fps=2.0, loop=True),
            # Turntable 360 Loop (South -> East -> North -> West)
            "loop": AnimationConfigModel(frames=[[0, 10], [0, 11], [0, 8], [0, 9]], fps=2.0, loop=True),
            # 4-Direction Walk Cycles (Rows 8..11, 9 frames each)
            "walk_north": AnimationConfigModel(frames=[[i, 8] for i in range(9)], fps=8.0, loop=True),
            "walk_west": AnimationConfigModel(frames=[[i, 9] for i in range(9)], fps=8.0, loop=True),
            "walk_south": AnimationConfigModel(frames=[[i, 10] for i in range(9)], fps=8.0, loop=True),
            "walk_east": AnimationConfigModel(frames=[[i, 11] for i in range(9)], fps=8.0, loop=True),
            # Spellcast (Rows 0..3, 7 frames each)
            "cast_north": AnimationConfigModel(frames=[[i, 0] for i in range(7)], fps=8.0, loop=False),
            "cast_west": AnimationConfigModel(frames=[[i, 1] for i in range(7)], fps=8.0, loop=False),
            "cast_south": AnimationConfigModel(frames=[[i, 2] for i in range(7)], fps=8.0, loop=False),
            "cast_east": AnimationConfigModel(frames=[[i, 3] for i in range(7)], fps=8.0, loop=False),
            # Thrust (Rows 4..7, 8 frames each)
            "thrust_north": AnimationConfigModel(frames=[[i, 4] for i in range(8)], fps=8.0, loop=False),
            "thrust_west": AnimationConfigModel(frames=[[i, 5] for i in range(8)], fps=8.0, loop=False),
            "thrust_south": AnimationConfigModel(frames=[[i, 6] for i in range(8)], fps=8.0, loop=False),
            "thrust_east": AnimationConfigModel(frames=[[i, 7] for i in range(8)], fps=8.0, loop=False),
            # Slash (Rows 12..15, 6 frames each)
            "slash_north": AnimationConfigModel(frames=[[i, 12] for i in range(6)], fps=8.0, loop=False),
            "slash_west": AnimationConfigModel(frames=[[i, 13] for i in range(6)], fps=8.0, loop=False),
            "slash_south": AnimationConfigModel(frames=[[i, 14] for i in range(6)], fps=8.0, loop=False),
            "slash_east": AnimationConfigModel(frames=[[i, 15] for i in range(6)], fps=8.0, loop=False),
            # Shoot (Rows 16..19, 13 frames each)
            "shoot_north": AnimationConfigModel(frames=[[i, 16] for i in range(13)], fps=8.0, loop=False),
            "shoot_west": AnimationConfigModel(frames=[[i, 17] for i in range(13)], fps=8.0, loop=False),
            "shoot_south": AnimationConfigModel(frames=[[i, 18] for i in range(13)], fps=8.0, loop=False),
            "shoot_east": AnimationConfigModel(frames=[[i, 19] for i in range(13)], fps=8.0, loop=False),
            # Hurt / Die (Row 20, 6 frames)
            "hurt": AnimationConfigModel(frames=[[i, 20] for i in range(6)], fps=8.0, loop=False),
            "die": AnimationConfigModel(frames=[[i, 20] for i in range(6)], fps=8.0, loop=False),
        },
    )
    return manifest.model_dump(exclude_none=True)


@click.group(
    name="sprite",
    context_settings=CONTEXT_SETTINGS,
    help="Commands for generating spritesheets and companion animation manifests.",
)
def sprite_group() -> None:
    """Command group for building LPC spritesheets and generating companion YAML manifests."""


@sprite_group.command(name="build", help="Build LPC spritesheet PNG and generate companion YAML manifest.")
@click.option(
    "-c",
    "--config",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to character definition YAML or JSON file.",
)
def build_cmd(*, config_path: Path) -> None:
    """Builds LPC spritesheet and writes YAML manifest.

    Args:
        config_path: Path to character definition YAML or JSON file.
    """
    import subprocess

    with config_path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    character_id = config.get("character_id")
    output_path_str = config.get("output_path")
    assets_dir = config.get("assets_dir", "./spritesheets")
    layers = config.get("layers", [])

    if not character_id or not output_path_str:
        click.echo("Error: 'character_id' and 'output_path' are required in configuration.", err=True)
        raise click.Abort()

    output_png = Path(output_path_str)
    output_png.parent.mkdir(parents=True, exist_ok=True)

    # 1. Invoke lpcg-build
    cmd = ["lpcg-build", assets_dir, *list(layers), str(output_png)]
    click.echo(f"Building LPC spritesheet with lpcg-build: {output_png}...")
    try:
        subprocess.run(args=cmd, check=True, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        click.echo("Warning: 'lpcg-build' tool not found on system PATH. Skipping PNG compilation.", err=True)
    except subprocess.CalledProcessError as e:
        click.echo(f"Error during lpcg-build execution: {e.stderr}", err=True)
        raise click.Abort() from e

    # 2. Emit companion YAML manifest
    manifest_path = output_png.parent / f"{character_id}.yaml"
    manifest_data = generate_lpc_manifest_dict(character_id=character_id, image_filename=output_png.name)

    manifest_path.write_text(dump_sprite_manifest_yaml(manifest_data=manifest_data), encoding="utf-8")

    click.echo(f"Successfully generated companion manifest: {manifest_path}")

    # 3. Resolve and export per-character LPC credits
    credits_result = export_lpc_character_credits(
        character_id=character_id,
        assets_dir=Path(assets_dir),
        layers=[str(layer) for layer in layers],
        output_dir=output_png.parent,
    )
    if credits_result.skipped_reason is not None:
        click.echo(f"Warning: {credits_result.skipped_reason}", err=True)
    else:
        if credits_result.unmatched_layers:
            unmatched_str = ", ".join(credits_result.unmatched_layers)
            click.echo(f"Warning: Unmatched LPC layers in CREDITS.csv: {unmatched_str}", err=True)
        click.echo(
            f"Successfully generated per-character credits: {credits_result.csv_path}, {credits_result.txt_path}"
        )
