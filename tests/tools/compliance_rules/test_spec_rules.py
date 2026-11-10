"""Unit tests for DOC-SPC-001 SpecificationDocumentRule."""

from pathlib import Path

from rules.compliance.spec.spec_rules import SpecificationDocumentRule

from tools.ase_compliance.core.context import FileContext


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
