"""Compliance tests for context-bounded specification documents (DOC-SPC-001, DOC-SPC-002, DOC-SPC-003)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

from tests.support.paths import REPO_ROOT

SPECS_DIR = REPO_ROOT / "docs" / "product" / "specs"
ALLOWED_DOMAINS = {"dsn", "fw", "game"}
VALID_STATUSES = {"DRAFT", "DEFINED", "IMPLEMENTED", "RETIRED"}

pytestmark = pytest.mark.spec_compliance
FEATURE_HEADER_PATTERN = re.compile(r"^###\s+(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-(\d{3})):\s*(.+)$")
CONSTRAINT_ROW_PATTERN = re.compile(
    r"^\|\s*`?(F-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}-C-(\d{3}))`?\s*\|\s*([^|]+)\|\s*`?([A-Z]+)`?\s*\|\s*`?(true|false)`?\s*\|"
)
TESTED_ATTR_PATTERN = re.compile(r"^\s*-\s*\*\*Tested:\*\*\s*(true|false)\s*$", re.MULTILINE | re.IGNORECASE)
STATUS_ATTR_PATTERN = re.compile(
    r"^\s*-\s*\*\*Status:\*\*\s*(DRAFT|DEFINED|IMPLEMENTED|RETIRED)\s*$", re.MULTILINE | re.IGNORECASE
)
REFERENCE_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _collect_spec_files() -> list[Path]:
    """Return all markdown files under docs/product/specs/ excluding .gitkeep."""
    if not SPECS_DIR.is_dir():
        return []
    return [p for p in SPECS_DIR.glob("**/*.md") if p.is_file() and p.name != ".gitkeep"]


def _extract_frontmatter(content: str) -> tuple[dict[str, Any], str]:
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


@pytest.mark.compliance("DOC-SPC-001-C-01")
def test_spec_document_placement_and_naming() -> None:
    """Validate that every spec file is placed in an allowed domain folder and named <CONTEXT_ID>.md."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        rel_path = spec_file.relative_to(SPECS_DIR)
        domain = rel_path.parts[0]
        assert domain in ALLOWED_DOMAINS, (
            f"Spec file '{spec_file.relative_to(REPO_ROOT)}' is in '{domain}', "
            f"which is not an allowed domain folder: {sorted(ALLOWED_DOMAINS)}"
        )
        assert len(rel_path.parts) == 2, (
            f"Spec file '{spec_file.relative_to(REPO_ROOT)}' has nested directories. "
            f"Keep domain folders flat: docs/product/specs/<domain>/<CONTEXT_ID>.md"
        )
        expected_name = spec_file.stem
        assert expected_name.isupper(), (
            f"Spec file '{spec_file.name}' must be entirely uppercase matching its ContextID."
        )


@pytest.mark.compliance("DOC-SPC-001-C-02")
def test_spec_document_frontmatter() -> None:
    """Validate that every spec file has valid frontmatter matching its filename and context_id."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        frontmatter, _ = _extract_frontmatter(content)
        context_id = spec_file.stem

        assert frontmatter, f"Spec file '{spec_file.relative_to(REPO_ROOT)}' is missing valid YAML frontmatter."
        assert frontmatter.get("id") == f"SPEC-{context_id}", (
            f"Frontmatter 'id' in '{spec_file.name}' must be 'SPEC-{context_id}', got: {frontmatter.get('id')}"
        )
        assert frontmatter.get("context_id") == context_id, (
            f"Frontmatter 'context_id' in '{spec_file.name}' must be '{context_id}', "
            f"got: {frontmatter.get('context_id')}"
        )
        assert frontmatter.get("title"), f"Frontmatter 'title' is missing or empty in '{spec_file.name}'."
        doc_status = frontmatter.get("status")
        assert doc_status in {"DRAFT", "ACTIVE", "DEPRECATED"}, (
            f"Frontmatter 'status' in '{spec_file.name}' must be DRAFT, ACTIVE, or DEPRECATED, got: '{doc_status}'"
        )


@pytest.mark.compliance("DOC-SPC-002-C-01")
def test_spec_feature_and_constraint_hierarchy() -> None:
    """Validate that all features share the document context_id and have ascending sequence."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        context_id = spec_file.stem
        _, body = _extract_frontmatter(content)

        lines = body.splitlines()
        feature_seqs: list[int] = []
        current_feature_id: str | None = None
        constraint_seqs: list[int] = []

        for line in lines:
            feat_match = FEATURE_HEADER_PATTERN.match(line)
            if feat_match:
                feat_id, seq_str, _ = feat_match.groups()
                expected_prefix = f"F-{context_id}-"
                assert feat_id.startswith(expected_prefix), (
                    f"Feature '{feat_id}' in '{spec_file.name}' does not match document context '{context_id}'."
                )
                seq_num = int(seq_str)
                if feature_seqs:
                    assert seq_num > feature_seqs[-1], (
                        f"Feature '{feat_id}' in '{spec_file.name}' is not in ascending order "
                        f"(previous: {feature_seqs[-1]}, current: {seq_num})."
                    )
                feature_seqs.append(seq_num)
                current_feature_id = feat_id
                constraint_seqs = []
                continue

            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                con_id, c_seq_str, _, _, _ = con_match.groups()
                assert current_feature_id is not None, (
                    f"Constraint '{con_id}' found outside of a Feature block in '{spec_file.name}'."
                )
                expected_con_prefix = f"{current_feature_id}-C-"
                assert con_id.startswith(expected_con_prefix), (
                    f"Constraint '{con_id}' must belong to current feature '{current_feature_id}'."
                )
                c_seq = int(c_seq_str)
                if constraint_seqs:
                    assert c_seq > constraint_seqs[-1], (
                        f"Constraint '{con_id}' in '{spec_file.name}' is not in ascending order."
                    )
                constraint_seqs.append(c_seq)


