"""Stage-aware deterministic validator for ASE task documents (HRN-TSK-001)."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

from tools.ase_compliance.builtin_rules.docs.frontmatter import parse_frontmatter
from tools.spec_governance.drift import audit_spec_drift, scan_specification_items

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

StageName = Literal["draft", "ready", "archive"]
VALID_STAGES: tuple[str, ...] = ("draft", "ready", "archive")
VALID_TASK_TYPES: tuple[str, ...] = (
    "BUG_FIX",
    "FEATURE_IMPLEMENTATION",
    "REFACTORING",
    "HARNESS_OPTIMIZATION",
    "GENERAL",
)

REQUIRED_TOP_SECTIONS: tuple[str, ...] = (
    "## I. WHAT (Definition & Scope)",
    "## II. HOW (Implementation Log)",
    "## III. QA (Validation & Quality Gate)",
    "## IV. Retrospective & Efficiency Analysis",
    "## V. Post-Implementation & Archiving",
)

BUG_FIX_QA_CHECKBOX = "Reproduction test confirmed failing before fix and passing after fix"
REFACTORING_QA_CHECKBOX = "Existing test suite passes without relaxed assertions (behavior preserved)"
HARNESS_QA_CHECKBOX = "Modified skill, rule, or governance script verified via test or dry-run"

_PLACEHOLDER_PATTERNS: tuple[str, ...] = (
    "[Brief description",
    "[To be elaborated",
    "[To be populated",
    "Criterion 1",
    "<SPEC-ID>",
    "[LL-XXX",
)

_TEST_PATH_PATTERN = re.compile(r"(?:demo_game/)?tests/[^\s`'\")]+\.py")
_WP1_HEADER_PATTERN = re.compile(r"(?:^|\n)\s*-\s*(?:\[[ xX]\]\s*)?\*\*WP1\b", re.IGNORECASE)
_WP1_CHECKED_PATTERN = re.compile(r"(?:^|\n)\s*-\s*\[[xX]\]\s*\*\*WP1\b", re.IGNORECASE)
_CHECKBOX_PATTERN = re.compile(r"^\s*-\s*\[([ xX])\]\s+(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class ValidationIssue:
    """Single deterministic governance violation discovered in a task document."""

    code: str
    message: str
    stage: str
    line: int = 1


@dataclass
class ValidationResult:
    """Aggregated validation result for a task document at a given lifecycle stage."""

    task_path: Path
    stage: str
    task_type: str | None
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return True when no validation issues were recorded."""
        return len(self.issues) == 0


