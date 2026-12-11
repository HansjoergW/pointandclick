"""Unit tests for ase-compliance core engine, registry, reporter, and CLI."""

import textwrap
from pathlib import Path

from tools.ase_compliance.cli import run_cli
from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext
from tools.ase_compliance.core.engine import ComplianceEngine
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.reporter import DiagnosticReporter
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class DummyTextRule(TextFileRule):
    metadata = RuleMetadata(
        id="TEST-TXT-001",
        title="Dummy Text Rule",
        description="Flags lines with 'FORBIDDEN'.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="TEST-TXT-001-C-01",
                description="Checks for FORBIDDEN keyword.",
                check_type="Static",
            )
        ],
        rationale="Test rationale.",
        good_example="ALLOWED = 1",
        bad_example="FORBIDDEN = 1",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        return file_path.suffix == ".txt"

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        for idx, line in enumerate(context.lines, start=1):
            if "FORBIDDEN" in line:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=idx,
                        column=1,
                        message="Forbidden string found.",
                        severity=self.metadata.default_severity,
                        suggestion="Remove forbidden string.",
                    )
                )
        return violations


class DummyASTRule(ASTFileRule):
    metadata = RuleMetadata(
        id="TEST-AST-001",
        title="Dummy AST Rule",
        description="Flags any function named 'bad_func'.",
        category="code",
        default_severity=Severity.WARNING,
    )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        import ast

        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name == "bad_func":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message="Function bad_func is not allowed.",
                        severity=self.metadata.default_severity,
                        suggestion="Rename function.",
                    )
                )
        return violations


class DummyProjectRule(ProjectRule):
    metadata = RuleMetadata(
        id="TEST-PRJ-001",
        title="Dummy Project Rule",
        description="Requires at least 2 files in workspace.",
        category="project",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        if len(context.all_files) < 2:
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.workspace_root / "workspace",
                    line=1,
                    column=1,
                    message="Project has fewer than 2 files.",
                    severity=self.metadata.default_severity,
                )
            ]
        return []


def test_rule_metadata_and_markdown_rendering() -> None:
    rule = DummyTextRule()
    md = rule.render_as_markdown()
    assert "## TEST-TXT-001 Dummy Text Rule" in md
    assert "**Description:** Flags lines with 'FORBIDDEN'." in md
    assert "| TEST-TXT-001-C-01 | Checks for FORBIDDEN keyword. | Static |" in md
    assert "❌ **Incorrect:**" in md
    assert "✅ **Correct:**" in md

    rule_dict = rule.to_dict()
    assert rule_dict["id"] == "TEST-TXT-001"
    assert rule_dict["category"] == "code"


def test_registry_registration_and_filtering() -> None:
    config = ComplianceConfig(rules={"DISABLED-001": {"enabled": False}})
    registry = RuleRegistry(config=config)

    registry.register_rule_class(rule_cls=DummyTextRule, is_builtin=True)
    registry.register_rule_class(rule_cls=DummyASTRule, is_builtin=True)
    registry.register_rule_class(rule_cls=DummyProjectRule, is_builtin=True)

    assert len(registry.rules) == 3
    assert "TEST-TXT-001" in registry.rules

    # Test filtering by category
    code_rules = registry.filter_rules(categories=["code"])
    assert len(code_rules) == 2

    # Test filtering by rule ID
    specific_rule = registry.filter_rules(rule_ids=["TEST-AST-001"])
    assert len(specific_rule) == 1
    assert specific_rule[0].metadata.id == "TEST-AST-001"


def test_registry_dynamic_loading(tmp_path: Path) -> None:
    # Write a dynamic rule file
    rule_code = textwrap.dedent(
        """
        from tools.ase_compliance.core.rule import BaseRule, RuleMetadata

        class DynRule(BaseRule):
            metadata = RuleMetadata(
                id="P-DYN-001",
                title="Dynamic Rule",
                description="Loaded dynamically.",
                category="custom",
            )
        """
    )
    (tmp_path / "my_custom_rule.py").write_text(rule_code, encoding="utf-8")

    config = ComplianceConfig(rule_paths=[tmp_path])
    registry = RuleRegistry(config=config)
    loaded = registry.load_from_directory(directory=tmp_path)

    assert loaded == 1
    assert "P-DYN-001" in registry.rules


def test_compliance_engine_execution(tmp_path: Path) -> None:
    # Setup test files
    file_txt = tmp_path / "sample.txt"
    file_txt.write_text("line 1\nFORBIDDEN content\nline 3\n", encoding="utf-8")

    file_py = tmp_path / "script.py"
    file_py.write_text("def bad_func():\n    pass\n", encoding="utf-8")

    config = ComplianceConfig()
    registry = RuleRegistry(config=config)
    registry.register_rule_class(rule_cls=DummyTextRule, is_builtin=True)
    registry.register_rule_class(rule_cls=DummyASTRule, is_builtin=True)
    registry.register_rule_class(rule_cls=DummyProjectRule, is_builtin=True)

    engine = ComplianceEngine(
        workspace_root=tmp_path,
        registry=registry,
        config=config,
    )

    # Full workspace scan
    violations = engine.run_checks()
    assert len(violations) == 2

    # Single file target pass
    violations_single = engine.run_checks(targets=[file_txt], is_single_file_target=True)
    assert len(violations_single) == 1
    assert violations_single[0].rule_id == "TEST-TXT-001"


def test_reporter_formatting() -> None:
    v = Violation(
        rule_id="RULE-01",
        file_path=Path("sample.py"),
        line=10,
        column=5,
        message="Test violation message.",
        severity=Severity.ERROR,
        suggestion="Fix it.",
    )

    text_diag = DiagnosticReporter.format_text(violations=[v])
    assert text_diag == "sample.py:10:5: [RULE-01] (error) Test violation message. -> Suggestion: Fix it."

    json_diag = DiagnosticReporter.format_json(violations=[v])
    assert '"rule_id": "RULE-01"' in json_diag
    assert '"line": 10' in json_diag


def test_cli_execution_commands(tmp_path: Path) -> None:
    # Test list-rules and docs commands via run_cli
    exit_list = run_cli(args=["list-rules", "--workspace-root", str(tmp_path)])
    assert exit_list == 0

    exit_docs = run_cli(args=["docs", "--workspace-root", str(tmp_path)])
    assert exit_docs == 0

    # Test clean check
    exit_clean = run_cli(args=["check", "--workspace-root", str(tmp_path)])
    assert exit_clean == 0
