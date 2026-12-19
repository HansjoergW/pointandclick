"""Specification content hashing and hash-synchronization utilities."""

from __future__ import annotations

import hashlib
import re
import string
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

PUNCTUATION_TABLE = str.maketrans("", "", string.punctuation)
WHITESPACE_PATTERN = re.compile(r"\s+")
FEATURE_HEADER_RE = re.compile(r"^###\s+(F-[A-Z0-9-]+)\b", re.MULTILINE)
FEATURE_HASH_RE = re.compile(r"(-\s+\*\*Hash:\*\*\s*`?)([A-Za-z0-9_-]+)(`?)", re.IGNORECASE)
CONSTRAINT_ROW_RE = re.compile(
    r"^(\|\s*`?(F-[A-Z0-9-]+-C-\d+)`?\s*\|\s*(.*?)\s*\|\s*[^|]+\|\s*[^|]+\|\s*`?)([A-Za-z0-9_-]+)(`?\s*\|)",
    re.MULTILINE,
)


@dataclass(frozen=True, kw_only=True)
class SpecHashUpdate:
    """Represents a single updated specification feature or constraint hash."""

    spec_id: str
    old_hash: str
    new_hash: str
    file_path: Path


def normalize_spec_text(*, text: str) -> str:
    """Normalize specification description text by stripping punctuation and collapsing whitespace."""
    cleaned = text.strip().lower()
    cleaned = cleaned.translate(PUNCTUATION_TABLE)
    return WHITESPACE_PATTERN.sub(" ", cleaned).strip()


def compute_spec_hash(*, text: str) -> str:
    """Compute the deterministic 5-character SHA-256 hash of a normalized specification text."""
    normalized = normalize_spec_text(text=text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:5]


def _extract_feature_description(*, feature_block: str) -> str:
    """Extract the plain prose description paragraph of a feature block."""
    lines = feature_block.splitlines()
    body_lines: list[str] = []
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


def sync_spec_file_hashes(*, file_path: Path, dry_run: bool = False) -> list[SpecHashUpdate]:
    """Recompute and update stale or placeholder feature and constraint hashes in a spec file."""
    content = file_path.read_text(encoding="utf-8")
    updates: list[SpecHashUpdate] = []

    matches = list(FEATURE_HEADER_RE.finditer(content))
    rebuilt_parts: list[str] = []
    cursor = 0
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        rebuilt_parts.append(content[cursor : match.start()])
        block = content[match.start() : end]
        feature_id = match.group(1)

        hash_match = FEATURE_HASH_RE.search(block)
        if hash_match:
            old_hash = hash_match.group(2)
            expected_hash = compute_spec_hash(text=_extract_feature_description(feature_block=block))
            if old_hash.lower() != expected_hash.lower():
                block = (
                    block[: hash_match.start()]
                    + f"{hash_match.group(1)}{expected_hash}{hash_match.group(3)}"
                    + block[hash_match.end() :]
                )
                updates.append(
                    SpecHashUpdate(
                        spec_id=feature_id,
                        old_hash=old_hash,
                        new_hash=expected_hash,
                        file_path=file_path,
                    )
                )

        rebuilt_parts.append(block)
        cursor = end

    rebuilt_parts.append(content[cursor:])
    updated_content = "".join(rebuilt_parts)

    c_parts: list[str] = []
    c_cursor = 0
    for c_match in CONSTRAINT_ROW_RE.finditer(updated_content):
        c_parts.append(updated_content[c_cursor : c_match.start()])
        constraint_id = c_match.group(2)
        desc = c_match.group(3).strip()
        old_hash = c_match.group(4).strip()
        expected_hash = compute_spec_hash(text=desc)
        if old_hash.lower() == expected_hash.lower():
            c_parts.append(c_match.group(0))
        else:
            updates.append(
                SpecHashUpdate(
                    spec_id=constraint_id,
                    old_hash=old_hash,
                    new_hash=expected_hash,
                    file_path=file_path,
                )
            )
            c_parts.append(f"{c_match.group(1)}{expected_hash}{c_match.group(5)}")
        c_cursor = c_match.end()
    c_parts.append(updated_content[c_cursor:])
    updated_content = "".join(c_parts)

    if updates and not dry_run:
        file_path.write_text(updated_content, encoding="utf-8", newline="\n")

    return updates


def _collect_target_spec_files(*, targets: Sequence[Path], workspace_root: Path) -> list[Path]:
    """Expand file/directory targets into a sorted list of specification markdown files."""
    if not targets:
        default_dir = workspace_root / "docs" / "product" / "specs"
        if not default_dir.is_dir():
            return []
        effective_targets: list[Path] = [default_dir]
    else:
        effective_targets = [t if t.is_absolute() else workspace_root / t for t in targets]

    spec_files: set[Path] = set()
    for target in effective_targets:
        if not target.exists():
            raise FileNotFoundError(f"Specification path not found: {target}")
        if target.is_file():
            if target.suffix == ".md" and target.name.lower() != "readme.md":
                spec_files.add(target)
        elif target.is_dir():
            for md_file in target.rglob("*.md"):
                if md_file.is_file() and md_file.name.lower() != "readme.md":
                    spec_files.add(md_file)
    return sorted(spec_files)


def sync_spec_hashes(
    *,
    targets: Sequence[Path],
    workspace_root: Path,
    dry_run: bool = False,
) -> list[SpecHashUpdate]:
    """Synchronize feature and constraint hashes across all targeted specification markdown files."""
    spec_files = _collect_target_spec_files(targets=targets, workspace_root=workspace_root)
    all_updates: list[SpecHashUpdate] = []
    for spec_file in spec_files:
        all_updates.extend(sync_spec_file_hashes(file_path=spec_file, dry_run=dry_run))
    return all_updates
