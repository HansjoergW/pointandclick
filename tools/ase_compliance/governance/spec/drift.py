"""Specification drift audit tool for detecting discrepancies between specification hashes and test markers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from tools.ase_compliance.governance.spec.hasher import compute_spec_hash

REPO_ROOT = Path(__file__).resolve().parents[4]
SPECS_DIR = REPO_ROOT / "docs" / "product" / "specs"

FEATURE_HEADER_PATTERN = re.compile(r"^###\s+(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-(\d{3})):\s*(.+)$")
CONSTRAINT_ROW_PATTERN = re.compile(
    r"^\|\s*`?(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}-C-(\d{3}))`?\s*\|\s*([^|]+)\|\s*`?([A-Z]+)`?\s*\|\s*`?(true|false)`?\s*\|\s*`?([a-f0-9]+)`?\s*\|"
)
HASH_ATTR_PATTERN = re.compile(r"^\s*-\s*\*\*Hash:\*\*\s*`?([a-f0-9]{5})`?\s*$", re.MULTILINE | re.IGNORECASE)
SYNC_FEATURE_HASH_LINE_PATTERN = re.compile(
    r"^(\s*-\s*\*\*Hash:\*\*\s*)(?:`([^`]*)`|(\S+))(\s*)$",
    re.IGNORECASE,
)
SYNC_CONSTRAINT_ROW_PATTERN = re.compile(
    r"^(\|\s*`?(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}-C-\d{3})`?\s*\|\s*([^|]+)\|\s*`?[A-Z]+`?\s*\|\s*`?(?:true|false)`?\s*\|\s*)(?:`([^`]*)`|([^|\s]+))(\s*\|.*)$"
)

TEST_MARKER_PATTERN = re.compile(
    r"@pytest\.mark\.(feature|constraint)\(\s*[\"']([^\"']+)[\"'](?:\s*,\s*hash\s*=\s*[\"']([a-f0-9]+)[\"'])?"
)


@dataclass(frozen=True)
class SpecItem:
    """Declared specification feature or constraint item."""

    item_id: str
    kind: str  # "feature" or "constraint"
    spec_path: str
    spec_hash: str


@dataclass(frozen=True)
class MarkerRef:
    """Test marker reference to a specification item."""

    item_id: str
    kind: str
    test_path: str
    line_number: int
    test_hash: str | None


@dataclass(frozen=True)
class DriftRecord:
    """Discrepancy record between specification hash and test marker."""

    item_id: str
    kind: str
    spec_path: str
    spec_hash: str
    test_path: str
    line_number: int
    test_hash: str | None
    drift_type: str  # "HASH_MISMATCH" or "MISSING_TEST_HASH"


@dataclass(frozen=True, kw_only=True)
class HashSyncRecord:
    """Record of a single specification hash updated in-place."""

    item_id: str
    kind: str  # "feature" or "constraint"
    spec_path: str
    old_hash: str
    new_hash: str


def _extract_feature_description(*, feature_block: str) -> str:
    """Extract description paragraph from a feature block."""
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


def scan_specification_items(*, specs_dir: Path = SPECS_DIR, repo_root: Path = REPO_ROOT) -> dict[str, SpecItem]:
    """Scan all markdown files in specs_dir and collect declared items with their computed hashes."""
    items: dict[str, SpecItem] = {}
    if not specs_dir.is_dir():
        return items

    for spec_file in specs_dir.glob("**/*.md"):
        if spec_file.name == ".gitkeep":
            continue
        try:
            content = spec_file.read_text(encoding="utf-8")
        except Exception:
            continue

        try:
            rel_spec_path = spec_file.relative_to(repo_root).as_posix()
        except ValueError:
            rel_spec_path = spec_file.as_posix()
        feature_blocks = content.split("### F-")
        for block in feature_blocks[1:]:
            header_line = block.splitlines()[0]
            feature_id = f"F-{header_line.split(':')[0].strip()}"
            desc_text = _extract_feature_description(feature_block=block)
            computed_hash = compute_spec_hash(text=desc_text)
            items[feature_id] = SpecItem(
                item_id=feature_id,
                kind="feature",
                spec_path=rel_spec_path,
                spec_hash=computed_hash,
            )

        for line in content.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                con_id, _, desc_cell, _, _, _ = con_match.groups()
                con_hash = compute_spec_hash(text=desc_cell)
                items[con_id] = SpecItem(
                    item_id=con_id,
                    kind="constraint",
                    spec_path=rel_spec_path,
                    spec_hash=con_hash,
                )

    return items


def scan_test_markers(*, search_dirs: list[Path] | None = None, repo_root: Path = REPO_ROOT) -> list[MarkerRef]:
    """Scan test files for @pytest.mark.feature and @pytest.mark.constraint occurrences."""
    if search_dirs is None:
        search_dirs = [repo_root / "tests", repo_root / "demo_game" / "tests"]

    markers: list[MarkerRef] = []
    for base_dir in search_dirs:
        if not base_dir.is_dir():
            continue
        for test_file in base_dir.glob("**/*.py"):
            try:
                lines = test_file.read_text(encoding="utf-8", errors="replace").splitlines()
            except Exception:
                continue

            try:
                rel_test_path = test_file.relative_to(repo_root).as_posix()
            except ValueError:
                rel_test_path = test_file.as_posix()

            for idx, line in enumerate(lines, start=1):
                for match in TEST_MARKER_PATTERN.finditer(line):
                    kind, item_id, test_hash = match.groups()
                    markers.append(
                        MarkerRef(
                            item_id=item_id,
                            kind=kind,
                            test_path=rel_test_path,
                            line_number=idx,
                            test_hash=test_hash,
                        )
                    )

    return markers


def audit_spec_drift(
    *,
    spec_items: dict[str, SpecItem] | None = None,
    test_markers: list[MarkerRef] | None = None,
) -> list[DriftRecord]:
    """Compare specification items with test markers and return detected drift records."""
    if spec_items is None:
        spec_items = scan_specification_items()
    if test_markers is None:
        test_markers = scan_test_markers()

    drift_records: list[DriftRecord] = []
    for marker in test_markers:
        spec_item = spec_items.get(marker.item_id)
        if not spec_item:
            continue

        if not marker.test_hash:
            drift_records.append(
                DriftRecord(
                    item_id=marker.item_id,
                    kind=marker.kind,
                    spec_path=spec_item.spec_path,
                    spec_hash=spec_item.spec_hash,
                    test_path=marker.test_path,
                    line_number=marker.line_number,
                    test_hash=None,
                    drift_type="MISSING_TEST_HASH",
                )
            )
        elif marker.test_hash.lower() != spec_item.spec_hash.lower():
            drift_records.append(
                DriftRecord(
                    item_id=marker.item_id,
                    kind=marker.kind,
                    spec_path=spec_item.spec_path,
                    spec_hash=spec_item.spec_hash,
                    test_path=marker.test_path,
                    line_number=marker.line_number,
                    test_hash=marker.test_hash,
                    drift_type="HASH_MISMATCH",
                )
            )

    return drift_records


check_spec_drift = audit_spec_drift


def _find_feature_block_end(*, lines: list[str], start_idx: int) -> int:
    """Find the exclusive end index of a feature section starting at start_idx."""
    for next_idx in range(start_idx + 1, len(lines)):
        stripped = lines[next_idx].strip()
        if stripped.startswith("### ") or stripped.startswith("## "):
            return next_idx
    return len(lines)


def _sync_feature_block_hash(
    *,
    lines: list[str],
    updated_lines: list[str],
    start_idx: int,
    feature_id: str,
    rel_spec_path: str,
) -> HashSyncRecord | None:
    """Recompute and update the hash metadata line for a single feature block if stale."""
    block_end = _find_feature_block_end(lines=lines, start_idx=start_idx)
    block_text = "\n".join(lines[start_idx:block_end])
    expected_hash = compute_spec_hash(text=_extract_feature_description(feature_block=block_text))

    for meta_idx in range(start_idx + 1, block_end):
        meta_stripped = lines[meta_idx].strip()
        if meta_stripped and not meta_stripped.startswith("- "):
            return None
        hash_match = SYNC_FEATURE_HASH_LINE_PATTERN.match(lines[meta_idx])
        if not hash_match:
            continue
        old_hash = (hash_match.group(2) if hash_match.group(2) is not None else (hash_match.group(3) or "")).strip()
        if old_hash == expected_hash:
            return None
        updated_lines[meta_idx] = f"{hash_match.group(1)}`{expected_hash}`{hash_match.group(4)}"
        return HashSyncRecord(
            item_id=feature_id,
            kind="feature",
            spec_path=rel_spec_path,
            old_hash=old_hash,
            new_hash=expected_hash,
        )
    return None


def _sync_constraint_line_hash(
    *,
    line: str,
    rel_spec_path: str,
) -> tuple[str, HashSyncRecord | None]:
    """Recompute and update the hash column for a single constraint table row if stale."""
    con_match = SYNC_CONSTRAINT_ROW_PATTERN.match(line)
    if not con_match:
        return line, None
    con_id = con_match.group(2)
    desc_cell = con_match.group(3)
    old_hash = (con_match.group(4) if con_match.group(4) is not None else (con_match.group(5) or "")).strip()
    expected_hash = compute_spec_hash(text=desc_cell)
    if old_hash == expected_hash:
        return line, None
    new_line = f"{con_match.group(1)}`{expected_hash}`{con_match.group(6)}"
    record = HashSyncRecord(
        item_id=con_id,
        kind="constraint",
        spec_path=rel_spec_path,
        old_hash=old_hash,
        new_hash=expected_hash,
    )
    return new_line, record


def _sync_single_spec_file(*, spec_file: Path, repo_root: Path) -> list[HashSyncRecord]:
    """Recompute and update feature and constraint hashes in-place for one specification file.

    Args:
        spec_file: Path to the markdown specification document.
        repo_root: Repository root used to compute relative paths in sync records.

    Returns:
        List of HashSyncRecord entries for hashes updated in this file.
    """
    content = spec_file.read_text(encoding="utf-8")
    trailing_newline = content.endswith("\n")
    lines = content.splitlines()
    updated_lines = list(lines)

    try:
        rel_spec_path = spec_file.relative_to(repo_root).as_posix()
    except ValueError:
        rel_spec_path = spec_file.as_posix()

    updates: list[HashSyncRecord] = []
    for idx, line in enumerate(lines):
        feature_match = FEATURE_HEADER_PATTERN.match(line)
        if feature_match:
            record = _sync_feature_block_hash(
                lines=lines,
                updated_lines=updated_lines,
                start_idx=idx,
                feature_id=feature_match.group(1),
                rel_spec_path=rel_spec_path,
            )
            if record is not None:
                updates.append(record)
            continue

        new_line, con_record = _sync_constraint_line_hash(line=line, rel_spec_path=rel_spec_path)
        if con_record is not None:
            updated_lines[idx] = new_line
            updates.append(con_record)

    if updates:
        updated_content = "\n".join(updated_lines) + ("\n" if trailing_newline else "")
        spec_file.write_text(updated_content, encoding="utf-8", newline="\n")

    return updates


def sync_specification_hashes(*, target_path: Path = SPECS_DIR, repo_root: Path = REPO_ROOT) -> list[HashSyncRecord]:
    """Deterministically compute and update 5-character SHA-256 hashes in specification markdown files.

    Args:
        target_path: Single specification markdown file or directory to scan recursively.
        repo_root: Repository root used for relative path reporting.

    Returns:
        List of HashSyncRecord entries for all updated feature and constraint hashes.
    """
    if target_path.is_file():
        spec_files = [target_path]
    elif target_path.is_dir():
        spec_files = sorted(p for p in target_path.glob("**/*.md") if p.name != ".gitkeep")
    else:
        return []

    all_updates: list[HashSyncRecord] = []
    for spec_file in spec_files:
        all_updates.extend(_sync_single_spec_file(spec_file=spec_file, repo_root=repo_root))
    return all_updates


def main() -> int:
    """CLI entry point for check_spec_drift."""
    parser = argparse.ArgumentParser(description="Audit specification drift between specs and test markers.")
    parser.add_argument("--json", action="store_true", help="Output report in structured JSON format.")
    parser.add_argument(
        "--sync-hashes",
        nargs="?",
        const=str(SPECS_DIR),
        default=None,
        metavar="PATH",
        help="Compute and update 5-character SHA-256 spec hashes in-place for a spec file or directory.",
    )
    args = parser.parse_args()

    if args.sync_hashes is not None:
        target = Path(args.sync_hashes)
        updates = sync_specification_hashes(target_path=target)
        if args.json:
            sync_data: dict[str, Any] = {
                "target": target.as_posix(),
                "updated_count": len(updates),
                "updated_items": [asdict(u) for u in updates],
            }
            print(json.dumps(sync_data, indent=2))
            return 0
        if not updates:
            print("[OK] All specification hashes are already up to date.")
            return 0
        print(f"[SYNC] Updated {len(updates)} specification hash(es):")
        for record in updates:
            print(f"  - [{record.item_id}] {record.spec_path} ('{record.old_hash}' -> '{record.new_hash}')")
        return 0

    spec_items = scan_specification_items()
    test_markers = scan_test_markers()
    drift = audit_spec_drift(spec_items=spec_items, test_markers=test_markers)

    if args.json:
        data: dict[str, Any] = {
            "total_specs": len(spec_items),
            "total_test_markers": len(test_markers),
            "drift_count": len(drift),
            "drift_items": [asdict(d) for d in drift],
        }
        print(json.dumps(data, indent=2))
        return 0

    print("=" * 60)
    print("  SPECIFICATION DRIFT AUDIT REPORT")
    print("=" * 60)
    print(f"Declared Specs: {len(spec_items)} | Test Markers: {len(test_markers)}")
    if not drift:
        print("[OK] No specification drift detected. All test markers match specification hashes.")
        print("=" * 60)
        return 0

    print(f"[WARN] Detected {len(drift)} test marker(s) with hash drift or missing hashes:")
    for record in drift:
        if record.drift_type == "HASH_MISMATCH":
            print(
                f"  - [{record.item_id}] {record.test_path}:{record.line_number} "
                f"(test hash '{record.test_hash}' != spec hash '{record.spec_hash}')"
            )
        else:
            print(
                f"  - [{record.item_id}] {record.test_path}:{record.line_number} "
                f"(missing hash marker, spec hash is '{record.spec_hash}')"
            )
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
