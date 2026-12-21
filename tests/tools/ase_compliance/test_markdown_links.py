"""Isolated unit tests for built-in rule DOC-GEN-004 (MarkdownRelativeLinkRule)."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.markdown_links import MarkdownRelativeLinkRule
from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.rule import LifecycleStage, Severity


def test_doc_gen_004_metadata_and_builtin_namespace_registration() -> None:
    """Verify DOC-GEN-004 metadata and built-in namespace registration contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=MarkdownRelativeLinkRule, is_builtin=True)

    rule = MarkdownRelativeLinkRule()
    assert rule.metadata.id == "DOC-GEN-004"
    assert rule.metadata.category == "docs"
    assert rule.metadata.default_severity == Severity.ERROR
    assert rule.metadata.stages == (LifecycleStage.QA,)
    assert [c.id for c in rule.metadata.checks] == ["DOC-GEN-004-C-01"]


def test_doc_gen_004_applies_to_living_docs_and_excludes_lifecycle_folders(tmp_path: Path) -> None:
    """Verify applies_to targets README.md and living docs/ while excluding lifecycle folders."""
    rule = MarkdownRelativeLinkRule()

    assert rule.applies_to(file_path=tmp_path / "README.md") is True
    assert rule.applies_to(file_path=tmp_path / "docs" / "user" / "framework" / "guide.md") is True
    assert rule.applies_to(file_path=tmp_path / "docs" / "product" / "specs" / "fw" / "FW-CLI.md") is True
    assert rule.applies_to(file_path=tmp_path / "docs" / "domain" / "glossary.md") is True

    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "tasks" / "planned" / "TASK-001.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "tasks" / "active" / "TASK-002.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "tasks" / "archive" / "TASK-003.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "specs" / "archive" / "SPEC-001.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "reports" / "audit.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "engineering" / "templates" / "task_template.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "IdeasGathering" / "notes.md") is False
    assert rule.applies_to(file_path=tmp_path / "src" / "pacframework" / "notes.md") is False
    assert rule.applies_to(file_path=tmp_path / "docs" / "user" / "guide.txt") is False


def test_doc_gen_004_detects_broken_relative_links_and_images(tmp_path: Path) -> None:
    """Verify broken relative links and image links emit exact line/column violations."""
    doc_dir = tmp_path / "docs" / "user" / "framework"
    doc_dir.mkdir(parents=True)
    guide = doc_dir / "cli.md"
    guide.write_text(
        "# CLI Guide\n"
        "\n"
        "See [Broken Spec](../../product/specs/fw/FW-CLI.md) for details.\n"
        "![Missing Diagram](./images/missing.png)\n",
        encoding="utf-8",
        newline="\n",
    )

    rule = MarkdownRelativeLinkRule()
    violations = rule.check_text(context=FileContext.from_file(path=guide))

    assert len(violations) == 2
    assert violations[0].rule_id == "DOC-GEN-004"
    assert violations[0].line == 3
    assert violations[0].column == 5
    assert "../../product/specs/fw/FW-CLI.md" in violations[0].message

    assert violations[1].rule_id == "DOC-GEN-004"
    assert violations[1].line == 4
    assert violations[1].column == 1
    assert "./images/missing.png" in violations[1].message


def test_doc_gen_004_accepts_valid_relative_links_with_fragments_queries_titles_and_dirs(tmp_path: Path) -> None:
    """Verify valid relative file/dir links with #fragment, ?query, titles, and angle brackets pass."""
    specs_dir = tmp_path / "docs" / "product" / "specs" / "fw"
    specs_dir.mkdir(parents=True)
    (specs_dir / "FW-CLI.md").write_text("# FW-CLI\n", encoding="utf-8", newline="\n")
    (specs_dir / "my guide.md").write_text("# My Guide\n", encoding="utf-8", newline="\n")

    guide_dir = tmp_path / "docs" / "user" / "framework"
    guide_dir.mkdir(parents=True)
    guide = guide_dir / "cli.md"
    guide.write_text(
        "# CLI Guide\n"
        "- [Spec](../../product/specs/fw/FW-CLI.md)\n"
        "- [Spec Section](../../product/specs/fw/FW-CLI.md#commands)\n"
        "- [Spec Query](../../product/specs/fw/FW-CLI.md?raw=1#top)\n"
        '- [With Title](../../product/specs/fw/FW-CLI.md "CLI Spec")\n'
        "- [Angle Path](<../../product/specs/fw/my guide.md>)\n"
        "- [Encoded Space](../../product/specs/fw/my%20guide.md)\n"
        "- [Directory](../../product/specs/fw/)\n",
        encoding="utf-8",
        newline="\n",
    )

    rule = MarkdownRelativeLinkRule()
    assert rule.check_text(context=FileContext.from_file(path=guide)) == []


def test_doc_gen_004_ignores_external_schemes_anchors_fenced_and_inline_code(tmp_path: Path) -> None:
    """Verify external URLs, anchors, fenced code blocks, and inline code spans do not trigger."""
    guide_dir = tmp_path / "docs" / "user"
    guide_dir.mkdir(parents=True)
    guide = guide_dir / "overview.md"
    guide.write_text(
        "# Overview\n"
        "- [External](https://example.com/missing.md)\n"
        "- [HTTP](http://example.com/missing.md)\n"
        "- [Mail](mailto:dev@example.com)\n"
        "- [File URI](file:///c:/nonexistent/file.md)\n"
        "- [Anchor](#overview)\n"
        "- Inline code `[Fake](does/not/exist.md)` should be ignored.\n"
        "\n"
        "```markdown\n"
        "[Inside Backtick Fence](does/not/exist.md)\n"
        "```\n"
        "\n"
        "~~~markdown\n"
        "[Inside Tilde Fence](also/missing.md)\n"
        "~~~\n",
        encoding="utf-8",
        newline="\n",
    )

    rule = MarkdownRelativeLinkRule()
    assert rule.check_text(context=FileContext.from_file(path=guide)) == []
