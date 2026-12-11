"""Unit tests for stage-aware rule filtering, context propagation, and CLI --stage flags."""

from pathlib import Path

from tools.ase_compliance.cli import run_cli
from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext
from tools.ase_compliance.core.engine import ComplianceEngine
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    LifecycleStage,
    ProjectRule,
    RuleMetadata,
    TextFileRule,
    Violation,
)


class _DefaultQaRule(TextFileRule):
    """Rule using default QA stage."""

    metadata = RuleMetadata(
        id="TST-STG-001",
        title="Default QA Stage Rule",
        description="Runs only in QA by default.",
        category="test",
    )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        return [
            Violation(
                rule_id=self.metadata.id,
                file_path=context.file_path,
                line=1,
                column=1,
                message=f"stage={context.stage.value}",
            )
        ]


class _MultiStageRule(TextFileRule):
    """Rule participating in ready and archive stages."""

    metadata = RuleMetadata(
        id="TST-STG-002",
        title="Multi-Stage Rule",
        description="Runs in ready and archive stages.",
        category="test",
        stages=(LifecycleStage.READY, LifecycleStage.ARCHIVE),
    )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        return [
            Violation(
                rule_id=self.metadata.id,
                file_path=context.file_path,
                line=1,
                column=1,
                message=f"multi={context.stage.value}",
            )
        ]


class _AstStageRule(ASTFileRule):
    """AST rule verifying ASTContext.stage propagation."""

    metadata = RuleMetadata(
        id="TST-STG-003",
        title="AST Stage Rule",
        description="Verifies ASTContext.stage.",
        category="test",
        stages=(LifecycleStage.READY,),
    )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        return [
            Violation(
                rule_id=self.metadata.id,
                file_path=context.file_path,
                line=1,
                column=1,
                message=f"ast_stage={context.stage.value}",
            )
        ]


class _ProjectStageRule(ProjectRule):
    """Project rule verifying ProjectContext.stage propagation."""

    metadata = RuleMetadata(
        id="TST-STG-004",
        title="Project Stage Rule",
        description="Verifies ProjectContext.stage.",
        category="test",
        stages=(LifecycleStage.ARCHIVE,),
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        return [
            Violation(
                rule_id=self.metadata.id,
                file_path=context.workspace_root / "project.txt",
                line=1,
                column=1,
                message=f"project_stage={context.stage.value}",
            )
        ]


class TestStageAwareCompliance:
    """Verify LifecycleStage filtering, config overrides, and context propagation."""

    def test_default_stage_is_qa_and_serializes_in_to_dict(self) -> None:
        rule = _DefaultQaRule()
        assert rule.effective_stages == (LifecycleStage.QA,)
        assert rule.to_dict()["stages"] == ["qa"]

    def test_config_stages_override_metadata_stages(self) -> None:
        config = ComplianceConfig(rules={"TST-STG-001": {"stages": ["ready", "archive", "invalid"]}})
        registry = RuleRegistry(config=config)
        registry.register_rule_class(rule_cls=_DefaultQaRule, is_builtin=True)

        rule = registry.rules["TST-STG-001"]
        assert rule.effective_stages == (LifecycleStage.READY, LifecycleStage.ARCHIVE)
        assert registry.filter_rules(stage=LifecycleStage.QA) == []
        assert len(registry.filter_rules(stage=LifecycleStage.READY)) == 1
        assert len(registry.filter_rules(stage=LifecycleStage.ARCHIVE)) == 1

    def test_registry_filter_rules_by_stage(self) -> None:
        registry = RuleRegistry()
        registry.register_rule_class(rule_cls=_DefaultQaRule, is_builtin=True)
        registry.register_rule_class(rule_cls=_MultiStageRule, is_builtin=True)

        qa_ids = [r.metadata.id for r in registry.filter_rules(stage=LifecycleStage.QA)]
        ready_ids = [r.metadata.id for r in registry.filter_rules(stage=LifecycleStage.READY)]
        archive_ids = [r.metadata.id for r in registry.filter_rules(stage=LifecycleStage.ARCHIVE)]
        draft_ids = [r.metadata.id for r in registry.filter_rules(stage=LifecycleStage.DRAFT)]

        assert qa_ids == ["TST-STG-001"]
        assert ready_ids == ["TST-STG-002"]
        assert archive_ids == ["TST-STG-002"]
        assert draft_ids == []

    def test_engine_propagates_stage_to_text_ast_and_project_contexts(self, tmp_path: Path) -> None:
        sample_py = tmp_path / "sample.py"
        sample_py.write_text("x = 1\n", encoding="utf-8")

        registry = RuleRegistry()
        registry.register_rule_class(rule_cls=_DefaultQaRule, is_builtin=True)
        registry.register_rule_class(rule_cls=_MultiStageRule, is_builtin=True)
        registry.register_rule_class(rule_cls=_AstStageRule, is_builtin=True)
        registry.register_rule_class(rule_cls=_ProjectStageRule, is_builtin=True)

        engine = ComplianceEngine(workspace_root=tmp_path, registry=registry, config=ComplianceConfig())

        ready_violations = engine.run_checks(targets=[tmp_path], stage=LifecycleStage.READY)
        assert {v.message for v in ready_violations} == {"multi=ready", "ast_stage=ready"}

        archive_violations = engine.run_checks(targets=[tmp_path], stage=LifecycleStage.ARCHIVE)
        assert {v.message for v in archive_violations} == {"multi=archive", "project_stage=archive"}

        qa_violations = engine.run_checks(targets=[tmp_path], stage=LifecycleStage.QA)
        assert {v.message for v in qa_violations} == {"stage=qa"}

    def test_cli_list_rules_and_check_accept_stage_flag(self, tmp_path: Path, capsys) -> None:
        exit_list = run_cli(args=["list-rules", "--stage", "qa", "--workspace-root", str(tmp_path)])
        assert exit_list == 0
        out = capsys.readouterr().out
        assert "for stage 'qa'" in out
        assert "stages:" in out

        exit_check = run_cli(args=["check", "--stage", "draft", "--workspace-root", str(tmp_path), str(tmp_path)])
        assert exit_check == 0
