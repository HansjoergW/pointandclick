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
        (
            "Pytest Functional (Framework)",
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/functional/",
                "-v",
                "--tb=short",
                "--cov=src",
                "--cov-report=term-missing",
                "--cov-report=json:coverage.json",
            ],
        ),
        (
            "Pytest Compliance (Framework)",
            [sys.executable, "-m", "pytest", "tests/compliance/", "-v", "--tb=short"],
        ),
        (
            "Ruff Format Check (Demo Game)",
            [sys.executable, "-m", "ruff", "format", "--check", "demo_game/src/", "demo_game/tests/"],
        ),
        ("Ruff Lint Check (Demo Game)", [sys.executable, "-m", "ruff", "check", "demo_game/src/", "demo_game/tests/"]),
        (
            "Pytest Functional (Demo Game)",
            [sys.executable, "-m", "pytest", "demo_game/tests/test_main.py", "-v", "--tb=short"],
        ),
        (
            "Pytest Compliance (Demo Game)",
            [sys.executable, "-m", "pytest", "demo_game/tests/compliance/", "-v", "--tb=short"],
        ),
    ]

    results: list[CheckResult] = []
    for name, command in checks:
        results.append(run_check(name=name, command=command))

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
