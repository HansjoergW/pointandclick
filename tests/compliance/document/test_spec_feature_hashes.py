"""Compliance tests for feature hierarchy, statuses, and content hashing (DOC-SPC-002)."""

from __future__ import annotations

import pytest
from scripts.spec_hash import compute_spec_hash

from tests.compliance.document.test_spec_support import (
    CONSTRAINT_ROW_PATTERN,
    FEATURE_HEADER_PATTERN,
    HASH_ATTR_PATTERN,
    VALID_STATUSES,
    collect_spec_files,
    extract_feature_description,
    extract_frontmatter,
)

pytestmark = pytest.mark.spec_compliance


@pytest.mark.compliance("DOC-SPC-002-C-01")
def test_spec_feature_and_constraint_hierarchy() -> None:
    """Validate that all features share the document context_id and have ascending sequence."""
    spec_files = collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        context_id = spec_file.stem
        _, body = extract_frontmatter(content=content)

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
                con_id, c_seq_str, _, _, _, _ = con_match.groups()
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
    spec_files = collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = extract_frontmatter(content=content)

        for line in body.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                _, _, _, status_str, _, _ = con_match.groups()
                assert status_str in VALID_STATUSES, (
                    f"Constraint status '{status_str}' in '{spec_file.name}' is invalid. Allowed: {VALID_STATUSES}"
                )


@pytest.mark.compliance("DOC-SPC-002-C-05")
def test_spec_feature_and_constraint_hashes_match_content() -> None:
    """Validate that feature and constraint hashes in markdown match computed 5-char SHA-256."""
    spec_files = collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        _, body = extract_frontmatter(content=content)

        # Check features
        feature_blocks = body.split("### F-")
        for block in feature_blocks[1:]:
            header_line = block.splitlines()[0]
            feature_id = f"F-{header_line.split(':')[0].strip()}"
            hash_match = HASH_ATTR_PATTERN.search(block)
            assert hash_match, f"Feature '{feature_id}' in '{spec_file.name}' is missing '**Hash:**' attribute."
            declared_hash = hash_match.group(1).lower()

            desc_text = extract_feature_description(feature_block=block)
            computed_hash = compute_spec_hash(text=desc_text)
            assert declared_hash == computed_hash, (
                f"Feature '{feature_id}' in '{spec_file.name}' has hash '{declared_hash}', "
                f"but computed hash of description is '{computed_hash}'."
            )

        # Check constraints table rows
        for line in body.splitlines():
            con_match = CONSTRAINT_ROW_PATTERN.match(line)
            if con_match:
                con_id, _, desc_cell, _, _, declared_con_hash = con_match.groups()
                computed_con_hash = compute_spec_hash(text=desc_cell)
                assert declared_con_hash.lower() == computed_con_hash, (
                    f"Constraint '{con_id}' in '{spec_file.name}' has hash '{declared_con_hash}', "
                    f"but computed hash of description is '{computed_con_hash}'."
                )
