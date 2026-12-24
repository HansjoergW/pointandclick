"""CLI command group for Universal LPC asset setup and management."""

from __future__ import annotations

from pathlib import Path

import click

from paccli.commands.lpc_setup import DEFAULT_LPC_ASSETS_DIR, setup_lpc_assets

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(
    name="lpc",
    context_settings=CONTEXT_SETTINGS,
    help="Commands for setting up and managing Universal LPC spritesheet assets.",
)
def lpc_group() -> None:
    """Command group for Universal LPC spritesheet asset management."""


@lpc_group.command(
    name="setup",
    help="Download, flatten, license, and verify Universal LPC spritesheets.",
)
@click.option(
    "--assets-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Target directory for LPC spritesheets (default: localtools/lpc-spritesheets).",
)
@click.option(
    "--force",
    is_flag=True,
    default=False,
    help="Overwrite target directory if it already exists and is non-empty.",
)
@click.option(
    "--skip-examples",
    is_flag=True,
    default=False,
    help="Skip generating initial example character spritesheets.",
)
def setup_cmd(*, assets_dir: Path | None, force: bool, skip_examples: bool) -> None:
    """Download, convert, verify, and optionally generate example LPC spritesheets.

    Args:
        assets_dir: Optional target directory overriding ``localtools/lpc-spritesheets``.
        force: Overwrite existing non-empty target directory when ``True``.
        skip_examples: Skip generating example character spritesheets when ``True``.
    """
    resolved_dir = assets_dir if assets_dir is not None else DEFAULT_LPC_ASSETS_DIR
    click.echo(message=f"Setting up Universal LPC spritesheets in: {resolved_dir}")
    try:
        result = setup_lpc_assets(
            assets_dir=resolved_dir,
            force=force,
            skip_examples=skip_examples,
        )
    except (RuntimeError, FileNotFoundError) as exc:
        raise click.ClickException(message=str(exc)) from exc

    click.echo(
        message=(
            f"Imported {result.imported_pngs} PNG spritesheets across {result.verification.category_count} categories."
        )
    )
    click.echo(
        message=(
            f"Credits & licenses: {', '.join(result.copied_license_files)} "
            f"({result.verification.credits_rows} attribution rows)."
        )
    )
    if result.generated_examples:
        click.echo(message=f"Generated {len(result.generated_examples)} example spritesheet(s):")
        for example_png in result.generated_examples:
            click.echo(message=f"  - {example_png}")
    click.echo(message="LPC asset setup completed successfully.")
