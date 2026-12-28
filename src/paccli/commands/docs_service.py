"""Pure documentation resolution, listing, reading, and search service for `pac docs`."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

ENV_DOCS_DIR = "PAC_DOCS_DIR"
VALID_SECTIONS: tuple[str, ...] = ("framework", "designer", "gamedev")
_MAX_EXCERPT_LENGTH = 140


class DocsLookupError(Exception):
    """Raised when user documentation cannot be resolved, validated, or read."""

    def __init__(self, *, message: str) -> None:
        """Initialize the error with a descriptive message.

        Args:
            message: Human-readable explanation of the lookup failure.
        """
        super().__init__(message)


@dataclass(frozen=True, kw_only=True)
class DocTopicEntry:
    """Metadata for a single Markdown documentation topic.

    Attributes:
        topic: Normalized POSIX relative path from the documentation root (e.g. ``gamedev/README.md``).
        section: Top-level documentation section (e.g. ``framework``, ``designer``, ``gamedev``).
        title: Document title extracted from YAML frontmatter or the first Markdown heading.
        path: Resolved absolute filesystem path to the Markdown file.
    """

    topic: str
    section: str
    title: str
    path: Path


@dataclass(frozen=True, kw_only=True)
class DocSearchMatch:
    """Single match produced by searching documentation topics.

    Attributes:
        topic: Normalized POSIX relative path of the matched topic.
        line_number: 1-based line number for content matches, or 0 for topic/title matches.
        excerpt: Concise matched line or title excerpt.
    """

    topic: str
    line_number: int
    excerpt: str


def resolve_docs_root(*, env_override: str | None = None, package_root: Path | None = None) -> Path:
    """Resolve the user documentation root directory using deterministic precedence.

    Precedence:
        1. Explicit ``PAC_DOCS_DIR`` environment override (or ``env_override`` argument).
           Raises ``DocsLookupError`` immediately if set to a non-existent directory.
        2. Bundled package resources under ``paccli/_bundled_docs/user``.
        3. Editable-install repository fallback at ``<repo_root>/docs/user``.

    Args:
        env_override: Optional explicit override path bypassing ``os.environ["PAC_DOCS_DIR"]``.
        package_root: Optional ``paccli`` package directory override for deterministic testing.

    Returns:
        Resolved absolute ``Path`` to the user documentation root directory.

    Raises:
        DocsLookupError: If ``PAC_DOCS_DIR`` is invalid or no documentation root can be located.
    """
    raw_override = env_override if env_override is not None else os.environ.get(ENV_DOCS_DIR)
    if raw_override is not None and raw_override.strip():
        override_path = Path(raw_override.strip()).expanduser().resolve()
        if not override_path.is_dir():
            raise DocsLookupError(
                message=f"{ENV_DOCS_DIR} is set to '{raw_override}', which is not an existing directory."
            )
        return override_path

    bundled_path = _resolve_bundled_docs_path(package_root=package_root)
    if bundled_path is not None:
        return bundled_path

    editable_path = _resolve_editable_docs_path(package_root=package_root)
    if editable_path is not None:
        return editable_path

    raise DocsLookupError(
        message=(
            "Unable to locate PACFramework user documentation. "
            f"Checked {ENV_DOCS_DIR}, bundled package resources, and editable repository 'docs/user'."
        )
    )


def list_doc_topics(*, docs_root: Path, section: str | None = None) -> list[DocTopicEntry]:
    """List available Markdown documentation topics sorted deterministically.

    Args:
        docs_root: Resolved documentation root directory.
        section: Optional top-level section filter (``framework``, ``designer``, or ``gamedev``).

    Returns:
        Deterministically sorted list of ``DocTopicEntry`` items.

    Raises:
        DocsLookupError: If ``section`` is not a recognized section name.
    """
    root_resolved = docs_root.resolve()
    search_root = root_resolved
    if section is not None:
        normalized_section = _validate_section(section=section)
        search_root = root_resolved / normalized_section

    if not search_root.is_dir():
        return []

    md_files = sorted(
        (path for path in search_root.rglob("*.md") if path.is_file()),
        key=lambda path: path.relative_to(root_resolved).as_posix(),
    )

    entries: list[DocTopicEntry] = []
    for md_file in md_files:
        rel_posix = md_file.relative_to(root_resolved).as_posix()
        top_section = rel_posix.split("/", 1)[0] if "/" in rel_posix else ""
        title = _extract_doc_title(path=md_file)
        entries.append(
            DocTopicEntry(
                topic=rel_posix,
                section=top_section,
                title=title,
                path=md_file.resolve(),
            )
        )
    return entries


def read_doc_topic(*, docs_root: Path, topic: str) -> str:
    """Read the full UTF-8 contents of a documentation topic safely.

    Accepts topics with or without the ``.md`` suffix and blocks path traversal
    attempts or paths resolving outside ``docs_root``.

    Args:
        docs_root: Resolved documentation root directory.
        topic: Relative topic identifier (e.g. ``gamedev/story-and-puzzles`` or ``gamedev/story-and-puzzles.md``).

    Returns:
        Full UTF-8 text content of the documentation topic.

    Raises:
        DocsLookupError: If the topic path is unsafe or does not exist.
    """
    raw_topic = topic.strip().replace("\\", "/")
    if not raw_topic:
        raise DocsLookupError(message="Documentation topic must not be empty.")

    _assert_safe_relative_topic(raw_topic=raw_topic, original_topic=topic)

    root_resolved = docs_root.resolve()
    candidates = _build_topic_candidates(root_resolved=root_resolved, raw_topic=raw_topic)
    for candidate in candidates:
        resolved = candidate.resolve()
        if not resolved.is_relative_to(root_resolved):
            raise DocsLookupError(message=f"Access denied: topic '{topic}' resolves outside documentation root.")
        if resolved.is_file():
            return resolved.read_text(encoding="utf-8")

    raise DocsLookupError(
        message=f"Documentation topic not found: '{topic}'. Run 'pac docs list' to see available topics."
    )


def search_doc_topics(
    *,
    docs_root: Path,
    query: str,
    section: str | None = None,
    max_results: int = 25,
) -> list[DocSearchMatch]:
    """Perform case-insensitive search across topic paths, titles, and Markdown body lines.

    Args:
        docs_root: Resolved documentation root directory.
        query: Case-insensitive search query string.
        section: Optional top-level section filter (``framework``, ``designer``, or ``gamedev``).
        max_results: Maximum number of matches to return (must be >= 1).

    Returns:
        Ordered list of ``DocSearchMatch`` results up to ``max_results``.

    Raises:
        DocsLookupError: If ``query`` is empty, ``max_results < 1``, or ``section`` is invalid.
    """
    needle = query.strip().casefold()
    if not needle:
        raise DocsLookupError(message="Search query must not be empty.")
    if max_results < 1:
        raise DocsLookupError(message="max_results must be at least 1.")

    entries = list_doc_topics(docs_root=docs_root, section=section)
    matches: list[DocSearchMatch] = []
    for entry in entries:
        if len(matches) >= max_results:
            break
        _collect_entry_matches(entry=entry, needle=needle, matches=matches, max_results=max_results)
    return matches


def _resolve_bundled_docs_path(*, package_root: Path | None) -> Path | None:
    """Resolve bundled documentation packaged inside ``paccli/_bundled_docs/user``."""
    base_root = package_root.resolve() if package_root is not None else Path(__file__).resolve().parents[1]
    candidate = base_root / "_bundled_docs" / "user"
    return candidate.resolve() if candidate.is_dir() else None


def _resolve_editable_docs_path(*, package_root: Path | None) -> Path | None:
    """Resolve editable-install repository fallback at ``<repo_root>/docs/user``."""
    if package_root is not None:
        resolved_pkg = package_root.resolve()
        if len(resolved_pkg.parents) >= 2:
            candidate = resolved_pkg.parents[1] / "docs" / "user"
            return candidate.resolve() if candidate.is_dir() else None
        return None

    repo_root = Path(__file__).resolve().parents[3]
    candidate = repo_root / "docs" / "user"
    return candidate.resolve() if candidate.is_dir() else None


def _validate_section(*, section: str) -> str:
    """Validate and normalize a documentation section filter."""
    normalized = section.strip().lower()
    if normalized not in VALID_SECTIONS:
        allowed = ", ".join(VALID_SECTIONS)
        raise DocsLookupError(message=f"Unknown documentation section '{section}'. Expected one of: {allowed}.")
    return normalized


def _assert_safe_relative_topic(*, raw_topic: str, original_topic: str) -> None:
    """Reject absolute paths, drive-prefixed paths, or parent-directory traversal."""
    parts = [part for part in raw_topic.split("/") if part]
    if not parts or raw_topic.startswith("/") or Path(raw_topic).is_absolute() or ":" in parts[0] or ".." in parts:
        raise DocsLookupError(
            message=f"Invalid documentation topic path (path traversal rejected): '{original_topic}'."
        )


def _build_topic_candidates(*, root_resolved: Path, raw_topic: str) -> list[Path]:
    """Build candidate file paths supporting topics with or without ``.md`` suffix."""
    if raw_topic.endswith(".md"):
        return [root_resolved / raw_topic]
    return [root_resolved / f"{raw_topic}.md", root_resolved / raw_topic]


def _extract_doc_title(*, path: Path) -> str:
    """Extract document title from YAML frontmatter or the first Markdown H1 heading."""
    text = path.read_text(encoding="utf-8")
    frontmatter_title = _extract_frontmatter_title(text=text)
    if frontmatter_title:
        return frontmatter_title

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped.removeprefix("# ").strip()
    return ""


def _extract_frontmatter_title(*, text: str) -> str:
    """Parse YAML frontmatter block and return the string ``title`` field if present."""
    if not text.startswith("---"):
        return ""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""

    end_index = _find_frontmatter_end(lines=lines)
    if end_index is None:
        return ""

    raw_yaml = "\n".join(lines[1:end_index])
    try:
        parsed = yaml.safe_load(raw_yaml)
    except yaml.YAMLError:
        return ""

    if isinstance(parsed, dict):
        title = parsed.get("title")
        if isinstance(title, str):
            return title.strip()
    return ""


def _find_frontmatter_end(*, lines: list[str]) -> int | None:
    """Locate the closing ``---`` delimiter line index of a YAML frontmatter block."""
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return idx
    return None


def _collect_entry_matches(
    *,
    entry: DocTopicEntry,
    needle: str,
    matches: list[DocSearchMatch],
    max_results: int,
) -> None:
    """Collect matching topic/title and body line excerpts for a single topic entry."""
    if needle in entry.topic.casefold() or (entry.title and needle in entry.title.casefold()):
        header_excerpt = entry.title if entry.title else entry.topic
        matches.append(
            DocSearchMatch(
                topic=entry.topic,
                line_number=0,
                excerpt=_truncate_excerpt(text=f"[title] {header_excerpt}"),
            )
        )
        if len(matches) >= max_results:
            return

    lines = entry.path.read_text(encoding="utf-8").splitlines()
    for line_no, raw_line in enumerate(lines, start=1):
        if needle in raw_line.casefold():
            matches.append(
                DocSearchMatch(
                    topic=entry.topic,
                    line_number=line_no,
                    excerpt=_truncate_excerpt(text=raw_line.strip()),
                )
            )
            if len(matches) >= max_results:
                return


def _truncate_excerpt(*, text: str) -> str:
    """Truncate a search excerpt to a concise single-line preview."""
    if len(text) <= _MAX_EXCERPT_LENGTH:
        return text
    return f"{text[: _MAX_EXCERPT_LENGTH - 3]}..."


__all__ = [
    "ENV_DOCS_DIR",
    "VALID_SECTIONS",
    "DocSearchMatch",
    "DocTopicEntry",
    "DocsLookupError",
    "list_doc_topics",
    "read_doc_topic",
    "resolve_docs_root",
    "search_doc_topics",
]
