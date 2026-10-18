"""Compliance tests for specification document location, naming, and frontmatter (DOC-SPC-001)."""

from __future__ import annotations

import pytest

from tests.compliance.document.test_spec_support import (
    ALLOWED_DOMAINS,
    SPECS_DIR,
    collect_spec_files,
    extract_frontmatter,
)
from tests.support.paths import REPO_ROOT

pytestmark = pytest.mark.spec_compliance


@pytest.mark.compliance("DOC-SPC-001-C-01")
def test_spec_document_placement_and_naming() -> None:
    """Validate that every spec file is placed in an allowed domain folder and named <CONTEXT_ID>.md."""
    spec_files = collect_spec_files()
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
    spec_files = collect_spec_files()
    for spec_file in spec_files:
        content = spec_file.read_text(encoding="utf-8")
        frontmatter, _ = extract_frontmatter(content=content)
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
