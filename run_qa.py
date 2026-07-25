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

import subprocess
import sys
from dataclasses import dataclass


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

    result = subprocess.run(command, cwd=".")  # noqa: S603
    passed = result.returncode == 0

    status = "PASSED" if passed else "FAILED"
    print(f"\n  -> {name}: {status}")

    return CheckResult(name=name, passed=passed, return_code=result.returncode)


def main() -> None:
    """Run all QA checks and print a summary."""
    print(f"\n{SEPARATOR}")
    print("  Point & Click Adventure — QA Check")
    print(SEPARATOR)

    checks = [
        ("Ruff Format Check", [sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/"]),
        ("Ruff Lint Check", [sys.executable, "-m", "ruff", "check", "src/", "tests/"]),
        ("Pyright Type Check", [sys.executable, "-m", "pyright", "src/"]),
        ("Pytest + Coverage", [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]),
    ]

    results: list[CheckResult] = []
    for name, command in checks:
        results.append(run_check(name, command))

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


if __name__ == "__main__":
    main()
