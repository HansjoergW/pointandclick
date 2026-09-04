"""QA Check — Runs all quality checks for the Point & Click Adventure project.

Executes in order:
1. Ruff format check (no modifications, just verify)
2. Ruff lint check
3. Pyright type checking
4. Pytest with coverage

All checks run regardless of failures — the full report is always shown.

Usage:
    poetry run python run_qa.py
"""

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    """Result of a single QA check."""

    name: str
    passed: bool
    return_code: int


SEPARATOR = "=" * 72


def run_check(*, name: str, command: list[str]) -> CheckResult:
    """Run a single QA check and print its output.

    Args:
        name: Human-readable name of the check.
        command: Command and arguments to execute.

    Returns:
        CheckResult with pass/fail status.
    """
    print(f"\n{SEPARATOR}")
    print(f"  {name}")
    print(SEPARATOR)
    print(f"  Command: {' '.join(command)}\n")

    result = subprocess.run(command, cwd=".")
    passed = result.returncode == 0

    status = "PASSED" if passed else "FAILED"
    print(f"\n  -> {name}: {status}")

    return CheckResult(name=name, passed=passed, return_code=result.returncode)


def check_coverage_thresholds(
    *, json_report_path: Path, min_module_cov: float = 80.0, min_total_cov: float = 90.0
) -> CheckResult:
    """Validate coverage data against per-module and total thresholds.

    Args:
        json_report_path: Path to coverage.json file.
        min_module_cov: Minimum required coverage percentage for each module.
        min_total_cov: Minimum required total coverage percentage.

    Returns:
        CheckResult indicating whether all coverage thresholds were satisfied.
    """
    name = f"Coverage Thresholds (Per-Module >= {min_module_cov:.0f}%, Total > {min_total_cov:.0f}%)"
    print(f"\n{SEPARATOR}")
    print(f"  {name}")
    print(SEPARATOR)

    if not json_report_path.exists():
        print(f"  [FAIL] Coverage report file not found: {json_report_path}")
        return CheckResult(name=name, passed=False, return_code=1)

    with json_report_path.open(encoding="utf-8") as f:
        data = json.load(f)

    files_data = data.get("files", {})
    module_failures: list[str] = []
    total_statements = 0
    total_covered = 0

    for file_path, info in sorted(files_data.items()):
        summary = info.get("summary", {})
        num_stmts = summary.get("num_statements", 0)
        covered_stmts = summary.get("covered_lines", 0)
        pct = summary.get("percent_covered", 0.0)

        total_statements += num_stmts
        total_covered += covered_stmts

        if num_stmts > 0 and pct < min_module_cov:
            module_failures.append(f"{file_path}: {pct:.1f}% (< {min_module_cov:.0f}%)")

    total_pct = (total_covered / total_statements * 100.0) if total_statements > 0 else 0.0
    passed = True

    print(f"  Total Coverage: {total_pct:.2f}% (Target: > {min_total_cov:.0f}%)")

    if total_pct <= min_total_cov:
        passed = False
        print(f"  [FAIL] Total coverage {total_pct:.2f}% is not above threshold {min_total_cov:.0f}%.")

    if module_failures:
        passed = False
        print(f"  [FAIL] {len(module_failures)} module(s) below {min_module_cov:.0f}% threshold:")
        for fail in module_failures:
            print(f"         - {fail}")
    else:
        print(f"  [PASS] All modules meet or exceed {min_module_cov:.0f}% coverage.")

    status = "PASSED" if passed else "FAILED"
    print(f"\n  -> {name}: {status}")
    return CheckResult(name=name, passed=passed, return_code=0 if passed else 1)


def auto_format_codebase() -> None:
    """Auto-format and auto-fix simple lint issues before running verification."""
    print(f"\n{SEPARATOR}")
    print("  Pre-Check: Auto-Formatting & Auto-Fixing (Ruff)")
    print(SEPARATOR)

    targets = ["src/", "tests/", "demo_game/src/", "demo_game/tests/"]
    existing_targets = [t for t in targets if Path(t).exists()]

    if existing_targets:
        print(f"  Formatting targets: {', '.join(existing_targets)}")
        subprocess.run([sys.executable, "-m", "ruff", "format", *existing_targets], cwd=".")
        subprocess.run([sys.executable, "-m", "ruff", "check", "--fix", *existing_targets], cwd=".")


def main() -> None:
    """Run all QA checks and print a summary."""
    # Optional: Allow --check-only flag for strict CI environments
    if "--check-only" not in sys.argv:
        auto_format_codebase()

    print(f"\n{SEPARATOR}")
    print("  Point & Click Adventure — QA Check")
    print(SEPARATOR)

    checks = [
        ("Ruff Format Check (Framework)", [sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/"]),
        ("Ruff Lint Check (Framework)", [sys.executable, "-m", "ruff", "check", "src/", "tests/"]),
        ("Pyright Type Check (Framework)", [sys.executable, "-m", "pyright", "src/"]),
        ("Pytest Execution (Framework)", [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]),
        (
            "Ruff Format Check (Demo Game)",
            [sys.executable, "-m", "ruff", "format", "--check", "demo_game/src/", "demo_game/tests/"],
        ),
        ("Ruff Lint Check (Demo Game)", [sys.executable, "-m", "ruff", "check", "demo_game/src/", "demo_game/tests/"]),
        ("Pytest Execution (Demo Game)", [sys.executable, "-m", "pytest", "demo_game/tests/", "-v", "--tb=short"]),
    ]


    results: list[CheckResult] = []
    for name, command in checks:
        results.append(run_check(name=name, command=command))

    # Evaluate coverage metrics from generated coverage.json
    cov_result = check_coverage_thresholds(
        json_report_path=Path("coverage.json"), min_module_cov=80.0, min_total_cov=90.0
    )
    results.append(cov_result)

    # Print summary table
    print(f"\n{SEPARATOR}")
    print("  SUMMARY")
    print(SEPARATOR)

    all_passed = True
    for res in results:
        status_tag = "[PASS]" if res.passed else "[FAIL]"
        print(f"  {status_tag:7s} {res.name}")
        if not res.passed:
            all_passed = False

    print(SEPARATOR)
    if all_passed:
        print("  All checks passed!")
        print(SEPARATOR)
        print("  AGENT HAND-OFF DIRECTIVE:")
        print("  - DO NOT commit or push changes automatically.")
        print("  - DO NOT finalize or archive the task.")
        print("  - Present test results and changed files to the user for manual review.")
        print("  - Await explicit user confirmation before proceeding.")
        print(f"{SEPARATOR}\n")
        sys.exit(0)
    else:
        failed_count = sum(1 for r in results if not r.passed)
        failed_names = [r.name for r in results if not r.passed]
        print(f"  {failed_count} check(s) failed: {', '.join(failed_names)}")
        print(f"{SEPARATOR}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
