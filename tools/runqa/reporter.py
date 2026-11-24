"""Reporting utilities for formatting summary tables and JSON output payloads."""

import json
from pathlib import Path

from tools.runqa.models import CheckResult

SEPARATOR: str = "=" * 72


def format_json_report(
    *,
    all_passed: bool,
    elapsed_seconds: float,
    log_file_path: Path,
    results: list[CheckResult],
) -> str:
    """Format QA results into a structured JSON string.

    Args:
        all_passed: Whether all checks passed successfully.
        elapsed_seconds: Total duration of QA check suite in seconds.
        log_file_path: Path to the detailed persistent log file.
        results: List of completed CheckResult objects.

    Returns:
        Formatted JSON string.
    """
    payload = {
        "passed": all_passed,
        "elapsed_seconds": round(elapsed_seconds, 2),
        "log_file": str(log_file_path),
        "checks": [
            {
                "name": res.name,
                "passed": res.passed,
                "return_code": res.return_code,
                "duration_seconds": round(res.duration_seconds, 2),
                "diagnostics": res.diagnostics,
            }
            for res in results
        ],
    }
    return json.dumps(payload, indent=2)


def print_summary_table(
    *,
    results: list[CheckResult],
    elapsed_seconds: float,
    log_file_path: Path,
    is_preflight: bool,
) -> None:
    """Render terminal summary table and final instructions.

    Args:
        results: List of completed CheckResult objects.
        elapsed_seconds: Total duration of QA check suite in seconds.
        log_file_path: Path to the detailed persistent log file.
        is_preflight: Whether running in fast preflight mode.
    """
    all_passed = all(res.passed for res in results)

    print(f"\n{SEPARATOR}")
    print(f"  SUMMARY ({elapsed_seconds:.2f}s elapsed)")
    print(SEPARATOR)

    for res in results:
        status_tag = "[PASS]" if res.passed else "[FAIL]"
        print(f"  {status_tag:7s} {res.name} ({res.duration_seconds:.2f}s)")

    print(SEPARATOR)
    print(f"  Full log saved to: {log_file_path.resolve()}")
    print(SEPARATOR)

    if all_passed:
        if is_preflight:
            print("  Preflight static checks passed! Ready for targeted tests or full QA gate.")
        else:
            print("  All checks passed!")
            print(SEPARATOR)
            print("  AGENT HAND-OFF DIRECTIVE:")
            print("  - DO NOT commit or push changes automatically.")
            print("  - DO NOT finalize or archive the task.")
            print("  - Present test results and changed files to the user for manual review.")
            print("  - Await explicit user confirmation before proceeding.")
        print(f"{SEPARATOR}\n")
    else:
        failed_count = sum(1 for r in results if not r.passed)
        failed_names = [r.name for r in results if not r.passed]
        print(f"  {failed_count} check(s) failed: {', '.join(failed_names)}")
        print(f"{SEPARATOR}\n")
