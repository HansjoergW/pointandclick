"""CLI command to launch the standalone LPC Sprite Creator dialog."""

from __future__ import annotations

from pathlib import Path

import click
from PySide6.QtWidgets import QApplication

from pacdesigner.sprite_creator import LpcSpriteCreatorDialog

_DEFAULT_ASSETS_DIR = Path("localtools/lpc-spritesheets")


@click.command(name="lpc-creator", help="Launch the standalone LPC Sprite Creator UI.")
@click.option(
    "--assets-dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Path to LPC spritesheet resources (default: localtools/lpc-spritesheets).",
)
@click.option(
    "--definition",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Optional *_definition.yaml file to pre-load.",
)
@click.option(
    "--output",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Default target directory for Load/Export dialogs (default: current directory).",
)
def lpc_creator_cmd(
    *,
    assets_dir: Path | None,
    definition: Path | None,
    output: Path | None,
) -> None:
    """Launch the standalone LPC Sprite Creator dialog."""
    resolved_assets = assets_dir if assets_dir is not None else _DEFAULT_ASSETS_DIR
    if not resolved_assets.is_dir():
        raise click.ClickException(
            message=(
                f"LPC assets directory not found: {resolved_assets}. "
                "Provide --assets-dir or populate localtools/lpc-spritesheets/."
            )
        )

    _app = QApplication.instance() or QApplication([])
    dialog = LpcSpriteCreatorDialog(
        assets_dir=resolved_assets,
        definition_path=definition,
        default_dir=output,
    )
    dialog.exec()
