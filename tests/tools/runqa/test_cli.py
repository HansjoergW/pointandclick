"""Unit tests for CLI dispatcher and reporter in tools.runqa."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from tools.ase_compliance.governance.task.qa_hash import compute_qa_content_hash
from tools.runqa.cli import main, write_qa_stamp
from tools.runqa.models import CheckResult, CheckSpec
from tools.runqa.reporter import format_json_report, print_summary_table


def test_format_json_report() -> None:
    """Verify format_json_report serializes CheckResults correctly."""
    results = [
        CheckResult(name="Check 1", passed=True, return_code=0),
        CheckResult(name="Check 2", passed=False, return_code=1, diagnostics="Some diagnostic"),
    ]
    raw_json = format_json_report(
        all_passed=False,
        elapsed_seconds=1.23,
        log_file_path=Path("build/qa_last_run.log"),
        results=results,
    )
    data = json.loads(raw_json)
    assert data["passed"] is False
    assert data["elapsed_seconds"] == 1.23
    assert len(data["checks"]) == 2
    assert data["checks"][0]["passed"] is True
    assert data["checks"][0]["duration_seconds"] == 0.0
    assert data["checks"][1]["diagnostics"] == "Some diagnostic"


def test_print_summary_table_all_passed(capsys) -> None:
    """Verify print_summary_table output when all checks pass."""
    results = [CheckResult(name="Format Check", passed=True, return_code=0)]
    print_summary_table(
        results=results,
        elapsed_seconds=0.5,
        log_file_path=Path("build/qa.log"),
        is_preflight=True,
    )
    captured = capsys.readouterr().out
    assert "[PASS]  Format Check" in captured
    assert "Preflight static checks passed!" in captured


def test_print_summary_table_failed(capsys) -> None:
    """Verify print_summary_table reports failed check count."""
    results = [
        CheckResult(name="Lint Check", passed=False, return_code=1),
    ]
    print_summary_table(
        results=results,
        elapsed_seconds=0.5,
        log_file_path=Path("build/qa.log"),
        is_preflight=False,
    )
    captured = capsys.readouterr().out
    assert "[FAIL]  Lint Check" in captured
    assert "1 check(s) failed: Lint Check" in captured


def test_cli_main_success_exit() -> None:
    """Verify CLI main exits with 0 on all passed checks."""
    dummy_results = [CheckResult(name="Dummy", passed=True, return_code=0)]
    with (
        patch("tools.runqa.cli.build_check_suite", return_value=[CheckSpec(name="Dummy", command=["cmd"], cwd=".")]),
        patch("tools.runqa.cli.run_check", return_value=dummy_results[0]),
        patch("tools.runqa.cli.run_quiet_prechecks"),
        patch("tools.runqa.cli.write_qa_stamp") as mock_stamp,
        pytest.raises(SystemExit) as exc_info,
    ):
        main(args=["--preflight", "--check-only"])
    assert exc_info.value.code == 0
    mock_stamp.assert_called_once_with(mode="preflight", passed=True)


def test_cli_main_failure_exit() -> None:
    """Verify CLI main exits with 1 on failed checks."""
    dummy_results = [CheckResult(name="Dummy", passed=False, return_code=1)]
    with (
        patch("tools.runqa.cli.build_check_suite", return_value=[CheckSpec(name="Dummy", command=["cmd"], cwd=".")]),
        patch("tools.runqa.cli.run_check", return_value=dummy_results[0]),
        patch("tools.runqa.cli.run_quiet_prechecks"),
        patch("tools.runqa.cli.write_qa_stamp") as mock_stamp,
        pytest.raises(SystemExit) as exc_info,
    ):
        main(args=["--preflight", "--check-only"])
    assert exc_info.value.code == 1
    mock_stamp.assert_called_once_with(mode="preflight", passed=False)


def test_write_qa_stamp_creates_json(tmp_path: Path) -> None:
    """Verify write_qa_stamp emits valid machine-readable JSON metadata with content_hash."""
    (tmp_path / "src.py").write_text("x = 1\n", encoding="utf-8")
    stamp_file = tmp_path / "build" / "qa_last_run.json"
    with patch("tools.runqa.cli._resolve_git_head", return_value="abc12345"):
        out = write_qa_stamp(mode="full", passed=True, stamp_path=stamp_file, repo_root=tmp_path)
    assert out == stamp_file
    data = json.loads(stamp_file.read_text(encoding="utf-8"))
    assert data["mode"] == "full"
    assert data["passed"] is True
    assert data["git_head"] == "abc12345"
    assert data["content_hash"] == compute_qa_content_hash(repo_root=tmp_path)
    assert len(data["content_hash"]) == 64
    assert "timestamp" in data


def test_cli_main_passes_serial_and_workers_and_flushes_ordered_logs(capsys) -> None:
    """Verify --serial, --workers, and deterministic main-thread log flushing."""
    specs = [
        CheckSpec(name="First", command=["cmd1"]),
        CheckSpec(name="Second", command=["cmd2"]),
    ]
    ordered_results = [
        CheckResult(name="First", passed=True, return_code=0, log_block="LOG-FIRST\n", duration_seconds=0.5),
        CheckResult(
            name="Second",
            passed=False,
            return_code=1,
            log_block="LOG-SECOND\n",
            diagnostics="ERR-SECOND",
            duration_seconds=0.2,
        ),
    ]
    written_logs: list[str] = []

    def fake_append(*, content: str, mode: str = "a") -> None:
        written_logs.append(content)

    with (
        patch("tools.runqa.cli.build_check_suite", return_value=specs),
        patch("tools.runqa.cli.execute_check_suite", return_value=ordered_results) as mock_exec,
        patch("tools.runqa.cli.append_to_raw_log", side_effect=fake_append),
        patch("tools.runqa.cli.write_qa_stamp"),
        pytest.raises(SystemExit) as exc_info,
    ):
        main(args=["--preflight", "--check-only", "--serial", "--workers", "2"])

    assert exc_info.value.code == 1
    assert mock_exec.call_args.kwargs["serial"] is True
    assert mock_exec.call_args.kwargs["max_workers"] == 2
    assert written_logs[1:] == ["LOG-FIRST\n", "LOG-SECOND\n"]
    out = capsys.readouterr().out
    assert "ERR-SECOND" in out
    assert "[PASS]  First (0.50s)" in out
    assert "[FAIL]  Second (0.20s)" in out
