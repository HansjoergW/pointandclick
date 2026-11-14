"""Information command displaying engine and environment metadata."""

import platform
import sys

import arcade
import click

import pacframework


@click.command(name="info", help="Display PACFramework engine, runtime, and system metadata.")
def info_cmd() -> None:
    """Print framework version, Python version, platform, and graphics backend details."""
    click.echo(f"PACFramework: {pacframework.__version__}")
    click.echo(f"Python:       {sys.version.split()[0]} ({sys.executable})")
    click.echo(f"Platform:     {platform.platform()}")
    click.echo(f"Arcade:       {arcade.__version__}")
