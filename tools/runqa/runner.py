"""Process execution, Python environment resolution, and check runner orchestration."""

import subprocess
import sys
from pathlib import Path

from tools.runqa.logging import append_to_raw_log
from tools.runqa.models import CheckResult
from tools.runqa.parsers import (
    parse_coverage_output,
    parse_pyright_output,
    parse_pytest_compliance_output,
    parse_pytest_functional_output,
    parse_ruff_output,
)


def get_demo_game_python() -> str:
    """Resolve Python interpreter for demo_game virtual environment.

    Returns:
        Absolute or relative path to python executable.
    """
    demo_venv_win = Path("demo_game") / ".venv" / "Scripts" / "python.exe"
    demo_venv_unix = Path("demo_game") / ".venv" / "bin" / "python"
    if demo_venv_win.exists():
        return str(demo_venv_win.resolve())
    if demo_venv_unix.exists():
        return str(demo_venv_unix.resolve())
    return sys.executable


def should_run_designer_e2e() -> bool:
    """Determine whether pacdesigner E2E tests should be executed.

    Returns:
        True if --e2e is present in arguments or git status has changes in pacdesigner / e2e paths.
    """
    if "--e2e" in sys.argv:
        return True

    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=".",
            capture_output=True,
            text=True,
            check=False,
        )
        for line in res.stdout.splitlines():
            path_str = line[3:].strip()
            if "src/pacdesigner" in path_str or "tests/functional/e2e" in path_str:
                return True
    except Exception:
        pass
    return False


def run_check(
    *,
    name: str,
    command: list[str],
    cwd: str = ".",
    verbose: bool = False,
    separator: str = "=" * 72,
) -> CheckResult:
    """Run a single QA check, buffer output to log file, and extract diagnostics on failure.

    Args:
        name: Human-readable name of the check.
        command: Command and arguments to execute.
        cwd: Working directory for execution (defaults to root ".").
        verbose: If True, streams output directly to stdout.
        separator: Visual separator string for terminal diagnostics.

    Returns:
        CheckResult with pass/fail status and parsed diagnostics.
    """
    cmd_str = " ".join(command)
    header = f"\n{separator}\n  {name}\n{separator}\n  Command: {cmd_str} (cwd: {cwd})\n\n"
    append_to_raw_log(content=header)

    if verbose:
        print(header, end="")
        result = subprocess.run(command, cwd=cwd)
        raw_output = ""
    else:
        result = subprocess.run(
            command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        raw_output = result.stdout or ""
        append_to_raw_log(content=raw_output)

    passed = result.returncode == 0
    diagnostics: str | None = None

    if not passed:
        lower_name = name.lower()
        if "ruff" in lower_name:
            diagnostics = parse_ruff_output(raw=raw_output)
        elif "pyright" in lower_name:
            diagnostics = parse_pyright_output(raw=raw_output)
        elif "pytest" in lower_name:
            if "compliance" in lower_name:
                pytest_diag = parse_pytest_compliance_output(raw=raw_output)
            else:
                pytest_diag = parse_pytest_functional_output(raw=raw_output)
            cov_diag = parse_coverage_output(raw=raw_output)
            parts = [d for d in [pytest_diag, cov_diag] if d]
            diagnostics = "\n\n".join(parts) if parts else (raw_output.strip() if not verbose else None)
        else:
            diagnostics = raw_output.strip() if not verbose else None

        if not verbose and diagnostics:
            print(f"\n{separator}")
            print(f"  [DIAGNOSTIC] {name} (Return Code: {result.returncode})")
            print(separator)
            print(diagnostics)
            print(separator)

    return CheckResult(
        name=name,
        passed=passed,
        return_code=result.returncode,
        raw_output=raw_output,
        diagnostics=diagnostics,
    )


def build_check_suite(
    *,
    is_preflight: bool,
    demo_python: str,
) -> list[tuple[str, list[str], str]]:
    """Assemble the sequence of checks to run based on preflight mode.

    Args:
        is_preflight: Whether only fast static checks should be scheduled.
        demo_python: Resolved Python interpreter path for demo_game.

    Returns:
        List of tuples: (check_name, command_arguments, working_directory).
    """
    checks: list[tuple[str, list[str], str]] = [
        ("Ruff Format Check (Framework)", [sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/"], "."),
        ("Ruff Lint Check (Framework)", [sys.executable, "-m", "ruff", "check", "src/", "tests/"], "."),
        ("Pyright Type Check (Framework)", [sys.executable, "-m", "pyright"], "."),
        (
            "ASE Static Compliance Check",
            [sys.executable, "-m", "tools.ase_compliance", "check", "src/", "tests/", "demo_game/src/", "rules/"],
            ".",
        ),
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

        if Path("tests/functional/e2e/pacdesigner").exists():
            checks.append(
                (
                    "Pytest E2E (Scene Designer)",
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        "tests/functional/e2e/pacdesigner/",
                        "-v",
                        "--tb=short",
                    ],
                    ".",
                )
            )

        if Path("tests/tools").exists() and any(Path("tests/tools").rglob("test_*.py")):
            checks.append(
                (
                    "Pytest Tools",
                    [sys.executable, "-m", "pytest", "tests/tools/", "-v", "--tb=short"],
                    ".",
                )
            )

        if Path("tests/scripts").exists() and any(Path("tests/scripts").glob("test_*.py")):
            checks.append(
                (
                    "Pytest Repository Scripts",
                    [sys.executable, "-m", "pytest", "tests/scripts/", "-v", "--tb=short"],
                    ".",
                )
            )

        if Path("tests/skills").exists() and any(Path("tests/skills").glob("test_*.py")):
            checks.append(
                (
                    "Pytest Agent Skills",
                    [sys.executable, "-m", "pytest", "tests/skills/", "-v", "--tb=short"],
                    ".",
                )
            )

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

    return checks