@pytest.mark.compliance("DOC-SPC-002-C-02")
def test_spec_feature_and_constraint_statuses() -> None:
    """Validate that all feature and constraint statuses are allowed values."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = _extract_frontmatter(content)

        for line in body.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                _, _, _, status_str, _ = con_match.groups()
                assert status_str in VALID_STATUSES, (
                    f"Constraint status '{status_str}' in '{spec_file.name}' is invalid. Allowed: {VALID_STATUSES}"
                )


@pytest.mark.compliance("DOC-SPC-003-C-01")
def test_implemented_requires_tested_true() -> None:
    """Validate that status: IMPLEMENTED strictly enforces tested: true."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = _extract_frontmatter(content)

        # Check features
        feature_blocks = body.split("### F-")
        for block in feature_blocks[1:]:
            header_line = block.splitlines()[0]
            feature_id = f"F-{header_line.split(':')[0].strip()}"
            status_match = STATUS_ATTR_PATTERN.search(block)
            tested_match = TESTED_ATTR_PATTERN.search(block)

            if status_match and status_match.group(1).upper() == "IMPLEMENTED":
                assert tested_match, (
                    f"Feature '{feature_id}' in '{spec_file.name}' is IMPLEMENTED but missing '**Tested:**' attribute."
                )
                assert tested_match.group(1).lower() == "true", (
                    f"Feature '{feature_id}' in '{spec_file.name}' is IMPLEMENTED but tested is not 'true'."
                )

        # Check constraints table rows
        for line in body.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                con_id, _, _, status_str, tested_str = con_match.groups()
                if status_str.upper() == "IMPLEMENTED":
                    assert tested_str.lower() == "true", (
                        f"Constraint '{con_id}' in '{spec_file.name}' is IMPLEMENTED but tested is not 'true'."
                    )


@pytest.mark.compliance("DOC-SPC-003-C-02")
def test_tested_items_have_matching_pytest_markers() -> None:
    """Validate that all items marked tested: true have at least one @pytest.mark.feature / constraint in tests/."""
    spec_files = _collect_spec_files()
    items_to_verify: list[tuple[str, str, Path]] = []  # (kind, id, file)

    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = _extract_frontmatter(content)

        feature_blocks = body.split("### F-")
        for block in feature_blocks[1:]:
            header_line = block.splitlines()[0]
            feature_id = f"F-{header_line.split(':')[0].strip()}"
            tested_match = TESTED_ATTR_PATTERN.search(block)
            if tested_match and tested_match.group(1).lower() == "true":
                items_to_verify.append(("feature", feature_id, spec_file))

        for line in body.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                con_id, _, _, _, tested_str = con_match.groups()
                if tested_str.lower() == "true":
                    items_to_verify.append(("constraint", con_id, spec_file))

    if not items_to_verify:
        return

    # Scan test files for markers
    tests_dir = REPO_ROOT / "tests"
    all_test_content: list[str] = [p.read_text(encoding="utf-8", errors="replace") for p in tests_dir.glob("**/*.py")]
    aggregated_tests = "\n".join(all_test_content)

    for kind, item_id, spec_file in items_to_verify:
        pattern = rf'@pytest\.mark\.{kind}\(\s*["\']{re.escape(item_id)}["\']\s*\)'
        assert re.search(pattern, aggregated_tests), (
            f"Item '{item_id}' ({kind}) in '{spec_file.relative_to(REPO_ROOT)}' is marked tested: true, "
            f'but no matching test marker `@pytest.mark.{kind}("{item_id}")` was found under tests/.'
        )


@pytest.mark.compliance("DOC-SPC-003-C-03")
def test_spec_references_resolve() -> None:
    """Validate that reference links in feature blocks resolve to document anchors or repository files."""
    spec_files = _collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        for match in REFERENCE_LINK_PATTERN.finditer(content):
            _, target = match.groups()
            if target.startswith("#"):
                anchor = target[1:].lower().replace(" ", "-")
                # Look for markdown header or explicit anchor
                assert anchor in content.lower(), (
                    f"Anchor reference '{target}' in '{spec_file.name}' could not be resolved in the document."
                )
            elif not target.startswith("http://") and not target.startswith("https://"):
                # Relative file path
                target_path = (spec_file.parent / target).resolve()
                assert target_path.exists(), f"File reference '{target}' in '{spec_file.name}' does not exist on disk."
