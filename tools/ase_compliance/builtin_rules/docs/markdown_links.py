"""Rule DOC-GEN-004: Relative Markdown link integrity verification."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    LifecycleStage,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)

DEFAULT_EXCLUDED_SEGMENTS: tuple[str, ...] = (
    "archive",
    "templates",
    "reports",
    "IdeasGathering",
    ".venv",
    ".pytest_cache",
    ".agents",
    "build",
    "localtools",
)

DEFAULT_EXCLUDED_PREFIXES: tuple[str, ...] = (
    "docs/engineering/tasks/",
    "docs/engineering/specs/",
)

IGNORED_SCHEMES: tuple[str, ...] = (
    "http://",
    "https://",
    "mailto:",
    "file://",
    "data:",
    "conversation://",
    "ftp://",
    "tel:",
)

FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^)]+)\)")


class MarkdownRelativeLinkRule(TextFileRule):
    """Statically verifies that relative internal Markdown links resolve to existing targets."""

    metadata = RuleMetadata(
        id="DOC-GEN-004",
        title="Relative Markdown Link Integrity",
        description=(
            "Relative internal Markdown links in README.md and living docs/ files must resolve to existing files or "
            "directories."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        stages=(LifecycleStage.QA,),
        checks=[
            CheckItem(
                id="DOC-GEN-004-C-01",
                description=(
                    "Relative Markdown links in README.md and living docs/**/*.md resolve to existing targets."
                ),
                check_type="Static",
                reference="MarkdownRelativeLinkRule",
            )
        ],
        rationale=(
            "Catches broken relative path depths (such as ../../ vs ../../../) and stale file references "
            "deterministically during preflight."
        ),
        bad_example="See [Framework Spec](../product/specs/fw/FW-CLI.md) from docs/user/framework/cli.md",
        good_example="See [Framework Spec](../../product/specs/fw/FW-CLI.md) from docs/user/framework/cli.md",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Apply to README.md and non-excluded Markdown files under docs/."""
        norm = file_path.as_posix()
        if not norm.endswith(".md"):
            return False
        is_docs_file = "docs/" in norm or norm.startswith("docs/")
        is_readme = file_path.name == "README.md"
        if not (is_docs_file or is_readme):
            return False
        return not self._is_excluded_path(norm_path=norm, parts=file_path.parts)

    def _is_excluded_path(self, *, norm_path: str, parts: tuple[str, ...]) -> bool:
        """Return True if the file resides in an excluded lifecycle or tooling folder."""
        segments = tuple(self.config.get("exclude_segments", DEFAULT_EXCLUDED_SEGMENTS))
        prefixes = tuple(self.config.get("exclude_prefixes", DEFAULT_EXCLUDED_PREFIXES))
        if any(segment in parts for segment in segments):
            return True
        return any(prefix in norm_path for prefix in prefixes)

    def _iter_link_matches(self, *, lines: Sequence[str]) -> Iterator[tuple[int, int, str]]:
        """Yield (line_number, column, raw_target) for links outside fenced and inline code."""
        fence_char: str | None = None
        fence_len = 0

        for line_no, line in enumerate(lines, 1):
            fence_match = FENCE_OPEN_RE.match(line)
            if fence_match is not None:
                marker = fence_match.group(1)
                if fence_char is None:
                    fence_char = marker[0]
                    fence_len = len(marker)
                    continue
                if marker[0] == fence_char and len(marker) >= fence_len and not line[fence_match.end() :].strip():
                    fence_char = None
                    fence_len = 0
                    continue

            if fence_char is not None:
                continue

            cleaned = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
            for match in MARKDOWN_LINK_RE.finditer(cleaned):
                yield (line_no, match.start() + 1, match.group(1))

    def _extract_relative_path(self, *, raw_target: str) -> str | None:
        """Extract a local relative filesystem path from a raw Markdown link target."""
        cleaned = raw_target.strip()
        if not cleaned:
            return None

        if cleaned.startswith("<"):
            closing_idx = cleaned.find(">")
            target = cleaned[1:closing_idx].strip() if closing_idx != -1 else cleaned.strip("<>")
        else:
            target = cleaned.split()[0]

        if not target or target.startswith("#"):
            return None
        if target.lower().startswith(IGNORED_SCHEMES):
            return None

        path_part = target.split("#", 1)[0].split("?", 1)[0].strip()
        if not path_part:
            return None
        return path_part.replace("%20", " ")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Verify that every relative internal Markdown link resolves to an existing path."""
        violations: list[Violation] = []
        base_dir = context.file_path.parent

        for line_no, col_no, raw_target in self._iter_link_matches(lines=context.lines):
            rel_path = self._extract_relative_path(raw_target=raw_target)
            if rel_path is None:
                continue

            resolved = (base_dir / rel_path).resolve()
            if not resolved.exists():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_no,
                        column=col_no,
                        message=f"[DOC-GEN-004-C-01] Broken relative Markdown link target '{rel_path}'.",
                        severity=self.metadata.default_severity,
                        suggestion="Verify the relative path depth and target filename.",
                    )
                )

        return violations
