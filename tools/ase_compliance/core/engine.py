"""Execution coordinator for file-level and project-level compliance checks."""

from fnmatch import fnmatch
from pathlib import Path

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.context import ASTContext, FileContext, ProjectContext
from tools.ase_compliance.core.registry import RuleRegistry
from tools.ase_compliance.core.rule import BaseRule, LifecycleStage, Violation


class ComplianceEngine:
    """Orchestrates file collection, composite AST/text caching, and rule execution."""

    def __init__(
        self,
        *,
        workspace_root: Path,
        registry: RuleRegistry,
        config: ComplianceConfig,
    ) -> None:
        """Initialize engine with workspace context, registry, and config."""
        self.workspace_root = workspace_root
        self.registry = registry
        self.config = config

    def is_excluded(self, *, path: Path) -> bool:
        """Check if relative path matches any exclusion pattern."""
        try:
            rel = path.relative_to(self.workspace_root).as_posix()
        except ValueError:
            rel = path.as_posix()

        for pattern in self.config.exclude:
            pat = pattern.rstrip("/")
            if fnmatch(rel, pat) or fnmatch(rel, f"{pat}/*") or fnmatch(rel, f"{pat}/**"):
                return True
        return False

    def collect_target_files(self, *, targets: list[Path] | None = None) -> list[Path]:
        """Collect all relevant files under targets, respecting exclusions."""
        target_roots = targets if targets else [self.workspace_root]
        collected: list[Path] = []

        for root in target_roots:
            if not root.exists():
                continue
            if root.is_file():
                if not self.is_excluded(path=root):
                    collected.append(root.resolve())
            elif root.is_dir():
                for p in root.rglob("*"):
                    if p.is_file() and not self.is_excluded(path=p):
                        collected.append(p.resolve())

        return sorted(set(collected))

    def _execute_file_rules(
        self,
        *,
        file_path: Path,
        matching_rules: list[BaseRule],
        violations: list[Violation],
        stage: LifecycleStage = LifecycleStage.QA,
    ) -> None:
        """Execute text and AST hooks on a single matching file."""
        file_ctx = FileContext.from_file(path=file_path, stage=stage)

        # 1. Text checks
        for rule in matching_rules:
            try:
                violations.extend(rule.check_text(context=file_ctx))
            except Exception:
                continue

        # 2. AST checks (.py files)
        if file_path.suffix != ".py":
            return

        ast_ctx = ASTContext.from_file_context(file_context=file_ctx)
        if ast_ctx is None:
            return

        for rule in matching_rules:
            try:
                violations.extend(rule.check_ast(context=ast_ctx))
            except Exception:
                continue

    def run_checks(
        self,
        *,
        targets: list[Path] | None = None,
        rules: list[BaseRule] | None = None,
        is_single_file_target: bool = False,
        stage: LifecycleStage = LifecycleStage.QA,
    ) -> list[Violation]:
        """Execute Phase 1 (file hooks) and Phase 2 (project hooks) inspections."""
        active_rules = rules if rules is not None else self.registry.filter_rules(stage=stage)
        if not active_rules:
            return []

        all_target_files = self.collect_target_files(targets=targets)
        violations: list[Violation] = []

        # Phase 1: File-Level Hooks
        for file_path in all_target_files:
            matching_rules = [r for r in active_rules if r.applies_to(file_path=file_path)]
            if matching_rules:
                self._execute_file_rules(
                    file_path=file_path,
                    matching_rules=matching_rules,
                    violations=violations,
                    stage=stage,
                )

        # Phase 2: Project-Level Hooks
        if not is_single_file_target:
            project_rules = [
                r for r in active_rules if getattr(r.__class__, "check_project", None) != BaseRule.check_project
            ]
            if project_rules:
                all_registered_rules = list(self.registry.rules.values()) if self.registry.rules else active_rules
                project_ctx = ProjectContext.from_workspace(
                    workspace_root=self.workspace_root,
                    all_files=all_target_files,
                    stage=stage,
                    active_rules=all_registered_rules,
                )
                for rule in project_rules:
                    try:
                        violations.extend(rule.check_project(context=project_ctx))
                    except Exception:
                        continue

        return violations
