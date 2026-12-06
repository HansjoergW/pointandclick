"""Append-only Full QA run timing history logger (F-TOOL-DASH-006-C-004)."""

from __future__ import annotations

import json
import logging
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tools.runqa.models import CheckResult

logger = logging.getLogger(__name__)

DEFAULT_QA_HISTORY_PATH = Path("docs/engineering/reports/qa_runs.jsonl")

_PYTEST_SUMMARY_RE = re.compile(r"(\d+)\s+(passed|failed|error|errors|skipped|xfailed|xpassed)")


def _run_git_rev(*, args: list[str], cwd: Path | None = None) -> str:
    """Execute a lightweight git metadata query, returning empty string on failure."""
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except OSError:
        return ""


def extract_total_test_count(*, results: list[CheckResult]) -> int | None:
    """Sum executed pytest test counts across all pytest CheckResults.

    Args:
        results: List of completed CheckResult objects from a QA run.

    Returns:
        Summed integer test count across pytest checks, or ``None`` if no pytest
        summary lines were detected.
    """
    total = 0
    found_any = False
    for res in results:
        if "pytest" not in res.name.lower():
            continue
        lines = res.raw_output.splitlines()
        for line in reversed(lines):
            matches = _PYTEST_SUMMARY_RE.findall(line)
            if matches:
                found_any = True
                total += sum(int(count) for count, _ in matches)
                break
    return total if found_any else None


def append_qa_run_record(
    *,
    duration_s: float,
    passed: bool,
    test_count: int | None,
    log_path: Path = DEFAULT_QA_HISTORY_PATH,
    repo_root: Path | None = None,
) -> None:
    """Append one Full QA run telemetry record to the JSONL history file.

    Strictly fail-safe: I/O or git errors are logged as warnings and never raise.

    Args:
        duration_s: Total wall-clock duration of the Full QA run in seconds.
        passed: True if all QA checks succeeded.
        test_count: Total executed pytest test count or ``None``.
        log_path: Destination JSONL file path.
        repo_root: Optional repository root for git branch/SHA lookup.
    """
    record: dict[str, Any] = {
        "timestamp": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_s": round(float(duration_s), 2),
        "passed": bool(passed),
        "test_count": test_count,
        "git_branch": _run_git_rev(args=["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_root),
        "git_sha": _run_git_rev(args=["rev-parse", "--short", "HEAD"], cwd=repo_root),
    }
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(record) + "\n")
    except OSError as exc:
        logger.warning("Failed to append QA run timing record to %s: %s", log_path, exc)


def load_qa_run_records(*, log_path: Path = DEFAULT_QA_HISTORY_PATH) -> list[dict[str, Any]]:
    """Load all valid Full QA run records from the JSONL history file.

    Args:
        log_path: Path to the JSONL history file.

    Returns:
        Chronological list of parsed QA run dictionaries.
    """
    if not log_path.exists():
        return []
    records: list[dict[str, Any]] = []
    try:
        raw_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    for raw in raw_lines:
        line = raw.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            records.append(parsed)
    return records
