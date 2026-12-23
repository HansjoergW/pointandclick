"""Stage-aware deterministic validator for ASE task documents (HRN-TSK-001)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

from tools.ase_compliance.builtin_rules.docs.frontmatter import parse_frontmatter
from tools.ase_compliance.governance.spec.drift import scan_specification_items
from tools.ase_compliance.governance.task.archive_checks import validate_archive_stage
from tools.ase_compliance.governance.task.contracts import (
    BUG_FIX_QA_CHECKBOX as BUG_FIX_QA_CHECKBOX,
)
from tools.ase_compliance.governance.task.contracts import (
    CHECKBOX_PATTERN as _CHECKBOX_PATTERN,
)
from tools.ase_compliance.governance.task.contracts import (
    HARNESS_QA_CHECKBOX as HARNESS_QA_CHECKBOX,
)
from tools.ase_compliance.governance.task.contracts import (
    PLACEHOLDER_PATTERNS as _PLACEHOLDER_PATTERNS,
)
from tools.ase_compliance.governance.task.contracts import (
    REFACTORING_QA_CHECKBOX as REFACTORING_QA_CHECKBOX,
)
from tools.ase_compliance.governance.task.contracts import (
    REPO_ROOT as REPO_ROOT,
)
from tools.ase_compliance.governance.task.contracts import (
    REQUIRED_TOP_SECTIONS as REQUIRED_TOP_SECTIONS,
)
from tools.ase_compliance.governance.task.contracts import (
    SUBAGENT_AUDIT_QA_CHECKBOX as SUBAGENT_AUDIT_QA_CHECKBOX,
)
from tools.ase_compliance.governance.task.contracts import (
    SUBAGENT_AUDIT_TASK_TYPES as SUBAGENT_AUDIT_TASK_TYPES,
)
from tools.ase_compliance.governance.task.contracts import (
    TEST_PATH_PATTERN as _TEST_PATH_PATTERN,
)
from tools.ase_compliance.governance.task.contracts import (
    VALID_STAGES as VALID_STAGES,
)
from tools.ase_compliance.governance.task.contracts import (
    VALID_TASK_TYPES as VALID_TASK_TYPES,
)
from tools.ase_compliance.governance.task.contracts import (
    WP1_HEADER_PATTERN as _WP1_HEADER_PATTERN,
)
from tools.ase_compliance.governance.task.contracts import (
    StageName,
    ValidationIssue,
    ValidationResult,
)
from tools.ase_compliance.governance.task.contracts import (
    extract_section as _extract_section,
)
from tools.ase_compliance.governance.task.contracts import (
    parse_spec_matrix_rows as _parse_spec_matrix_rows,
)


def _strip_html_comments(*, text: str) -> str:
    """Remove HTML comment blocks from markdown text."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).strip()


def _has_placeholder(*, text: str) -> bool:
    """Check whether text contains known unreplaced template placeholders."""
    return any(token in text for token in _PLACEHOLDER_PATTERNS)


def _extract_wp1_block(*, section_i3: str) -> str:
    """Return the text of WP1 inside Section I.3 up to WP2 or next top-level bullet."""
    match = _WP1_HEADER_PATTERN.search(section_i3)
    if not match:
        return ""
    rest = section_i3[match.start() :]
    next_wp = re.search(r"\n\s*-\s*(?:\[[ xX]\]\s*)?\*\*WP[2-9]\b", rest[1:], re.IGNORECASE)
    if next_wp:
        return rest[: next_wp.start() + 1]
    next_major = re.search(r"\n-\s*\*\*(?:Module Size|ADR Reference)", rest[1:])
    if next_major:
        return rest[: next_major.start() + 1]
    return rest


