"""Command-line interface and execution entrypoint for QA runner."""

import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from tools.ase_compliance.governance.task.qa_hash import compute_qa_content_hash
from tools.runqa.executor import execute_check_suite
from tools.runqa.history import append_qa_run_record, extract_total_test_count
from tools.runqa.logging import LOG_FILE_PATH, append_to_raw_log
from tools.runqa.models import CheckResult
from tools.runqa.prechecks import (
    auto_format_codebase,
    auto_update_indices,
    run_quiet_prechecks,
)
from tools.runqa.reporter import SEPARATOR, format_json_report, print_summary_table
from tools.runqa.runner import build_check_suite, get_demo_game_python, run_check

STAMP_FILE_PATH = LOG_FILE_PATH.parent / "qa_last_run.json"


def _resolve_git_head(*, cwd: Path | None = None) -> str | None:
    """Return current git HEAD commit SHA, or None if unavailable."""
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except OSError:
        return None
    return None


def write_qa_stamp(
    *,
    mode: str,
    passed: bool,
    stamp_path: Path = STAMP_FILE_PATH,
    repo_root: Path | None = None,
) -> Path:
    """Write deterministic machine-readable QA stamp JSON for archive gate verification."""
    stamp_path.parent.mkdir(parents=True, exist_ok=True)
    effective_root = repo_root if repo_root is not None else Path.cwd()
    payload = {
        "mode": mode,
        "git_head": _resolve_git_head(cwd=repo_root),
        "content_hash": compute_qa_content_hash(repo_root=effective_root),
        "passed": passed,
        "timestamp": datetime.now(tz=UTC).isoformat(),
    }
    stamp_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    return stamp_path


def _parse_workers(*, argv: list[str]) -> int | None:
    """Parse optional --workers <N> or --workers=<N> argument from CLI flags."""
    for idx, arg in enumerate(argv):
        if arg.startswith("--workers="):
            raw_val = arg.split("=", 1)[1]
            return int(raw_val) if raw_val.isdigit() and int(raw_val) > 0 else None
        if arg == "--workers" and idx + 1 < len(argv):
            raw_val = argv[idx + 1]
            return int(raw_val) if raw_val.isdigit() and int(raw_val) > 0 else None
    return None


def _flush_results(
    *,
    results: list[CheckResult],
    is_verbose: bool,
    is_json: bool,
) -> None:
    """Flush buffered per-check logs and terminal diagnostics in deterministic suite order."""
    for res in results:
        if res.log_block:
            append_to_raw_log(content=res.log_block)

        if is_json:
            continue

        if is_verbose and res.log_block:
            print(res.log_block, end="")
        elif not res.passed and res.diagnostics:
            print(f"\n{SEPARATOR}")
            print(f"  [DIAGNOSTIC] {res.name} (Return Code: {res.return_code})")
            print(SEPARATOR)
            print(res.diagnostics)
            print(SEPARATOR)


def main(*, args: list[str] | None = None) -> None:
    """Run all QA checks and print a summary.

    Args:
        args: Command-line arguments list (defaults to sys.argv[1:]).
    """
    argv = sys.argv[1:] if args is None else args
    start_time = time.time()
    is_preflight = "--preflight" in argv or "--fast" in argv
    is_verbose = "--verbose" in argv or "-v" in argv
    is_json = "--json" in argv
    is_serial = "--serial" in argv
    max_workers = _parse_workers(argv=argv)

    # Initialize log file
    timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S")
    mode_str = "PRE-FLIGHT STATIC CHECK" if is_preflight else "FULL QA CHECK"
    append_to_raw_log(content=f"QA Run Started: {timestamp_str} | Mode: {mode_str}\n", mode="w")

    demo_python = get_demo_game_python()

    # Phase 1: Mutating pre-checks (formatting & index updates)
    if "--check-only" not in argv:
        if is_verbose:
            auto_format_codebase(separator=SEPARATOR, demo_python=demo_python)
            auto_update_indices(separator=SEPARATOR)
        else:
            run_quiet_prechecks(demo_python=demo_python)

    if not is_json:
        print(f"\n{SEPARATOR}")
        print(f"  Point & Click Adventure — {mode_str}")
        print(SEPARATOR)

    # Phase 2: Read-only verification checks (parallel by default, --serial optional)
    checks = build_check_suite(is_preflight=is_preflight, demo_python=demo_python, serial=is_serial)
    results = execute_check_suite(
        checks=checks,
        serial=is_serial,
        max_workers=max_workers,
        separator=SEPARATOR,
        runner_fn=run_check,
    )

    # Phase 3: Deterministic main-thread log & diagnostic flush
    _flush_results(results=results, is_verbose=is_verbose, is_json=is_json)

    elapsed = time.time() - start_time
    all_passed = all(res.passed for res in results)
    if not is_preflight and "--check-only" not in argv:
        append_qa_run_record(
            duration_s=elapsed,
            passed=all_passed,
            test_count=extract_total_test_count(results=results),
        )
    write_qa_stamp(mode="preflight" if is_preflight else "full", passed=all_passed)

    if is_json:
        payload = format_json_report(
            all_passed=all_passed,
            elapsed_seconds=elapsed,
            log_file_path=LOG_FILE_PATH,
            results=results,
        )
        print(payload)
        sys.exit(0 if all_passed else 1)

    print_summary_table(
        results=results,
        elapsed_seconds=elapsed,
        log_file_path=LOG_FILE_PATH,
        is_preflight=is_preflight,
    )
    sys.exit(0 if all_passed else 1)
