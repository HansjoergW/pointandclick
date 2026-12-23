"""Process execution, Python environment resolution, and check runner orchestration."""

import subprocess
import sys
import time
from pathlib import Path

from tools.runqa.logging import append_to_raw_log
from tools.runqa.models import CheckResult, CheckSpec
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
    emit_output: bool = True,
) -> CheckResult:
    """Run a single QA check, capture output, and extract diagnostics on failure.

    Args:
        name: Human-readable name of the check.
        command: Command and arguments to execute.
        cwd: Working directory for execution (defaults to root ".").
        verbose: If True and ``emit_output`` is True, prints full buffered output.
        separator: Visual separator string for terminal diagnostics.
        emit_output: If True, writes raw log and prints diagnostics immediately.
            Set to False inside parallel worker threads so the main thread can
            flush logs and terminal output deterministically.

    Returns:
        CheckResult with pass/fail status, buffered log block, duration, and diagnostics.
    """
    started = time.monotonic()
    cmd_str = " ".join(command)
    header = f"\n{separator}\n  {name}\n{separator}\n  Command: {cmd_str} (cwd: {cwd})\n\n"

    result = subprocess.run(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    raw_output = result.stdout or ""
    duration_seconds = time.monotonic() - started
    log_block = header + raw_output

    if emit_output:
        append_to_raw_log(content=log_block)
        if verbose:
            print(log_block, end="")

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
            diagnostics = "\n\n".join(parts) if parts else raw_output.strip()
        else:
            diagnostics = raw_output.strip()

        if emit_output and not verbose and diagnostics:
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
        log_block=log_block,
        duration_seconds=duration_seconds,
    )


def build_check_suite(
    *,
    is_preflight: bool,
    demo_python: str,
    serial: bool = False,
) -> list[CheckSpec]:
    """Assemble the sequence of checks to run based on preflight mode.

    Args:
        is_preflight: Whether only fast static checks should be scheduled.
        demo_python: Resolved Python interpreter path for demo_game.
        serial: Whether execution is forced into single-process serial mode.

    Returns:
        Ordered list of declarative CheckSpec entries with lane assignments.
    """
    checks: list[CheckSpec] = [
        CheckSpec(
            name="Ruff Format Check (Framework)",
            command=[sys.executable, "-m", "ruff", "format", "--check", "src/", "tests/", "tools/"],
            cwd=".",
        ),
        CheckSpec(
            name="Ruff Lint Check (Framework)",
            command=[sys.executable, "-m", "ruff", "check", "src/", "tests/", "tools/"],
            cwd=".",
        ),
        CheckSpec(
            name="Pyright Type Check (Framework)",
            command=[sys.executable, "-m", "pyright"],
            cwd=".",
        ),
        CheckSpec(
            name="ASE Static Compliance Check",
            command=[
                sys.executable,
                "-m",
                "tools.ase_compliance",
                "check",
                "src/",
                "tests/",
                "demo_game/src/",
                "rules/",
                "docs/",
            ],
            cwd=".",
        ),
    ]

    if is_preflight and Path("scripts/audit_docstrings.py").exists():
        checks.append(
            CheckSpec(
                name="Docstring Audit Cache Check",
                command=[sys.executable, "scripts/audit_docstrings.py", "--check"],
                cwd=".",
            )
        )

    if not is_preflight:
        xdist_args = [] if serial else ["-n", "4", "--dist", "loadscope"]
        checks.append(
            CheckSpec(
                name="Pytest Functional (Framework)",
                command=[
                    sys.executable,
                    "-m",
                    "pytest",
                    "tests/functional/",
                    "--ignore=tests/functional/e2e/pacdesigner",
                    "--ignore=tests/functional/e2e/pacframework",
                    *xdist_args,
                    "-v",
                    "--tb=short",
                    "--cov=src",
                    "--cov-report=term-missing",
                    "--cov-report=json:coverage.json",
                ],
                cwd=".",
                lane="gui_serial",
            )
        )

        if Path("tests/functional/e2e/pacdesigner").exists():
            checks.append(
                CheckSpec(
                    name="Pytest E2E (Scene Designer)",
                    command=[
                        sys.executable,
                        "-m",
                        "pytest",
                        "tests/functional/e2e/pacdesigner/",
                        "-v",
                        "--tb=short",
                    ],
                    cwd=".",
                    lane="gui_serial",
                )
            )

        if Path("tests/functional/e2e/pacframework").exists():
            checks.append(
                CheckSpec(
                    name="Pytest E2E (Framework)",
                    command=[
                        sys.executable,
                        "-m",
                        "pytest",
                        "tests/functional/e2e/pacframework/",
                        "-v",
                        "--tb=short",
                    ],
                    cwd=".",
                    lane="gui_serial",
                )
            )

        if Path("tests/tools").exists() and any(Path("tests/tools").rglob("test_*.py")):
            checks.append(
                CheckSpec(
                    name="Pytest Tools",
                    command=[sys.executable, "-m", "pytest", "tests/tools/", "-v", "--tb=short"],
                    cwd=".",
                )
            )

        if Path("tests/scripts").exists() and any(Path("tests/scripts").glob("test_*.py")):
            checks.append(
                CheckSpec(
                    name="Pytest Repository Scripts",
                    command=[sys.executable, "-m", "pytest", "tests/scripts/", "-v", "--tb=short"],
                    cwd=".",
                )
            )

        if Path("tests/skills").exists() and any(Path("tests/skills").glob("test_*.py")):
            checks.append(
                CheckSpec(
                    name="Pytest Agent Skills",
                    command=[sys.executable, "-m", "pytest", "tests/skills/", "-v", "--tb=short"],
                    cwd=".",
                )
            )

    checks.extend(
        [
            CheckSpec(
                name="Ruff Format Check (Demo Game)",
                command=[demo_python, "-m", "ruff", "format", "--check", "src/", "tests/"],
                cwd="demo_game",
            ),
            CheckSpec(
                name="Ruff Lint Check (Demo Game)",
                command=[demo_python, "-m", "ruff", "check", "src/", "tests/"],
                cwd="demo_game",
            ),
            CheckSpec(
                name="Pyright Type Check (Demo Game)",
                command=[demo_python, "-m", "pyright"],
                cwd="demo_game",
            ),
        ]
    )

    if not is_preflight:
        checks.extend(
            [
                CheckSpec(
                    name="Pytest Functional (Demo Game)",
                    command=[demo_python, "-m", "pytest", "tests/test_main.py", "-v", "--tb=short"],
                    cwd="demo_game",
                ),
                CheckSpec(
                    name="Pytest Compliance (Demo Game)",
                    command=[demo_python, "-m", "pytest", "tests/compliance/", "-v", "--tb=short"],
                    cwd="demo_game",
                ),
            ]
        )

    return checks
