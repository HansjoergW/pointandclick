"""Shared helper functions and regular expressions for specification document compliance tests."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from tests.support.paths import REPO_ROOT

SPECS_DIR = REPO_ROOT / "docs" / "product" / "specs"
ALLOWED_DOMAINS = {"dsn", "fw", "game"}
VALID_STATUSES = {"DRAFT", "DEFINED", "IMPLEMENTED", "RETIRED"}

FEATURE_HEADER_PATTERN = re.compile(r"^###\s+(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-(\d{3})):\s*(.+)$")
CONSTRAINT_ROW_PATTERN = re.compile(
    r"^\|\s*`?(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}-C-(\d{3}))`?\s*\|\s*([^|]+)\|\s*`?([A-Z]+)`?\s*\|\s*`?(true|false)`?\s*\|\s*`?([a-f0-9]+)`?\s*\|"
)
TESTED_ATTR_PATTERN = re.compile(r"^\s*-\s*\*\*Tested:\*\*\s*(true|false)\s*$", re.MULTILINE | re.IGNORECASE)
STATUS_ATTR_PATTERN = re.compile(
    r"^\s*-\s*\*\*Status:\*\*\s*`?(DRAFT|DEFINED|IMPLEMENTED|RETIRED)`?\s*$", re.MULTILINE | re.IGNORECASE
)
HASH_ATTR_PATTERN = re.compile(r"^\s*-\s*\*\*Hash:\*\*\s*`?([a-f0-9]{5})`?\s*$", re.MULTILINE | re.IGNORECASE)
REFERENCE_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def collect_spec_files() -> list[Path]:
    """Return all markdown files under docs/product/specs/ excluding .gitkeep and README.md overviews."""
    if not SPECS_DIR.is_dir():
        return []
    return [
        p for p in SPECS_DIR.glob("**/*.md") if p.is_file() and p.name != ".gitkeep" and p.name.lower() != "readme.md"
    ]


def extract_frontmatter(*, content: str) -> tuple[dict[str, Any], str]:
    """Extract YAML frontmatter and body from a markdown document."""
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content
    try:
        data = yaml.safe_load(parts[1]) or {}
        return data, parts[2]
    except Exception:
        return {}, parts[2]


def extract_feature_description(*, feature_block: str) -> str:
    """Extract the feature description paragraph before Constraints or References."""
    lines = feature_block.splitlines()
    body_lines: list[str] = []
    # Skip header line and bullet list properties (- **Status:**, - **Tested:**, - **Hash:**, etc.)
    past_metadata = False
    for line in lines[1:]:
        stripped = line.strip()
        if not past_metadata:
            if stripped.startswith("- ") or not stripped:
                continue
            past_metadata = True

        if stripped.startswith("#") or stripped.startswith("|"):
            break
        body_lines.append(line)

    return "\n".join(body_lines).strip()
