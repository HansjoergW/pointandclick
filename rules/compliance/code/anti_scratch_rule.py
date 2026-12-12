"""Project-specific anti-scratch script repository hygiene rule (P-CDE-PYT-017)."""

from __future__ import annotations

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

FORBIDDEN_SCRATCH_PREFIXES: tuple[str, ...] = ("repro_", "tmp_")
IGNORED_DIR_PARTS: frozenset[str] = frozenset({".venv", "build", ".git", ".pytest_cache", "__pycache__"})


class AntiScratchRepositoryHygieneRule(ProjectRule):
    """Forbids committed standalone scratch scripts in the repository (P-CDE-PYT-017)."""

    metadata = RuleMetadata(
        id="P-CDE-PYT-017",
        title="Anti-Scratch Script Execution and Repository Hygiene",
        description=(
            "Standalone scratch reproduction scripts (scratch/*.py, repro_*.py, tmp_*.py) are strictly forbidden "
            "in the repository; apply targeted fixes directly and verify via existing pytest suites."
        ),
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-PYT-017-C-01",
                description=(
                    "No committed Python scratch scripts (scratch/*.py, repro_*.py, tmp_*.py) exist in the workspace "
                    "(runtime execution is additionally blocked by scripts/loop_detector.py)."
                ),
                check_type="Static",
                reference="AntiScratchRepositoryHygieneRule",
            ),
        ],
        rationale=(
            "Ad-hoc scratch scripts derail debugging, introduce shell quoting issues, and duplicate existing "
            "pytest fixtures; runtime blocking is enforced by scripts/loop_detector.py."
        ),
        bad_example="poetry run python scratch/repro_scene_bug.py",
        good_example="poetry run pytest tests/functional/unit/pacframework/core/json/test_loader.py -v",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Scan workspace Python files for forbidden scratch scripts."""
        violations: list[Violation] = []
        root = context.workspace_root.resolve()

        for file_path in sorted(context.all_files):
            if file_path.suffix != ".py":
                continue
            try:
                rel = file_path.resolve().relative_to(root)
            except ValueError:
                rel = file_path
            parts = rel.parts
            if any(part in IGNORED_DIR_PARTS for part in parts):
                continue

            in_scratch_dir = "scratch" in parts[:-1]
            has_scratch_prefix = file_path.name.startswith(FORBIDDEN_SCRATCH_PREFIXES)
            if in_scratch_dir or has_scratch_prefix:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=file_path,
                        line=1,
                        column=1,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-CDE-PYT-017-C-01] Forbidden standalone scratch script '{rel.as_posix()}' "
                            "detected in workspace."
                        ),
                        suggestion=(
                            "Delete the scratch script and verify behavior via targeted pytest suites under tests/."
                        ),
                    )
                )
        return violations
