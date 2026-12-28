"""Click CLI subcommands for `pac docs` (path, list, read, search)."""

from __future__ import annotations

import click

from paccli.commands.docs_service import (
    VALID_SECTIONS,
    DocsLookupError,
    list_doc_topics,
    read_doc_topic,
    resolve_docs_root,
    search_doc_topics,
)

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}
_SECTION_CHOICE = click.Choice(list(VALID_SECTIONS), case_sensitive=False)


@click.group(
    name="docs",
    context_settings=CONTEXT_SETTINGS,
    help="Browse, read, and search bundled PACFramework, Scene Designer, and Game-Dev user documentation.",
)
def docs_group() -> None:
    """Command group for querying installed PACFramework user documentation."""


@docs_group.command(name="path", help="Print the resolved absolute path to the user documentation root.")
def path_cmd() -> None:
    """Print the resolved documentation root directory path."""
    try:
        docs_root = resolve_docs_root()
    except DocsLookupError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(str(docs_root))


@docs_group.command(name="list", help="List available user documentation topics.")
@click.option(
    "-s",
    "--section",
    type=_SECTION_CHOICE,
    default=None,
    help="Optional top-level section filter (framework, designer, or gamedev).",
)
def list_cmd(*, section: str | None = None) -> None:
    """List sorted Markdown documentation topics, optionally filtered by section.

    Args:
        section: Optional top-level documentation section filter.
    """
    try:
        docs_root = resolve_docs_root()
        entries = list_doc_topics(docs_root=docs_root, section=section)
    except DocsLookupError as exc:
        raise click.ClickException(str(exc)) from exc

    if not entries:
        click.echo("No documentation topics found.")
        return

    for entry in entries:
        if entry.title:
            click.echo(f"{entry.topic} — {entry.title}")
        else:
            click.echo(entry.topic)


@docs_group.command(name="read", help="Print the full Markdown contents of a documentation topic.")
@click.argument("topic", type=str)
def read_cmd(*, topic: str) -> None:
    """Read and print the UTF-8 contents of a documentation topic.

    Args:
        topic: Relative topic identifier (with or without ``.md`` suffix).
    """
    try:
        docs_root = resolve_docs_root()
        content = read_doc_topic(docs_root=docs_root, topic=topic)
    except DocsLookupError as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(content, nl=not content.endswith("\n"))


@docs_group.command(name="search", help="Search documentation topics and contents case-insensitively.")
@click.argument("query", type=str)
@click.option(
    "-s",
    "--section",
    type=_SECTION_CHOICE,
    default=None,
    help="Optional top-level section filter (framework, designer, or gamedev).",
)
@click.option(
    "-n",
    "--max-results",
    type=click.IntRange(min=1),
    default=25,
    show_default=True,
    help="Maximum number of search matches to display.",
)
def search_cmd(*, query: str, section: str | None = None, max_results: int = 25) -> None:
    """Search user documentation topics and print matching lines.

    Args:
        query: Case-insensitive search text.
        section: Optional top-level section filter.
        max_results: Maximum number of matches to print.
    """
    try:
        docs_root = resolve_docs_root()
        matches = search_doc_topics(
            docs_root=docs_root,
            query=query,
            section=section,
            max_results=max_results,
        )
    except DocsLookupError as exc:
        raise click.ClickException(str(exc)) from exc

    if not matches:
        click.echo(f"No matches found for '{query}'.")
        return

    for match in matches:
        click.echo(f"{match.topic}:{match.line_number}: {match.excerpt}")


__all__ = ["docs_group", "list_cmd", "path_cmd", "read_cmd", "search_cmd"]
