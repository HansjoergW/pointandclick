"""Compliance tests for specification traceability and reference resolution (DOC-SPC-003)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.compliance.document.test_spec_support import (
    CONSTRAINT_ROW_PATTERN,
    REFERENCE_LINK_PATTERN,
    STATUS_ATTR_PATTERN,
    TESTED_ATTR_PATTERN,
    collect_spec_files,
    extract_frontmatter,
)
from tests.support.paths import REPO_ROOT

pytestmark = pytest.mark.spec_compliance


@pytest.mark.compliance("DOC-SPC-003-C-01")
def test_implemented_requires_tested_true() -> None:
    """Validate that status: IMPLEMENTED strictly enforces tested: true."""
    spec_files = collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = extract_frontmatter(content=content)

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
                con_id, _, _, status_str, tested_str, _ = con_match.groups()
                if status_str.upper() == "IMPLEMENTED":
                    assert tested_str.lower() == "true", (
                        f"Constraint '{con_id}' in '{spec_file.name}' is IMPLEMENTED but tested is not 'true'."
                    )


@pytest.mark.compliance("DOC-SPC-003-C-02")
def test_tested_items_have_matching_pytest_markers() -> None:
    """Validate that all items marked tested: true have at least one @pytest.mark.feature / constraint in tests/."""
    spec_files = collect_spec_files()
    items_to_verify: list[tuple[str, str, Path]] = []  # (kind, id, file)

    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = extract_frontmatter(content=content)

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
                con_id, _, _, _, tested_str, _ = con_match.groups()
                if tested_str.lower() == "true":
                    items_to_verify.append(("constraint", con_id, spec_file))

    if not items_to_verify:
        return

    # Scan test files for markers
    tests_dir = REPO_ROOT / "tests"
    all_test_content: list[str] = [p.read_text(encoding="utf-8", errors="replace") for p in tests_dir.glob("**/*.py")]
    aggregated_tests = "\n".join(all_test_content)

    missing_items: list[str] = []
    for kind, item_id, spec_file in items_to_verify:
        pattern = rf'@pytest\.mark\.{kind}\(\s*["\']{re.escape(item_id)}["\']'
        if not re.search(pattern, aggregated_tests):
            missing_items.append(
                f"- [{spec_file.relative_to(REPO_ROOT)}] Item '{item_id}' ({kind}): "
                f'expected `@pytest.mark.{kind}("{item_id}")`'
            )

    assert not missing_items, (
        f"Found {len(missing_items)} item(s) marked tested: true without matching pytest markers:\n"
        + "\n".join(missing_items)
    )


@pytest.mark.compliance("DOC-SPC-003-C-03")
def test_spec_references_resolve() -> None:
    """Validate that reference links in feature blocks resolve to document anchors or repository files."""
    spec_files = collect_spec_files()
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
