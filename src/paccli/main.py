"""Main entry point and root command group for the PACFramework CLI."""

import click

import pacframework
from paccli.commands.docs import docs_group
from paccli.commands.info import info_cmd
from paccli.commands.lpc import lpc_group
from paccli.commands.lpc_creator import lpc_creator_cmd
from paccli.commands.preview import preview_cmd
from paccli.commands.schema import schema_group
from paccli.commands.sprite import sprite_group

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(
    name="pac",
    context_settings=CONTEXT_SETTINGS,
    help="PACFramework CLI: Developer tooling and utilities for Point & Click adventure games.",
)
@click.version_option(
    version=pacframework.__version__,
    prog_name="pacframework",
    message="%(prog)s, version %(version)s",
)
def cli() -> None:
    """Root entry point for the PACFramework CLI."""


# Register subcommands
cli.add_command(info_cmd)
cli.add_command(schema_group)
cli.add_command(preview_cmd)
cli.add_command(sprite_group)
cli.add_command(lpc_group)
cli.add_command(lpc_creator_cmd)
cli.add_command(docs_group)


def main() -> None:
    """Invoked by the console script entry point."""
    cli()
