"""Rule DOC-SPC-002: Stage-aware specification hash and test marker drift audit."""

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    LifecycleStage,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)
from tools.ase_compliance.governance.spec.drift import (
    audit_spec_drift,
    scan_specification_items,
    scan_test_markers,
)


class SpecificationDriftRule(ProjectRule):
    """Enforces zero drift between specification feature/constraint hashes and test markers (DOC-SPC-002)."""

    metadata = RuleMetadata(
        id="DOC-SPC-002",
        title="Specification Governance & Traceability",
        description="Verify specification feature/constraint hashes and test marker traceability.",
        category="spec",
        default_severity=Severity.ERROR,
        stages=(LifecycleStage.QA, LifecycleStage.ARCHIVE),
        checks=[
            CheckItem(
                id="DOC-SPC-002-C-01",
                description="Specification feature hashes match specification markdown content.",
                check_type="Static",
                reference="SpecificationDriftRule",
            ),
            CheckItem(
                id="DOC-SPC-003-C-01",
                description="Implemented specification features have tested: true and valid pytest markers.",
                check_type="Static",
                reference="SpecificationDriftRule",
            ),
        ],
        rationale="Keeps architectural specifications and automated tests 100% synchronized.",
        bad_example="Feature marked IMPLEMENTED without test or with stale hash",
        good_example="Features with matching sha hashes and test markers",
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        specs_dir = context.workspace_root / "docs" / "product" / "specs"
        if not specs_dir.is_dir():
            return []

        spec_items = scan_specification_items(specs_dir=specs_dir, repo_root=context.workspace_root)
        test_markers = scan_test_markers(repo_root=context.workspace_root)
        drift_records = audit_spec_drift(spec_items=spec_items, test_markers=test_markers)

        violations: list[Violation] = []
        for rec in drift_records:
            test_file = context.workspace_root / rec.test_path
            if rec.drift_type == "HASH_MISMATCH":
                msg = (
                    f"[DOC-SPC-002-C-01] Spec drift on {rec.item_id} ({rec.spec_path}): "
                    f"marker hash '{rec.test_hash}' != spec hash '{rec.spec_hash}'."
                )
            else:
                msg = (
                    f"[DOC-SPC-003-C-01] Missing spec_hash on marker for {rec.item_id} "
                    f"({rec.spec_path}); expected '{rec.spec_hash}'."
                )
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=test_file,
                    line=rec.line_number,
                    column=1,
                    message=msg,
                    suggestion=f"Update test marker spec_hash to '{rec.spec_hash}'.",
                )
            )

        return violations
