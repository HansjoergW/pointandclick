"""Unit tests for GuidelineFreshnessRule (DOC-GDL-001) and render_category_guidelines."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.guideline_freshness import (
    REGEN_COMMAND,
    GuidelineFreshnessRule,
)
from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.engine import ComplianceEngine
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.reporter import DiagnosticReporter
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity


class _SampleDocsRule(BaseRule):
    metadata = RuleMetadata(
        id="DOC-SAMPLE-001",
        title="Sample Docs Rule",
        description="Sample rule for guideline freshness tests.",
        category="docs",
        default_severity=Severity.ERROR,
    )


class _SampleCodeRule(BaseRule):
    metadata = RuleMetadata(
        id="CDE-SAMPLE-001",
        title="Sample Code Rule",
        description="Sample code rule for guideline freshness tests.",
        category="code",
        default_severity=Severity.ERROR,
    )


class _SampleProjectCodeRule(BaseRule):
    metadata = RuleMetadata(
        id="P-CDE-SAMPLE-002",
        title="Sample Project Code Rule",
        description="Sample project-specific code rule.",
        category="code",
        default_severity=Severity.ERROR,
    )


def _write_synced_guidelines(*, workspace: Path, rules: list[BaseRule]) -> Path:
    guidelines_dir = workspace / "docs" / "engineering" / "guidelines"
    guidelines_dir.mkdir(parents=True, exist_ok=True)
    (guidelines_dir / "README.md").write_text("# Guidelines Index\n", encoding="utf-8", newline="\n")
    rendered = DiagnosticReporter.render_category_guidelines(rules=rules)
    for filename, content in rendered.items():
        (guidelines_dir / filename).write_text(content, encoding="utf-8", newline="\n")
    return guidelines_dir


def test_guideline_freshness_passes_when_synchronized(tmp_path: Path) -> None:
    """Zero violations when docs/engineering/guidelines/*.md match rendered output."""
    rules: list[BaseRule] = [_SampleDocsRule(), _SampleCodeRule()]
    _write_synced_guidelines(workspace=tmp_path, rules=rules)

    rule = GuidelineFreshnessRule()
    ctx = ProjectContext.from_workspace(workspace_root=tmp_path, active_rules=rules)
    assert rule.check_project(context=ctx) == []


def test_guideline_freshness_detects_missing_file(tmp_path: Path) -> None:
    """Flags missing category guideline files with DOC-GDL-001-C-01."""
    rules: list[BaseRule] = [_SampleDocsRule(), _SampleCodeRule()]
    guidelines_dir = _write_synced_guidelines(workspace=tmp_path, rules=rules)
    (guidelines_dir / "code.md").unlink()

    rule = GuidelineFreshnessRule()
    ctx = ProjectContext.from_workspace(workspace_root=tmp_path, active_rules=rules)
    violations = rule.check_project(context=ctx)

    assert len(violations) == 1
    assert violations[0].rule_id == "DOC-GDL-001"
    assert "DOC-GDL-001-C-01" in violations[0].message
    assert "code.md" in violations[0].message
    assert violations[0].suggestion is not None
    assert REGEN_COMMAND in violations[0].suggestion


def test_guideline_freshness_detects_stale_content(tmp_path: Path) -> None:
    """Flags modified/outdated category guideline files with DOC-GDL-001-C-02."""
    rules: list[BaseRule] = [_SampleDocsRule()]
    guidelines_dir = _write_synced_guidelines(workspace=tmp_path, rules=rules)
    (guidelines_dir / "docs.md").write_text("# Stale docs\n", encoding="utf-8", newline="\n")

    rule = GuidelineFreshnessRule()
    ctx = ProjectContext.from_workspace(workspace_root=tmp_path, active_rules=rules)
    violations = rule.check_project(context=ctx)

    assert len(violations) == 1
    assert violations[0].rule_id == "DOC-GDL-001"
    assert "DOC-GDL-001-C-02" in violations[0].message
    assert "docs.md" in violations[0].message


def test_guideline_freshness_detects_orphaned_file_and_ignores_readme(tmp_path: Path) -> None:
    """Flags extra category .md files with DOC-GDL-001-C-03 while ignoring README.md."""
    rules: list[BaseRule] = [_SampleDocsRule()]
    guidelines_dir = _write_synced_guidelines(workspace=tmp_path, rules=rules)
    (guidelines_dir / "obsolete.md").write_text("# Old category\n", encoding="utf-8", newline="\n")

    rule = GuidelineFreshnessRule()
    ctx = ProjectContext.from_workspace(workspace_root=tmp_path, active_rules=rules)
    violations = rule.check_project(context=ctx)

    assert len(violations) == 1
    assert violations[0].rule_id == "DOC-GDL-001"
    assert "DOC-GDL-001-C-03" in violations[0].message
    assert "obsolete.md" in violations[0].message


def test_engine_passes_all_registered_rules_even_when_single_rule_filtered(tmp_path: Path) -> None:
    """Running only GuidelineFreshnessRule via ComplianceEngine still sees all registered rules."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=_SampleDocsRule, is_builtin=True)
    registry.register_rule_class(rule_cls=_SampleCodeRule, is_builtin=True)
    registry.register_rule_class(rule_cls=GuidelineFreshnessRule, is_builtin=True)

    _write_synced_guidelines(workspace=tmp_path, rules=list(registry.rules.values()))

    engine = ComplianceEngine(
        workspace_root=tmp_path,
        registry=registry,
        config=ComplianceConfig(),
    )
    filtered = registry.filter_rules(rule_ids=["DOC-GDL-001"])
    violations = engine.run_checks(targets=[tmp_path], rules=filtered)
    assert violations == []


def test_render_category_guidelines_splits_builtin_and_project_sections() -> None:
    """Mixed categories render both Built-in and Project subsections; single-origin omits empty ones."""
    rules: list[BaseRule] = [_SampleDocsRule(), _SampleCodeRule(), _SampleProjectCodeRule()]
    rendered = DiagnosticReporter.render_category_guidelines(rules=rules)

    code_md = rendered["code.md"]
    assert "## Built-in Framework Rules" in code_md
    assert "### CDE-SAMPLE-001 Sample Code Rule" in code_md
    assert "## Project-Specific Rules" in code_md
    assert "### P-CDE-SAMPLE-002 Sample Project Code Rule" in code_md
    assert code_md.index("## Built-in Framework Rules") < code_md.index("## Project-Specific Rules")

    docs_md = rendered["docs.md"]
    assert "## Built-in Framework Rules" in docs_md
    assert "## Project-Specific Rules" not in docs_md