def _validate_draft_stage(*, content: str, issues: list[ValidationIssue]) -> tuple[str | None, str | None]:
    """Validate --stage draft invariants and return (task_id, task_type)."""
    frontmatter = parse_frontmatter(content=content)
    if not frontmatter:
        issues.append(
            ValidationIssue(
                code="TSK-DRAFT-001",
                message="Missing or invalid YAML frontmatter.",
                stage="draft",
            )
        )
        return None, None

    for req in ("id", "title", "type", "status", "task_type"):
        if not frontmatter.get(req):
            issues.append(
                ValidationIssue(
                    code="TSK-DRAFT-002",
                    message=f"Missing required frontmatter field '{req}'.",
                    stage="draft",
                )
            )

    doc_type = str(frontmatter.get("type", "")).lower()
    if doc_type and doc_type != "task":
        issues.append(
            ValidationIssue(
                code="TSK-DRAFT-003",
                message=f"Expected frontmatter type 'task', got '{doc_type}'.",
                stage="draft",
            )
        )

    task_type = str(frontmatter.get("task_type", ""))
    if task_type and task_type not in VALID_TASK_TYPES:
        issues.append(
            ValidationIssue(
                code="TSK-DRAFT-004",
                message=f"Invalid task_type '{task_type}'. Allowed: {', '.join(VALID_TASK_TYPES)}.",
                stage="draft",
            )
        )

    for section in REQUIRED_TOP_SECTIONS:
        if section not in content:
            issues.append(
                ValidationIssue(
                    code="TSK-DRAFT-005",
                    message=f"Missing required top-level section '{section}'.",
                    stage="draft",
                )
            )

    task_id = str(frontmatter.get("id", "")) or None
    if task_id and not re.fullmatch(r"TASK-\d+", task_id):
        issues.append(
            ValidationIssue(
                code="TSK-DRAFT-006",
                message=f"Invalid task id '{task_id}'. Expected format 'TASK-XXX'.",
                stage="draft",
            )
        )
    return task_id, task_type or None


def _validate_module_size_table(*, section_i3: str, task_type: str | None, issues: list[ValidationIssue]) -> None:
    """Verify Module Size Pre-Flight Check table is populated with concrete entries."""
    if "Module Size Pre-Flight Check" not in section_i3:
        issues.append(
            ValidationIssue(
                code="TSK-READY-004",
                message="Section I.3 missing 'Module Size Pre-Flight Check' table.",
                stage="ready",
            )
        )
        return

    after = section_i3.split("Module Size Pre-Flight Check", 1)[1]
    data_rows: list[str] = []
    for raw_line in after.splitlines():
        stripped = raw_line.strip()
        if not stripped.startswith("|"):
            if data_rows:
                break
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0]
        if first.lower() == "target file" or set(first) <= {"-", ":"}:
            continue
        data_rows.append(stripped)

    if not data_rows:
        issues.append(
            ValidationIssue(
                code="TSK-READY-005",
                message="'Module Size Pre-Flight Check' table has no data rows.",
                stage="ready",
            )
        )
        return

    if (
        len(data_rows) == 1
        and task_type in ("GENERAL", "HARNESS_OPTIMIZATION")
        and "n/a" in data_rows[0].lower()
        and ("docs" in data_rows[0].lower() or "markdown" in data_rows[0].lower())
    ):
        return

    for row in data_rows:
        if "n/a" in row.lower() and ("docs" in row.lower() or "markdown" in row.lower()):
            issues.append(
                ValidationIssue(
                    code="TSK-READY-007",
                    message=(
                        "'N/A — docs/markdown only' bypass is only allowed for single-row "
                        "GENERAL or HARNESS_OPTIMIZATION tasks."
                    ),
                    stage="ready",
                )
            )
            return
        if _has_placeholder(text=row) or "`src/...`" in row or "`tests/...`" in row or "| ... |" in row:
            issues.append(
                ValidationIssue(
                    code="TSK-READY-006",
                    message=f"'Module Size Pre-Flight Check' contains unreplaced placeholder row: {row}",
                    stage="ready",
                )
            )
            return