def _extract_section(*, content: str, heading: str, prefix_match: bool = False) -> str:
    """Extract markdown content under a heading until the next heading of same or higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    lines = content.splitlines()
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped == heading or (prefix_match and stripped.startswith(heading)):
            start_idx = idx + 1
            break
    if start_idx is None:
        return ""

    collected: list[str] = []
    heading_prefix = re.compile(rf"^#{{1,{level}}}\s+")
    for line in lines[start_idx:]:
        if heading_prefix.match(line.strip()):
            break
        collected.append(line)
    return "\n".join(collected).strip()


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


def _parse_spec_matrix_rows(*, matrix_block: str) -> list[tuple[str, str, str, str, str, str]]:
    """Parse markdown data rows from the Spec Traceability Matrix table."""
    rows: list[tuple[str, str, str, str, str, str]] = []
    for raw_line in matrix_block.splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 6:
            continue
        first = cells[0].strip("` ")
        if first.lower() == "spec id" or set(first) <= {"-", ":"}:
            continue
        rows.append((first, cells[1], cells[2], cells[3], cells[4], cells[5]))
    return rows


def _validate_draft_stage(*, content: str, issues: list[ValidationIssue]) -> tuple[str | None, str | None]:
    """Validate --stage draft invariants and return (task_id, task_type)."""
    frontmatter = parse_frontmatter(content)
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
                    message="BUG_FIX requires WP1 referencing at least one test path (tests/... or demo_game/tests/...).",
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
                    message="HARNESS_OPTIMIZATION requires a populated '#### Target Friction / Governance Scope' section.",
                    stage="ready",
                )
            )


def _has_checked_box(*, section: str, substring: str) -> bool:
    """Return True if section contains a ticked checkbox line matching substring."""
    for state, text in _CHECKBOX_PATTERN.findall(section):
        if state.lower() == "x" and substring.lower() in text.lower():
            return True
    return False


_AUTO_GENERATED_BOOKKEEPING: tuple[str, ...] = (
    "docs/engineering/lessons_learned.md",
    "notes.txt",
    "docs/product/architecture/code_index.json",
    "docs/product/architecture/test_index.json",
    "docs/product/architecture/module_map.md",
    "docs/product/architecture/module_dependencies_graph.md",
    "docs/product/architecture/dependency_graph.html",
)


def _is_bookkeeping_path(*, rel_path: str) -> bool:
    """Return True if path is a task/lessons/auto-generated index file allowed to change after QA."""
    norm = rel_path.replace("\\", "/").strip()
    return norm.startswith("docs/engineering/tasks/") or norm in _AUTO_GENERATED_BOOKKEEPING


def _validate_qa_stamp(*, repo_root: Path, issues: list[ValidationIssue]) -> None:
    """Verify build/qa_last_run.json records a passing full QA run matching latest code state."""
    stamp_path = repo_root / "build" / "qa_last_run.json"
    if not stamp_path.is_file():
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message="Missing build/qa_last_run.json. Run 'poetry run python run_qa.py' before archiving.",
                stage="archive",
            )
        )
        return

    try:
        data = json.loads(stamp_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=f"Invalid build/qa_last_run.json: {exc}",
                stage="archive",
            )
        )
        return

    mode = data.get("mode")
    passed = data.get("passed")
    stamp_head = data.get("git_head")
    if mode != "full" or passed is not True:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=(
                    f"build/qa_last_run.json is not a passing full QA run "
                    f"(mode={mode!r}, passed={passed!r}). Run 'poetry run python run_qa.py'."
                ),
                stage="archive",
            )
        )
        return

    if not stamp_head:
        return

    diff_res = subprocess.run(
        ["git", "diff", "--name-only", str(stamp_head), "HEAD"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    status_res = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    changed_files: list[str] = []
    if diff_res.returncode == 0:
        changed_files.extend(ln.strip() for ln in diff_res.stdout.splitlines() if ln.strip())
    if status_res.returncode == 0:
        for raw_ln in status_res.stdout.splitlines():
            if len(raw_ln) > 3:
                changed_files.append(raw_ln[3:].strip())

    stale_files = sorted({p for p in changed_files if not _is_bookkeeping_path(rel_path=p)})
    if stale_files:
        preview = ", ".join(stale_files[:5])
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-006",
                message=(
                    f"build/qa_last_run.json is stale (git_head={stamp_head[:8]}): "
                    f"non-task files changed ({preview}). Re-run 'poetry run python run_qa.py'."
                ),
                stage="archive",
            )
        )


def _validate_archive_stage(
    *,
    content: str,
    section_i2: str,
    section_i3: str,
    task_id: str | None,
    task_type: str | None,
    repo_root: Path,
    check_lessons_learned: bool,
    check_spec_drift: bool,
    check_qa_stamp: bool,
    issues: list[ValidationIssue],
) -> None:
    """Validate common and type-specific completion proofs for --stage archive."""
    for state, label in _CHECKBOX_PATTERN.findall(section_i2):
        if state.lower() != "x":
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-001",
                    message=f"Unchecked Acceptance Criterion in Section I.2: '{label}'.",
                    stage="archive",
                )
            )

    section_ii = _extract_section(content=content, heading="## II. HOW (Implementation Log)")
    if not any(state.lower() == "x" for state, _ in _CHECKBOX_PATTERN.findall(section_ii)):
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-002",
                message="Section II (HOW) must have at least one checked implementation item (- [x]).",
                stage="archive",
            )
        )

    section_iii = _extract_section(content=content, heading="## III. QA (Validation & Quality Gate)")
    if not _has_checked_box(section=section_iii, substring="poetry run python run_qa.py"):
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-003",
                message="Section III (QA) must check off 'poetry run python run_qa.py'.",
                stage="archive",
            )
        )

    qa_output = _extract_section(content=content, heading="### 3. Test & Verification Output")
    cleaned_output = re.sub(r"```[a-zA-Z]*", "", qa_output).strip()
    output_lines = [ln.strip() for ln in cleaned_output.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not output_lines:
        issues.append(
            ValidationIssue(
                code="TSK-ARCH-004",
                message="Section III.3 (Test & Verification Output) must contain recorded test output.",
                stage="archive",
            )
        )

    if check_lessons_learned and task_id:
        ll_path = repo_root / "docs" / "engineering" / "lessons_learned.md"
        if ll_path.exists():
            ll_content = ll_path.read_text(encoding="utf-8")
            if task_id not in ll_content:
                issues.append(
                    ValidationIssue(
                        code="TSK-ARCH-005",
                        message=f"docs/engineering/lessons_learned.md has not been updated or audited for {task_id}.",
                        stage="archive",
                    )
                )

    if check_qa_stamp:
        _validate_qa_stamp(repo_root=repo_root, issues=issues)

    _validate_archive_type_specific(
        content=content,
        section_i3=section_i3,
        section_iii=section_iii,
        task_type=task_type,
        repo_root=repo_root,
        check_spec_drift=check_spec_drift,
        issues=issues,
    )


def _validate_archive_type_specific(
    *,
    content: str,
    section_i3: str,
    section_iii: str,
    task_type: str | None,
    repo_root: Path,
    check_spec_drift: bool,
    issues: list[ValidationIssue],
) -> None:
    """Validate type-specific completion proofs for --stage archive."""
    if task_type == "FEATURE_IMPLEMENTATION":
        matrix_block = _extract_section(content=content, heading="#### Spec Traceability Matrix")
        rows = _parse_spec_matrix_rows(matrix_block=matrix_block)
        for spec_id, _, _, impl, tested, synced in rows:
            for col_name, col_val in (("Implemented", impl), ("Tested", tested), ("Spec Synced", synced)):
                if col_val.strip().lower() != "[x]":
                    issues.append(
                        ValidationIssue(
                            code="TSK-ARCH-FEAT-001",
                            message=f"Spec Traceability Matrix row '{spec_id}' has unchecked '{col_name}' column.",
                            stage="archive",
                        )
                    )
        if check_spec_drift:
            spec_items = scan_specification_items(
                specs_dir=repo_root / "docs" / "product" / "specs",
                repo_root=repo_root,
            )
            drift_records = audit_spec_drift(spec_items=spec_items)
            if drift_records:
                issues.append(
                    ValidationIssue(
                        code="TSK-ARCH-FEAT-002",
                        message=f"Specification drift detected ({len(drift_records)} drifted items); resolve before archiving.",
                        stage="archive",
                    )
                )
    elif task_type == "BUG_FIX":
        if not _WP1_CHECKED_PATTERN.search(section_i3):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-BUG-001",
                    message="BUG_FIX requires WP1 checkbox (- [x] **WP1...) to be checked before archiving.",
                    stage="archive",
                )
            )
        if not _has_checked_box(section=section_iii, substring=BUG_FIX_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-BUG-002",
                    message=f"BUG_FIX Section III must check off '{BUG_FIX_QA_CHECKBOX}'.",
                    stage="archive",
                )
            )
    elif task_type == "REFACTORING":
        if not _has_checked_box(section=section_iii, substring=REFACTORING_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-REF-001",
                    message=f"REFACTORING Section III must check off '{REFACTORING_QA_CHECKBOX}'.",
                    stage="archive",
                )
            )
    elif task_type == "HARNESS_OPTIMIZATION":
        if not _has_checked_box(section=section_iii, substring=HARNESS_QA_CHECKBOX):
            issues.append(
                ValidationIssue(
                    code="TSK-ARCH-HRN-001",
                    message=f"HARNESS_OPTIMIZATION Section III must check off '{HARNESS_QA_CHECKBOX}'.",
                    stage="archive",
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
            _validate_archive_stage(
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


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for tools.task_governance.validator."""
    parser = argparse.ArgumentParser(description="Validate an ASE task markdown document for a lifecycle stage.")
    parser.add_argument("task_file", type=Path, help="Path to the TASK-XXX markdown file.")
    parser.add_argument("--stage", choices=VALID_STAGES, required=True, help="Lifecycle validation stage.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    parser.add_argument("--skip-lessons-check", action="store_true", help="Skip lessons_learned.md audit check.")
    parser.add_argument("--skip-drift-check", action="store_true", help="Skip spec_governance drift check.")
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
