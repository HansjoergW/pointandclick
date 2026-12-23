"""Rule CDE-PYT-022: Enforce explicit LF line endings in text file writers."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    LifecycleStage,
    ProjectRule,
    RuleMetadata,
    Severity,
    Violation,
)

SCANNED_DIRECTORIES = ("tools", "scripts", ".agents")
WRITE_MODE_CHARS = frozenset({"w", "a", "x"})
VALID_OPEN_MODE_CHARS = frozenset("rwax+btU")


def _valid_open_mode(*, node: ast.expr) -> str | None:
    """Return constant string open mode if node is a valid open mode literal."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        val = node.value
        if val and set(val) <= VALID_OPEN_MODE_CHARS:
            return val
    return None


def _extract_open_mode(*, call: ast.Call) -> str | None:
    """Extract constant string mode argument from open() or Path.open() call."""
    for kw in call.keywords:
        if kw.arg == "mode":
            return _valid_open_mode(node=kw.value)

    if isinstance(call.func, ast.Name):
        # Builtin open(file, mode, ...)
        if len(call.args) >= 2:
            return _valid_open_mode(node=call.args[1])
        return None
    if isinstance(call.func, ast.Attribute) and call.args:
        # Path.open(mode, ...) -> args[0]; fallback args[1] for file-like helpers
        for arg in call.args[:2]:
            mode = _valid_open_mode(node=arg)
            if mode is not None:
                return mode
    return None


def _extract_newline_kwarg(*, call: ast.Call) -> tuple[bool, str | None]:
    """Return (has_newline_kwarg, constant_string_value_or_None) for a call node."""
    for kw in call.keywords:
        if kw.arg == "newline":
            if isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                return True, kw.value.value
            return True, None
    return False, None


def _inspect_python_file(*, py_file: Path, rule_id: str) -> list[Violation]:
    """Inspect a single Python file for text file write calls missing explicit LF newline."""
    try:
        source = py_file.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source, filename=str(py_file))
    except SyntaxError:
        return []

    violations: list[Violation] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        # 1. Path.write_text(...)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "write_text":
            has_nl, nl_val = _extract_newline_kwarg(call=node)
            if not has_nl or nl_val != "\n":
                violations.append(
                    Violation(
                        rule_id=rule_id,
                        file_path=py_file,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        severity=Severity.ERROR,
                        message=(
                            "[CDE-PYT-022-C-01] Path.write_text() must explicitly specify newline='\\n' "
                            "to prevent CRLF writes on Windows."
                        ),
                        suggestion='Pass newline="\\n" to write_text().',
                    )
                )
            continue

        # 2. open(..., mode) or Path.open(..., mode)
        is_open = (isinstance(node.func, ast.Name) and node.func.id == "open") or (
            isinstance(node.func, ast.Attribute) and node.func.attr == "open"
        )
        if not is_open:
            continue

        mode = _extract_open_mode(call=node)
        if mode is None or "b" in mode or not any(ch in mode for ch in WRITE_MODE_CHARS):
            continue

        has_nl, nl_val = _extract_newline_kwarg(call=node)
        if not has_nl or nl_val not in ("\n", ""):
            violations.append(
                Violation(
                    rule_id=rule_id,
                    file_path=py_file,
                    line=node.lineno,
                    column=node.col_offset + 1,
                    severity=Severity.ERROR,
                    message=(
                        f"[CDE-PYT-022-C-02] Text-mode open(..., '{mode}') must explicitly specify "
                        "newline='\\n' (or newline='' for csv.writer) to prevent CRLF writes on Windows."
                    ),
                    suggestion='Pass newline="\\n" (or newline="" for csv) to open().',
                )
            )

    return violations


class ExplicitLfLineEndingRule(ProjectRule):
    """Enforces explicit LF newline='\\n' on text file writers under tools/, scripts/, and .agents/ (CDE-PYT-022)."""

    metadata = RuleMetadata(
        id="CDE-PYT-022",
        title="Explicit LF Line Endings in File Writers",
        description=(
            "Require explicit newline='\\n' on Path.write_text() and text-mode open() write calls "
            "in tools/, scripts/, and .agents/."
        ),
        category="code",
        default_severity=Severity.ERROR,
        stages=(LifecycleStage.QA,),
        checks=[
            CheckItem(
                id="CDE-PYT-022-C-01",
                description="Path.write_text() calls explicitly pass newline='\\n'.",
                check_type="Static",
                reference="ExplicitLfLineEndingRule",
            ),
            CheckItem(
                id="CDE-PYT-022-C-02",
                description="Text-mode open() write/append calls explicitly pass newline='\\n' (or '' for CSV).",
                check_type="Static",
                reference="ExplicitLfLineEndingRule",
            ),
        ],
        rationale=(
            "Prevents Windows os.linesep (CRLF) diffs and git warnings from repository file generators "
            "(graduated from LL-IMP-024)."
        ),
        bad_example='path.write_text(content, encoding="utf-8")',
        good_example='path.write_text(content, encoding="utf-8", newline="\\n")',
    )

    def check_project(self, *, context: ProjectContext) -> list[Violation]:
        """Scan Python scripts under tools/, scripts/, and .agents/ for missing LF newline kwargs."""
        violations: list[Violation] = []
        for rel_dir in SCANNED_DIRECTORIES:
            target_dir = context.workspace_root / rel_dir
            if not target_dir.is_dir():
                continue
            for py_file in sorted(target_dir.rglob("*.py")):
                if "__pycache__" in py_file.parts:
                    continue
                violations.extend(_inspect_python_file(py_file=py_file, rule_id=self.metadata.id))
        return violations