def _validate_ready_common(*, content: str, task_type: str | None, issues: list[ValidationIssue]) -> tuple[str, str]:
    """Validate common --stage ready invariants and return (section_i2, section_i3)."""
    goal = _strip_html_comments(text=_extract_section(content=content, heading="### 1. Goal"))
    if not goal or _has_placeholder(text=goal):
        issues.append(
            ValidationIssue(
                code="TSK-READY-001",
                message="Section I.1 (Goal) is empty or still contains template placeholders.",
                stage="ready",
            )
        )

    section_i2 = _strip_html_comments(
        text=_extract_section(content=content, heading="### 2. Functional & Technical Acceptance Criteria")
    )
    ac_boxes = _CHECKBOX_PATTERN.findall(section_i2)
    if not ac_boxes or _has_placeholder(text=section_i2):
        issues.append(
            ValidationIssue(
                code="TSK-READY-002",
                message="Section I.2 (Acceptance Criteria) must have >= 1 concrete checkbox and no placeholders.",
                stage="ready",
            )
        )

    section_i3 = _strip_html_comments(
        text=_extract_section(
            content=content,
            heading="### 3. Architecture & Design Specification",
            prefix_match=True,
        )
    )
    if not section_i3:
        issues.append(
            ValidationIssue(
                code="TSK-READY-003",
                message="Section I.3 (Design-Freeze) is empty.",
                stage="ready",
            )
        )
    else:
        _validate_module_size_table(section_i3=section_i3, task_type=task_type, issues=issues)

    return section_i2, section_i3


def _validate_ready_feature_implementation(
    *,
    content: str,
    repo_root: Path,
    issues: list[ValidationIssue],
) -> None:
    """Validate FEATURE_IMPLEMENTATION Spec Traceability Matrix for --stage ready."""
    matrix_block = _extract_section(content=content, heading="#### Spec Traceability Matrix")
    rows = _parse_spec_matrix_rows(matrix_block=matrix_block)
    if not rows:
        issues.append(
            ValidationIssue(
                code="TSK-READY-FEAT-001",
                message="FEATURE_IMPLEMENTATION requires a non-empty '#### Spec Traceability Matrix' table.",
                stage="ready",
            )
        )
        return
    spec_items = scan_specification_items(specs_dir=repo_root / "docs" / "product" / "specs", repo_root=repo_root)
    for spec_id, *_ in rows:
        if _has_placeholder(text=spec_id) or not spec_id:
            issues.append(
                ValidationIssue(
                    code="TSK-READY-FEAT-002",
                    message="Spec Traceability Matrix contains placeholder Spec ID.",
                    stage="ready",
                )
            )
        elif spec_id not in spec_items:
            issues.append(
                ValidationIssue(
                    code="TSK-READY-FEAT-003",
                    message=f"Spec ID '{spec_id}' not found in docs/product/specs/.",
                    stage="ready",
                )
            )


def _validate_ready_type_specific(
    *,
    content: str,
    section_i3: str,
    task_type: str | None,
    repo_root: Path,
    issues: list[ValidationIssue],
) -> None:
    """Validate type-specific Section I contracts for --stage ready."""
    if task_type == "FEATURE_IMPLEMENTATION":
        _validate_ready_feature_implementation(content=content, repo_root=repo_root, issues=issues)
    elif task_type == "BUG_FIX":
        repro_block = _extract_section(content=content, heading="#### Bug Reproduction & Root Cause")
        if (
            not repro_block
            or _has_placeholder(text=repro_block)
            or re.search(r":\*{0,2}\s*\.\.\.\s*$", repro_block, re.M)
        ):
            issues.append(
                ValidationIssue(
                    code="TSK-READY-BUG-001",
                    message="BUG_FIX requires a populated '#### Bug Reproduction & Root Cause' section.",
                    stage="ready",
                )
            )
        wp1_block = _extract_wp1_block(section_i3=section_i3)
        if not wp1_block or not _TEST_PATH_PATTERN.search(wp1_block):
            issues.append(
                ValidationIssue(
                    code="TSK-READY-BUG-002",
                    message=(
                        "BUG_FIX requires WP1 referencing at least one test path (tests/... or demo_game/tests/...)."
                    ),
                    stage="ready",
                )
            )
    elif task_type == "REFACTORING":
        inv_block = _extract_section(content=content, heading="#### Behavior-Preservation Invariants")
        bullets = [ln.strip() for ln in inv_block.splitlines() if ln.strip().startswith("- ")]
        valid_bullets = [b for b in bullets if b != "- ..." and not _has_placeholder(text=b)]
        if not valid_bullets:
            issues.append(
                ValidationIssue(
                    code="TSK-READY-REF-001",
                    message="REFACTORING requires '#### Behavior-Preservation Invariants' with >= 1 concrete bullet.",
                    stage="ready",
                )
            )
    elif task_type == "HARNESS_OPTIMIZATION":
        scope_block = _extract_section(content=content, heading="#### Target Friction / Governance Scope")
        if (
            not scope_block
            or _has_placeholder(text=scope_block)
            or re.search(r":\*{0,2}\s*\.\.\.\s*$", scope_block, re.M)
        ):
            issues.append(
                ValidationIssue(
                    code="TSK-READY-HRN-001",
                    message=(
                        "HARNESS_OPTIMIZATION requires a populated '#### Target Friction / Governance Scope' section."
                    ),
                    stage="ready",
                )
            )


