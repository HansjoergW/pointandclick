"""Rule DOC-SPC-006: E2E Use Case coverage integrity and advisory summary."""

from __future__ import annotations

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    LifecycleStage,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)
from tools.ase_compliance.governance.spec.e2e_coverage import compute_e2e_coverage


class E2ECoverageRule(ProjectRule):
    """Enforces E2E coverage SSOT integrity and emits compact advisory coverage summaries (DOC-SPC-006)."""

    metadata = RuleMetadata(
        id="DOC-SPC-006",
        title="E2E Use Case Coverage & Hash Traceability",
        description="Verify e2e_coverage.yaml SSOT hashes, Use Case test links, and report E2E coverage gaps.",
        category="spec",
        default_severity=Severity.ERROR,
        stages=(LifecycleStage.QA, LifecycleStage.ARCHIVE),
        checks=[
            CheckItem(
                id="DOC-SPC-006-C-01",
                description="All Spec IDs and 5-char hashes in e2e_coverage.yaml match docs/product/specs/.",
                check_type="Static",
                reference="E2ECoverageRule",
            ),
            CheckItem(
                id="DOC-SPC-006-C-02",
                description="Approved Use Cases have matching @pytest.mark.usecase markers in tests/functional/e2e/.",
                check_type="Static",
                reference="E2ECoverageRule",
            ),
        ],
        rationale="Keeps E2E Use Cases, coverage dispositions, and specification hashes synchronized without drift.",
        bad_example="Stale spec hash or orphan @pytest.mark.usecase marker in E2E tests",
        good_example="Hash-verified e2e_coverage.yaml SSOT linked to approved UC documents and E2E markers",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Validate E2E coverage integrity and emit at most one advisory summary per context."""
        specs_dir = context.workspace_root / "docs" / "product" / "specs"
        usecases_dir = context.workspace_root / "docs" / "product" / "usecases"
        e2e_tests_dir = context.workspace_root / "tests" / "functional" / "e2e"

        if not specs_dir.is_dir() or not usecases_dir.is_dir():
            return []

        violations: list[Violation] = []
        for ctx_dir in sorted(usecases_dir.iterdir()):
            if not ctx_dir.is_dir() or not (specs_dir / ctx_dir.name).is_dir():
                continue

            report = compute_e2e_coverage(
                specs_dir=specs_dir,
                usecases_dir=usecases_dir,
                e2e_tests_dir=e2e_tests_dir,
                context=ctx_dir.name,
            )

            for issue in report.issues:
                check_code = (
                    "DOC-SPC-006-C-02"
                    if issue.code in {"MISSING_E2E_TEST_MARKER", "ORPHAN_TEST_MARKER"}
                    else "DOC-SPC-006-C-01"
                )
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=issue.path,
                        line=1,
                        column=1,
                        severity=Severity.ERROR,
                        message=f"[{check_code}] ({issue.code}) {issue.message}",
                    )
                )

            uncovered_features = sum(s.uncovered_features + s.partial_features for s in report.summary_by_spec)
            total_features = sum(s.total_features for s in report.summary_by_spec)
            covered_features = sum(s.covered_features + s.implicit_features for s in report.summary_by_spec)
            uncovered_constraints = sum(s.uncovered_constraints for s in report.summary_by_spec)
            total_constraints = sum(s.total_constraints for s in report.summary_by_spec)

            if uncovered_features > 0 or uncovered_constraints > 0:
                manifest_path = ctx_dir / "e2e_coverage.yaml"
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=manifest_path if manifest_path.is_file() else ctx_dir,
                        line=1,
                        column=1,
                        severity=Severity.WARNING,
                        message=(
                            f"E2E coverage advisory ({ctx_dir.name}): "
                            f"{covered_features}/{total_features} features fully covered, "
                            f"{uncovered_constraints}/{total_constraints} constraints uncovered."
                        ),
                        suggestion=(
                            f"Run 'poetry run python -m tools.ase_compliance e2e-coverage "
                            f"--context {ctx_dir.name} --only-uncovered' for details."
                        ),
                    )
                )

        return violations
