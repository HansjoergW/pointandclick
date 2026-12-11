"""Unit tests for P-DOC-SPC-001 SpecificationDocumentRule."""

from pathlib import Path

from rules.compliance.spec.spec_rules import (
    SpecFeatureDescriptionRule,
    SpecHashIntegrityRule,
    SpecificationDocumentRule,
)

from tools.ase_compliance.builtin_rules.docs.doc_rules import SpecTestCoverageRule
from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.governance.spec.hasher import compute_spec_hash


def test_spec_rule_clean_passes() -> None:
    rule = SpecificationDocumentRule()
    content = """---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: Scene Canvas
type: specification
status: active
---
# Specification
"""
    path = Path("docs/product/specs/dsn/DSN-CANVAS.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    assert not rule.check_text(context=context)


def test_spec_rule_detects_lowercase_name() -> None:
    rule = SpecificationDocumentRule()
    content = """---
id: SPEC-dsn-canvas
title: Scene Canvas
---
# Specification
"""
    path = Path("docs/product/specs/dsn/dsn-canvas.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    violations = rule.check_text(context=context)
    assert any("entirely uppercase" in v.message for v in violations)


def test_spec_rule_detects_invalid_domain() -> None:
    rule = SpecificationDocumentRule()
    content = """---
id: SPEC-FOO
title: Foo
---
# Specification
"""
    path = Path("docs/product/specs/unknown_domain/FOO.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    violations = rule.check_text(context=context)
    assert any("allowed spec domains" in v.message for v in violations)


def test_spec_test_coverage_rule_clean_passes() -> None:
    rule = SpecTestCoverageRule()
    content = """### Feature 1
- **Status:** IMPLEMENTED
- **Tested:** true

| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| C1 | Desc | IMPLEMENTED | true | abc |
| C2 | Desc | DEFINED | false | def |
"""
    path = Path("docs/product/specs/dsn/DSN-CANVAS.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    assert not rule.check_text(context=context)


def test_spec_test_coverage_rule_detects_untested_implemented_feature() -> None:
    rule = SpecTestCoverageRule()
    content = """### Feature 1
- **Status:** IMPLEMENTED
- **Tested:** false
"""
    path = Path("docs/product/specs/dsn/DSN-CANVAS.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    violations = rule.check_text(context=context)
    assert len(violations) == 1
    assert violations[0].rule_id == "DOC-SPC-005"


def test_spec_feature_description_rule_passes_for_plain_prose() -> None:
    """Verify SpecFeatureDescriptionRule passes when Feature has plain prose description."""
    rule = SpecFeatureDescriptionRule()
    content = """### F-DSN-TEST-001: Valid Feature
- **Status:** `DEFINED`
- **Hash:** `a1b2c`

Valid plain prose description.
"""
    ctx = FileContext(file_path=Path("docs/product/specs/dsn/DSN-TEST.md"), content=content, lines=content.splitlines())
    assert rule.check_text(context=ctx) == []


def test_spec_feature_description_rule_flags_bullet_and_empty_description() -> None:
    """Verify SpecFeatureDescriptionRule flags '- **Description:**' bullets and empty descriptions."""
    rule = SpecFeatureDescriptionRule()
    content = """### F-DSN-TEST-001: Bullet Feature
- **Status:** `DEFINED`
- **Description:** Should be plain prose.

### F-DSN-TEST-002: Empty Feature
- **Status:** `DEFINED`
- **Hash:** `e3b0c`
"""
    ctx = FileContext(file_path=Path("docs/product/specs/dsn/DSN-TEST.md"), content=content, lines=content.splitlines())
    violations = rule.check_text(context=ctx)
    assert len(violations) == 2
    assert violations[0].rule_id == "P-DOC-SPC-004"
    assert "F-DSN-TEST-001" in violations[0].message
    assert violations[1].rule_id == "P-DOC-SPC-004"
    assert "F-DSN-TEST-002" in violations[1].message


def test_spec_test_coverage_rule_detects_untested_implemented_constraint_row() -> None:
    rule = SpecTestCoverageRule()
    content = """| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| C1 | Desc | IMPLEMENTED | false | abc |
"""
    path = Path("docs/product/specs/fw/FW-LPC-CLI.md")
    context = FileContext(file_path=path, content=content, lines=content.splitlines())
    violations = rule.check_text(context=context)
    assert len(violations) == 1
    assert violations[0].rule_id == "DOC-SPC-005"


def test_spec_hash_integrity_rule_passes_when_hash_matches() -> None:
    """Verify SpecHashIntegrityRule passes when Feature Hash matches computed hash."""
    desc = "Valid feature description."
    expected = compute_spec_hash(text=desc)
    rule = SpecHashIntegrityRule()
    content = f"""### F-DSN-TEST-001: Valid Feature
- **Status:** `DEFINED`
- **Tested:** `false`
- **Hash:** `{expected}`
{desc}
"""
    ctx = FileContext(file_path=Path("docs/product/specs/dsn/DSN-TEST.md"), content=content, lines=content.splitlines())
    assert rule.check_text(context=ctx) == []


def test_spec_hash_integrity_rule_detects_pending_and_mismatch() -> None:
    """Verify SpecHashIntegrityRule flags pending hashes and mismatched hashes."""
    rule = SpecHashIntegrityRule()
    content = """### F-DSN-TEST-001: Pending Feature
- **Status:** `DEFINED`
- **Hash:** `pending`
Some description.

### F-DSN-TEST-002: Stale Feature
- **Status:** `DEFINED`
- **Hash:** `deadbeef`
Changed description.
"""
    ctx = FileContext(file_path=Path("docs/product/specs/dsn/DSN-TEST.md"), content=content, lines=content.splitlines())
    violations = rule.check_text(context=ctx)
    assert len(violations) == 2
    assert "F-DSN-TEST-001" in violations[0].message
    assert "F-DSN-TEST-002" in violations[1].message


def test_spec_hash_integrity_rule_checks_constraint_rows() -> None:
    """Verify SpecHashIntegrityRule validates Constraint table row hashes."""
    desc = "Valid constraint description."
    expected = compute_spec_hash(text=desc)
    rule = SpecHashIntegrityRule()
    content = f"""| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-TEST-001-C-001` | {desc} | `DEFINED` | `false` | `{expected}` |
| `F-DSN-TEST-001-C-002` | Pending constraint. | `DEFINED` | `false` | `pending` |
"""
    ctx = FileContext(file_path=Path("docs/product/specs/dsn/DSN-TEST.md"), content=content, lines=content.splitlines())
    violations = rule.check_text(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DOC-SPC-003"
    assert "F-DSN-TEST-001-C-002" in violations[0].message