def validate_task_content(
    *,
    content: str,
    task_path: Path,
    stage: StageName,
    repo_root: Path | None = None,
    check_lessons_learned: bool = True,
    check_spec_drift: bool = True,
    check_qa_stamp: bool = False,
) -> ValidationResult:
    """Validate task markdown content against HRN-TSK-001 rules for the requested stage."""
    root = repo_root or REPO_ROOT
    issues: list[ValidationIssue] = []
    task_id, task_type = _validate_draft_stage(content=content, issues=issues)

    if stage in ("ready", "archive"):
        section_i2, section_i3 = _validate_ready_common(content=content, task_type=task_type, issues=issues)
        _validate_ready_type_specific(
            content=content,
            section_i3=section_i3,
            task_type=task_type,
            repo_root=root,
            issues=issues,
        )
        if stage == "archive":
            validate_archive_stage(
                content=content,
                section_i2=section_i2,
                section_i3=section_i3,
                task_id=task_id,
                task_type=task_type,
                repo_root=root,
                check_lessons_learned=check_lessons_learned,
                check_spec_drift=check_spec_drift,
                check_qa_stamp=check_qa_stamp,
                issues=issues,
            )

    return ValidationResult(task_path=task_path, stage=stage, task_type=task_type, issues=issues)


def validate_task_file(
    *,
    task_path: Path,
    stage: StageName,
    repo_root: Path | None = None,
    check_lessons_learned: bool = True,
    check_spec_drift: bool = True,
    check_qa_stamp: bool = False,
) -> ValidationResult:
    """Read and validate a task markdown file on disk."""
    content = task_path.read_text(encoding="utf-8")
    return validate_task_content(
        content=content,
        task_path=task_path,
        stage=stage,
        repo_root=repo_root,
        check_lessons_learned=check_lessons_learned,
        check_spec_drift=check_spec_drift,
        check_qa_stamp=check_qa_stamp,
    )


def main(*, argv: list[str] | None = None) -> int:
    """CLI entry point for tools.ase_compliance.governance.task.validator."""
    parser = argparse.ArgumentParser(description="Validate an ASE task markdown document for a lifecycle stage.")
    parser.add_argument("task_file", type=Path, help="Path to the TASK-XXX markdown file.")
    parser.add_argument("--stage", choices=VALID_STAGES, required=True, help="Lifecycle validation stage.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    parser.add_argument("--skip-lessons-check", action="store_true", help="Skip lessons_learned.md audit check.")
    parser.add_argument("--skip-drift-check", action="store_true", help="Skip specification drift check.")
    args = parser.parse_args(argv)

    if not args.task_file.exists():
        print(f"Error: Task file not found: {args.task_file}", file=sys.stderr)
        return 2

    result = validate_task_file(
        task_path=args.task_file,
        stage=args.stage,
        check_lessons_learned=not args.skip_lessons_check,
        check_spec_drift=not args.skip_drift_check,
    )

    if args.as_json:
        payload = {
            "task_path": result.task_path.as_posix(),
            "stage": result.stage,
            "task_type": result.task_type,
            "valid": result.is_valid,
            "issues": [asdict(issue) for issue in result.issues],
        }
        print(json.dumps(payload, indent=2))
    elif result.is_valid:
        print(f"OK: {result.task_path.name} passed --stage {result.stage} ({result.task_type}).")
    else:
        print(f"FAILED: {result.task_path.name} failed --stage {result.stage} ({len(result.issues)} issue(s)):")
        for issue in result.issues:
            print(f"  - [{issue.code}] {issue.message}")

    return 0 if result.is_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
