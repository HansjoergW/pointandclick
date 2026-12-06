"""Unit tests for Full QA run timing history logger (F-TOOL-DASH-006-C-004)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from tools.runqa import cli as runqa_cli
from tools.runqa.history import (
    append_qa_run_record,
    extract_total_test_count,
    load_qa_run_records,
)
from tools.runqa.models import CheckResult


def test_append_and_load_qa_run_records(tmp_path: Path) -> None:
    """Appends valid JSONL records and reads them back chronologically."""
    log_path = tmp_path / "qa_runs.jsonl"
    append_qa_run_record(duration_s=74.123, passed=True, test_count=1250, log_path=log_path)
    append_qa_run_record(duration_s=68.5, passed=False, test_count=1249, log_path=log_path)

    records = load_qa_run_records(log_path=log_path)
    assert len(records) == 2
    assert records[0]["duration_s"] == 74.12
    assert records[0]["passed"] is True
    assert records[0]["test_count"] == 1250
    assert "timestamp" in records[0]
    assert "git_branch" in records[0]
    assert "git_sha" in records[0]
    assert records[1]["passed"] is False


def test_append_qa_run_record_is_fail_safe(tmp_path: Path) -> None:
    """I/O failures never raise exceptions out of append_qa_run_record."""
    bad_path = tmp_path / "blocked"
    bad_path.mkdir()
    # Passing a directory path causes OSError when opening as file; must not raise
    append_qa_run_record(duration_s=10.0, passed=True, test_count=5, log_path=bad_path)


def test_extract_total_test_count_sums_pytest_checks_only() -> None:
    """Sums test counts from pytest CheckResults and ignores non-pytest checks."""
    results = [
        CheckResult(
            name="Ruff Lint Check",
            passed=True,
            return_code=0,
            raw_output="All checks passed!",
            duration_seconds=0.4,
        ),
        CheckResult(
            name="Pytest Functional",
            passed=True,
            return_code=0,
            raw_output="==== 100 passed, 2 skipped in 12.3s ====",
            duration_seconds=12.3,
        ),
        CheckResult(
            name="Pytest Compliance",
            passed=True,
            return_code=0,
            raw_output="==== 45 passed in 3.1s ====",
            duration_seconds=3.1,
        ),
    ]
    assert extract_total_test_count(results=results) == 147
    assert extract_total_test_count(results=[results[0]]) is None


def test_cli_logs_full_qa_only_and_skips_preflight_and_check_only(tmp_path: Path) -> None:
    """Full QA invokes append_qa_run_record; --preflight and --check-only skip it."""
    fake_result = CheckResult(
        name="Pytest Tools",
        passed=True,
        return_code=0,
        raw_output="==== 12 passed in 0.5s ====",
        duration_seconds=0.5,
    )
    with (
        patch.object(runqa_cli, "append_to_raw_log"),
        patch.object(runqa_cli, "get_demo_game_python", return_value="python"),
        patch.object(runqa_cli, "run_quiet_prechecks"),
        patch.object(runqa_cli, "build_check_suite", return_value=[]),
        patch.object(runqa_cli, "execute_check_suite", return_value=[fake_result]),
        patch.object(runqa_cli, "_flush_results"),
        patch.object(runqa_cli, "write_qa_stamp"),
        patch.object(runqa_cli, "print_summary_table"),
        patch.object(runqa_cli, "append_qa_run_record") as mock_append,
        patch.object(runqa_cli.sys, "exit"),
    ):
        runqa_cli.main(args=[])
        assert mock_append.call_count == 1
        assert mock_append.call_args.kwargs["test_count"] == 12
        assert mock_append.call_args.kwargs["passed"] is True

        mock_append.reset_mock()
        runqa_cli.main(args=["--preflight"])
        assert mock_append.call_count == 0

        runqa_cli.main(args=["--check-only"])
        assert mock_append.call_count == 0


def test_load_qa_run_records_ignores_malformed_lines(tmp_path: Path) -> None:
    """Malformed JSON lines in qa_runs.jsonl are gracefully skipped."""
    log_path = tmp_path / "qa_runs.jsonl"
    log_path.write_text(
        json.dumps({"timestamp": "2026-12-06T10:00:00Z", "duration_s": 50.0, "passed": True}) + "\nnot-valid-json\n",
        encoding="utf-8",
    )
    records = load_qa_run_records(log_path=log_path)
    assert len(records) == 1
    assert records[0]["duration_s"] == 50.0
