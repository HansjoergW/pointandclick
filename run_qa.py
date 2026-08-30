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


def run_check(name: str, command: list[str]) -> CheckResult:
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
    json_report_path: Path, min_module_cov: float = 80.0, min_total_cov: float = 90.0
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

    with open(json_report_path, encoding="utf-8") as f:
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


def check_branch_safety() -> CheckResult:
    """Verify single active task and git branch name matching rules.

    Returns:
        CheckResult indicating whether the branch and active task safety rules passed.
    """
    name = "Branch & Active Task Hygiene Check"
    print(f"\n{SEPARATOR}")
    print(f"  {name}")
    print(SEPARATOR)

    # 1. Determine active tasks in docs/engineering/tasks/active/
    active_tasks_dir = Path("docs/engineering/tasks/active")
    active_tasks = [
        f
        for f in active_tasks_dir.glob("*.md")
        if f.name.startswith("TASK-") and f.name != ".gitkeep"
    ]

    # 2. Determine current git branch
    try:
        branch_proc = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True,
            text=True,
            check=True,
            cwd=".",
        )
        current_branch = branch_proc.stdout.strip()
    except Exception as e:
        print(f"  [WARN] Failed to determine git branch: {e}")
        return CheckResult(name=name, passed=True, return_code=0)

    # 3. Determine uncommitted changes in src/ or tests/
    try:
        status_proc = subprocess.run(
            ["git", "status", "--porcelain", "src", "tests"],
            capture_output=True,
            text=True,
            check=True,
            cwd=".",
        )
        dirty_files = [line.strip() for line in status_proc.stdout.splitlines() if line.strip()]
    except Exception as e:
        print(f"  [WARN] Failed to query git status: {e}")
        return CheckResult(name=name, passed=True, return_code=0)

    # Rule 1: Exactly 0 or 1 active task allowed
    if len(active_tasks) > 1:
        print(f"  [FAIL] Multiple active tasks detected in '{active_tasks_dir}':")
        for t in active_tasks:
            print(f"         - {t.name}")
        print("  -> Only one task may be in active status at a time. Please complete or pause previous tasks.")
        print(f"\n  -> {name}: FAILED")
        return CheckResult(name=name, passed=False, return_code=1)

    # Rule 2: If an active task exists, branch must match task ID
    if len(active_tasks) == 1:
        active_task_file = active_tasks[0]
        # Extract task ID prefix e.g. "TASK-076" from "TASK-076-slug.md"
        task_id = active_task_file.stem.split("-")[0] + "-" + active_task_file.stem.split("-")[1]
        task_id_normalized = task_id.lower()

        if current_branch.lower() == "main":
            print(f"  [FAIL] Active task '{active_task_file.name}' present while on 'main' branch.")
            print(f"  -> Please work on a dedicated branch matching '{task_id_normalized}' (e.g. 'feat/{task_id_normalized}-...').")
            print(f"\n  -> {name}: FAILED")
            return CheckResult(name=name, passed=False, return_code=1)

        if task_id_normalized not in current_branch.lower():
            print(f"  [FAIL] Branch mismatch: Current branch '{current_branch}' does not contain active task prefix '{task_id}'.")
            print(f"  -> Expected branch to include '{task_id_normalized}' (e.g. 'feat/{task_id_normalized}-...').")
            print(f"\n  -> {name}: FAILED")
            return CheckResult(name=name, passed=False, return_code=1)

        print(f"  [PASS] Single active task '{active_task_file.name}' matches branch '{current_branch}'.")

    # Rule 3: If no active task and on main, forbid dirty src/tests changes
    elif current_branch == "main" and dirty_files:
        print(f"  [FAIL] Uncommitted changes detected in src/ or tests/ while on branch '{current_branch}':")
        for file_line in dirty_files:
            print(f"         - {file_line}")
        print("  -> Please create an active task and dedicated feature/fix branch for code changes.")
        print(f"\n  -> {name}: FAILED")
        return CheckResult(name=name, passed=False, return_code=1)
    else:
        print(f"  [PASS] Branch '{current_branch}' with 0 active tasks satisfies safety rules.")

    print(f"\n  -> {name}: PASSED")
    return CheckResult(name=name, passed=True, return_code=0)


def main() -> None:
    """Run all QA checks and print a summary."""
    print(f"\n{SEPARATOR}")
    print("  Point & Click Adventure — QA Check")
    print(SEPARATOR)

    checks = [
        ("Ruff Format Check", [sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/"]),
        ("Ruff Lint Check", [sys.executable, "-m", "ruff", "check", "src/", "tests/"]),
        ("Pyright Type Check", [sys.executable, "-m", "pyright", "src/"]),
        ("Pytest Execution", [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]),
    ]

    results: list[CheckResult] = []
    for name, command in checks:
        results.append(run_check(name, command))

    # Evaluate coverage metrics from generated coverage.json
    cov_result = check_coverage_thresholds(
        json_report_path=Path("coverage.json"), min_module_cov=80.0, min_total_cov=90.0
    )
    results.append(cov_result)

    # Evaluate branch safety rule (no uncommitted src/tests changes on main)
    results.append(check_branch_safety())

    # --- Summary ---
    print(f"\n\n{SEPARATOR}")
    print("  SUMMARY")
    print(SEPARATOR)

    all_passed = True
    for r in results:
        icon = "[PASS]" if r.passed else "[FAIL]"
        print(f"  {icon}  {r.name}")
        if not r.passed:
            all_passed = False

    print(SEPARATOR)
    if all_passed:
        print("  All checks passed!")
    else:
        failed = [r.name for r in results if not r.passed]
        print(f"  {len(failed)} check(s) failed: {', '.join(failed)}")
    print(SEPARATOR)
    print()

    if not all_passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
