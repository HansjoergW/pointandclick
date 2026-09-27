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
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    """Result of a single QA check."""

    name: str
    passed: bool
    return_code: int


SEPARATOR = "=" * 72


def get_demo_game_python() -> str:
    """Resolve Python interpreter for demo_game virtual environment."""
    demo_venv_win = Path("demo_game") / ".venv" / "Scripts" / "python.exe"
    demo_venv_unix = Path("demo_game") / ".venv" / "bin" / "python"
    if demo_venv_win.exists():
        return str(demo_venv_win.resolve())
    if demo_venv_unix.exists():
        return str(demo_venv_unix.resolve())
    return sys.executable


def run_check(*, name: str, command: list[str], cwd: str = ".") -> CheckResult:
    """Run a single QA check and print its output.

    Args:
        name: Human-readable name of the check.
        command: Command and arguments to execute.
        cwd: Working directory for execution (defaults to root ".").

    Returns:
        CheckResult with pass/fail status.
    """
    print(f"\n{SEPARATOR}")
    print(f"  {name}")
    print(SEPARATOR)
    print(f"  Command: {' '.join(command)} (cwd: {cwd})\n")

    result = subprocess.run(command, cwd=cwd)
    passed = result.returncode == 0

    status = "PASSED" if passed else "FAILED"
    print(f"\n  -> {name}: {status}")

    return CheckResult(name=name, passed=passed, return_code=result.returncode)


def auto_format_codebase() -> None:
    """Auto-format and auto-fix simple lint issues before running verification."""
    print(f"\n{SEPARATOR}")
    print("  Pre-Check: Auto-Formatting & Auto-Fixing (Ruff)")
    print(SEPARATOR)

    # Framework auto-format in root
    framework_targets = ["src/", "tests/"]
    existing_framework = [t for t in framework_targets if Path(t).exists()]
    if existing_framework:
        print(f"  Formatting framework targets: {', '.join(existing_framework)}")
        subprocess.run([sys.executable, "-m", "ruff", "format", *existing_framework], cwd=".")
        subprocess.run([sys.executable, "-m", "ruff", "check", "--fix", *existing_framework], cwd=".")

    # Demo game auto-format in demo_game/ context
    demo_python = get_demo_game_python()
    demo_targets = ["src/", "tests/"]
    existing_demo = [t for t in demo_targets if (Path("demo_game") / t).exists()]
    if existing_demo:
        print(f"  Formatting demo_game targets: {', '.join(existing_demo)}")
        subprocess.run([demo_python, "-m", "ruff", "format", *existing_demo], cwd="demo_game")
        subprocess.run([demo_python, "-m", "ruff", "check", "--fix", *existing_demo], cwd="demo_game")


def auto_update_code_index() -> None:
    """Auto-update codebase index (docs/product/architecture/code_index.json) before verification."""
    print(f"\n{SEPARATOR}")
    print("  Pre-Check: Auto-Updating Codebase Index")
    print(SEPARATOR)
    update_script = Path("scripts") / "update_code_index.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def auto_update_test_index() -> None:
    """Auto-update test codebase index (docs/product/architecture/test_index.json) before verification."""
    print(f"\n{SEPARATOR}")
    print("  Pre-Check: Auto-Updating Test Codebase Index")
    print(SEPARATOR)
    update_script = Path("scripts") / "update_test_index.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def main() -> None:
    """Run all QA checks and print a summary."""
    start_time = time.time()
    is_preflight = "--preflight" in sys.argv or "--fast" in sys.argv

    # Optional: Allow --check-only flag for strict CI environments
    if "--check-only" not in sys.argv:
        auto_format_codebase()
        auto_update_code_index()
        auto_update_test_index()

    print(f"\n{SEPARATOR}")
    mode_str = "PRE-FLIGHT STATIC CHECK" if is_preflight else "FULL QA CHECK"
    print(f"  Point & Click Adventure — {mode_str}")
    print(SEPARATOR)

    demo_python = get_demo_game_python()

    checks: list[tuple[str, list[str], str]] = [
        # Framework Checks (Root context)
        ("Ruff Format Check (Framework)", [sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/"], "."),
        ("Ruff Lint Check (Framework)", [sys.executable, "-m", "ruff", "check", "src/", "tests/"], "."),
        ("Pyright Type Check (Framework)", [sys.executable, "-m", "pyright"], "."),
    ]

    if not is_preflight:
        checks.extend(
            [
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
                    ".",
                ),
                (
                    "Pytest Compliance (Framework)",
                    [sys.executable, "-m", "pytest", "tests/compliance/", "-v", "--tb=short"],
                    ".",
                ),
            ]
        )

        # Skill Tests (Executed independently when tests/skills/ exists)
        if Path("tests/skills").exists() and any(Path("tests/skills").glob("test_*.py")):
            checks.append(
                (
                    "Pytest Agent Skills",
                    [sys.executable, "-m", "pytest", "tests/skills/", "-v", "--tb=short"],
                    ".",
                )
            )

    # Demo Game Checks (Isolated demo_game/ context)
    checks.extend(
        [
            (
                "Ruff Format Check (Demo Game)",
                [demo_python, "-m", "ruff", "format", "--check", "src/", "tests/"],
                "demo_game",
            ),
            (
                "Ruff Lint Check (Demo Game)",
                [demo_python, "-m", "ruff", "check", "src/", "tests/"],
                "demo_game",
            ),
            (
                "Pyright Type Check (Demo Game)",
                [demo_python, "-m", "pyright"],
                "demo_game",
            ),
        ]
    )

    if not is_preflight:
        checks.extend(
            [
                (
                    "Pytest Functional (Demo Game)",
                    [demo_python, "-m", "pytest", "tests/test_main.py", "-v", "--tb=short"],
                    "demo_game",
                ),
                (
                    "Pytest Compliance (Demo Game)",
                    [demo_python, "-m", "pytest", "tests/compliance/", "-v", "--tb=short"],
                    "demo_game",
                ),
            ]
        )

    results: list[CheckResult] = []
    for name, command, cwd in checks:
        results.append(run_check(name=name, command=command, cwd=cwd))

    elapsed = time.time() - start_time

    # Print summary table
    print(f"\n{SEPARATOR}")
    print(f"  SUMMARY ({elapsed:.2f}s elapsed)")
    print(SEPARATOR)

    all_passed = True
    for res in results:
        status_tag = "[PASS]" if res.passed else "[FAIL]"
        print(f"  {status_tag:7s} {res.name}")
        if not res.passed:
            all_passed = False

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
        sys.exit(0)
    else:
        failed_count = sum(1 for r in results if not r.passed)
        failed_names = [r.name for r in results if not r.passed]
        print(f"  {failed_count} check(s) failed: {', '.join(failed_names)}")
        print(f"{SEPARATOR}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

