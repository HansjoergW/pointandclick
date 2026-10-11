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
import re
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
    raw_output: str = ""
    diagnostics: str | None = None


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


def should_run_designer_e2e() -> bool:
    """Determine whether pacdesigner E2E tests should be executed."""
    if "--e2e" in sys.argv:
        return True

    # Check git status for changes in src/pacdesigner or tests/functional/e2e/pacdesigner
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


LOG_FILE_PATH = Path("build") / "qa_last_run.log"


def append_to_raw_log(*, content: str, mode: str = "a") -> None:
    """Append or write content to the persistent raw log file."""
    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE_PATH.open(mode, encoding="utf-8", errors="replace") as f:
        f.write(content)


def parse_ruff_output(*, raw: str) -> str:
    """Parse ruff check or format output to extract actionable violation lines.

    Args:
        raw: Raw stdout/stderr string from ruff command.

    Returns:
        Filtered, concise violation listing.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    violations: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        # Concise / standard ruff check format: file:line:col: RULE Message or RULE: Message
        if re.search(r"^.+:\d+:\d+:\s+([a-zA-Z0-9_-]+:?\s+.+)", stripped):
            violations.append(stripped)
        # Default verbose ruff format: rule-name: Message \n --> file:line:col
        elif re.search(r"^[a-zA-Z0-9_-]+:\s+.+", stripped) and i + 1 < len(lines):
            next_line = lines[i + 1].strip()
            if next_line.startswith("-->"):
                location = next_line.removeprefix("-->").strip()
                violations.append(f"{location}: {stripped}")
                i += 1
        # Ruff format check pattern: Would reformat: file.py or file would be reformatted
        elif stripped.startswith("Would reformat:"):
            violations.append(stripped)
        elif "would be reformatted" in stripped and not stripped.startswith("Found"):
            violations.append(stripped)
        i += 1

    return "\n".join(violations)


def parse_pyright_output(*, raw: str) -> str:
    """Parse pyright output to extract only error diagnostic lines and total summary.

    Args:
        raw: Raw stdout/stderr string from pyright command.

    Returns:
        Filtered error diagnostics.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    errors: list[str] = []
    summary_line = ""

    for line in lines:
        stripped = line.strip()
        # Match error diagnostic lines: path:line:col - error: ...
        if " - error: " in stripped:
            errors.append(stripped)
        elif re.search(r"^\d+\s+errors?,\s+\d+\s+warnings?", stripped):
            summary_line = stripped

    if not errors and not summary_line:
        return ""

    result = list(errors)
    if summary_line and summary_line != "0 errors, 0 warnings, 0 informations":
        result.append(summary_line)
    return "\n".join(result)


def parse_pytest_functional_output(*, raw: str) -> str:
    """Parse functional pytest output to extract failures, assertions, and summary info.

    Eliminates progress dots, Pyglet deprecation warnings, and runtime spam.

    Args:
        raw: Raw stdout/stderr string from pytest command.

    Returns:
        Filtered failure details.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    in_failures = False
    in_summary = False
    in_warnings = False

    failure_lines: list[str] = []
    summary_lines: list[str] = []

    for line in lines:
        stripped = line.strip()

        # Section boundaries: match headers like ================== FAILURES ==================
        if re.search(r"^=+\s+FAILURES\s+=+$", stripped) or re.search(r"^=+\s+ERRORS\s+=+$", stripped):
            in_failures = True
            in_warnings = False
            in_summary = False
            continue
        elif re.search(r"^=+\s+warnings summary\s+=+$", stripped):
            in_failures = False
            in_warnings = True
            in_summary = False
            continue
        elif re.search(r"^=+\s+short test summary info\s+=+$", stripped):
            in_failures = False
            in_warnings = False
            in_summary = True
            continue
        elif re.search(r"^=+\s+.+\s+=+$", stripped):
            # Other major section headers (e.g. session starts, passed/failed totals)
            in_failures = False
            in_warnings = False
            in_summary = False
            continue

        if in_failures and not in_warnings:
            # Skip pytest internal frame lines if any, keep test name headers and assertions
            failure_lines.append(line)
        elif in_summary:
            if stripped.startswith("FAILED ") or stripped.startswith("ERROR "):
                summary_lines.append(stripped)

    # Combine failure details and summary
    parts: list[str] = []
    clean_failures = "\n".join(failure_lines).strip()
    clean_summary = "\n".join(summary_lines).strip()

    if clean_failures:
        parts.append(clean_failures)
    if clean_summary:
        parts.append(clean_summary)

    return "\n\n".join(parts)


def parse_pytest_compliance_output(*, raw: str) -> str:
    """Parse compliance test output, extracting actionable rule violations while stripping pytest boilerplates.

    Filters out internal pytest assertion frames (like '> assert not all_violations', 'E AssertionError:')
    and presents structured rule violation blocks ([RULE-ID] ... Problem: ... Fix: ...).

    Args:
        raw: Raw stdout/stderr string from pytest compliance command.

    Returns:
        Filtered actionable compliance violations.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    in_failures = False
    in_summary = False

    violation_lines: list[str] = []
    summary_lines: list[str] = []

    for line in lines:
        stripped = line.strip()

        # Section boundaries
        if re.search(r"^=+\s+FAILURES\s+=+$", stripped) or re.search(r"^=+\s+ERRORS\s+=+$", stripped):
            in_failures = True
            in_summary = False
            continue
        elif re.search(r"^=+\s+warnings summary\s+=+$", stripped):
            in_failures = False
            in_summary = False
            continue
        elif re.search(r"^=+\s+short test summary info\s+=+$", stripped):
            in_failures = False
            in_summary = True
            continue
        elif re.search(r"^=+\s+.+\s+=+$", stripped):
            in_failures = False
            in_summary = False
            continue

        if in_failures:
            # Strip standard pytest test name underlines and python assertion frames
            if re.match(r"^_{3,}\s+test_\w+\s+_{3,}$", stripped):
                violation_lines.append(f"FAILED CHECK: {stripped.strip('_ ')}")
                continue
            if stripped.startswith("E   AssertionError:") or stripped.startswith("AssertionError:"):
                # Clean prefix from assertion message
                msg = re.sub(r"^(?:E\s+)?AssertionError:\s*", "", stripped)
                if msg:
                    violation_lines.append(msg)
                continue
            if stripped.startswith("E   ") or stripped.startswith("> "):
                # Unpack 'E   ' or '>   ' line if it contains guideline violation blocks
                content = re.sub(r"^(?:E\s{1,4}|>\s{1,4})", "", line)
                if any(k in content for k in ("[", "Problem:", "Fix:", "Rule doc:", "Violations:াদে")):
                    violation_lines.append(content)
                continue
            # Keep raw violation lines if they contain structured rules or details
            if any(stripped.startswith(k) for k in ("[", "Problem:", "Fix:", "Rule doc:")) or "violations:" in stripped:
                violation_lines.append(line)
        elif in_summary:
            if stripped.startswith("FAILED ") or stripped.startswith("ERROR "):
                summary_lines.append(stripped)

    parts: list[str] = []
    clean_violations = "\n".join(violation_lines).strip()
    clean_summary = "\n".join(summary_lines).strip()

    if clean_violations:
        parts.append(clean_violations)
    if clean_summary:
        parts.append(clean_summary)

    # Fallback to functional parser if compliance heuristics extracted nothing
    if not parts:
        return parse_pytest_functional_output(raw=raw)

    return "\n\n".join(parts)


# Backwards compatibility alias
parse_pytest_output = parse_pytest_functional_output


def parse_coverage_output(*, raw: str) -> str:
    """Parse pytest-cov output to extract under-threshold coverage reports.

    Args:
        raw: Raw stdout/stderr string from pytest command with coverage.

    Returns:
        Filtered coverage failure lines.
    """
    if not raw.strip():
        return ""

    lines = raw.splitlines()
    coverage_issues: list[str] = []
    fail_summary = ""

    for line in lines:
        stripped = line.strip()
        if "FAIL Required test coverage of" in stripped:
            fail_summary = stripped
        # Match table rows: Name Stmts Miss Cover Missing
        # Check if percentage is below 90%
        match = re.search(r"^(src/\S+)\s+\d+\s+\d+\s+(\d+)%\s*(.*)$", stripped)
        if match:
            cov_pct = int(match.group(2))
            if cov_pct < 90:
                missing = f" (Missing: {match.group(3)})" if match.group(3) else ""
                coverage_issues.append(f"{match.group(1)}: {cov_pct}%{missing}")

    if not fail_summary and not coverage_issues:
        return ""

    result: list[str] = []
    if fail_summary:
        result.append(fail_summary)
    if coverage_issues:
        result.append("Files below 90% target:")
        result.extend(f"  - {issue}" for issue in coverage_issues)
    return "\n".join(result)


def run_check(
    *,
    name: str,
    command: list[str],
    cwd: str = ".",
    verbose: bool = False,
) -> CheckResult:
    """Run a single QA check, buffer output to log file, and extract diagnostics on failure.

    Args:
        name: Human-readable name of the check.
        command: Command and arguments to execute.
        cwd: Working directory for execution (defaults to root ".").
        verbose: If True, streams output directly to stdout.

    Returns:
        CheckResult with pass/fail status and parsed diagnostics.
    """
    cmd_str = " ".join(command)
    header = f"\n{SEPARATOR}\n  {name}\n{SEPARATOR}\n  Command: {cmd_str} (cwd: {cwd})\n\n"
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
        # Route to appropriate tool parser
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

        # Print high-signal diagnostic block if not in verbose mode (verbose already streamed)
        if not verbose and diagnostics:
            print(f"\n{SEPARATOR}")
            print(f"  [DIAGNOSTIC] {name} (Return Code: {result.returncode})")
            print(SEPARATOR)
            print(diagnostics)
            print(SEPARATOR)

    return CheckResult(
        name=name,
        passed=passed,
        return_code=result.returncode,
        raw_output=raw_output,
        diagnostics=diagnostics,
    )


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


def auto_update_module_map() -> None:
    """Auto-update architectural module map (docs/product/architecture/module_map.md) before verification."""
    print(f"\n{SEPARATOR}")
    print("  Pre-Check: Auto-Updating Module Map")
    print(SEPARATOR)
    update_script = Path("scripts") / "update_module_map.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def main() -> None:
    """Run all QA checks and print a summary."""
    start_time = time.time()
    is_preflight = "--preflight" in sys.argv or "--fast" in sys.argv
    is_verbose = "--verbose" in sys.argv or "-v" in sys.argv
    is_json = "--json" in sys.argv

    # Initialize log file
    timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S")
    mode_str = "PRE-FLIGHT STATIC CHECK" if is_preflight else "FULL QA CHECK"
    append_to_raw_log(content=f"QA Run Started: {timestamp_str} | Mode: {mode_str}\n", mode="w")

    # Optional: Allow --check-only flag for strict CI environments
    if "--check-only" not in sys.argv:
        if is_verbose:
            auto_format_codebase()
            auto_update_code_index()
            auto_update_test_index()
            auto_update_module_map()
        else:
            # Run pre-checks quietly
            framework_targets = ["src/", "tests/"]
            existing_framework = [t for t in framework_targets if Path(t).exists()]
            if existing_framework:
                subprocess.run(
                    [sys.executable, "-m", "ruff", "format", *existing_framework],
                    cwd=".",
                    capture_output=True,
                )
                subprocess.run(
                    [sys.executable, "-m", "ruff", "check", "--fix", *existing_framework],
                    cwd=".",
                    capture_output=True,
                )

            demo_python = get_demo_game_python()
            demo_targets = ["src/", "tests/"]
            existing_demo = [t for t in demo_targets if (Path("demo_game") / t).exists()]
            if existing_demo:
                subprocess.run(
                    [demo_python, "-m", "ruff", "format", *existing_demo],
                    cwd="demo_game",
                    capture_output=True,
                )
                subprocess.run(
                    [demo_python, "-m", "ruff", "check", "--fix", *existing_demo],
                    cwd="demo_game",
                    capture_output=True,
                )

            update_code_script = Path("scripts") / "update_code_index.py"
            if update_code_script.exists():
                subprocess.run([sys.executable, str(update_code_script)], cwd=".", capture_output=True)

            update_test_script = Path("scripts") / "update_test_index.py"
            if update_test_script.exists():
                subprocess.run([sys.executable, str(update_test_script)], cwd=".", capture_output=True)

            update_map_script = Path("scripts") / "update_module_map.py"
            if update_map_script.exists():
                subprocess.run([sys.executable, str(update_map_script)], cwd=".", capture_output=True)

    if not is_json:
        print(f"\n{SEPARATOR}")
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

        # E2E Tests (Executed when --e2e is requested or pacdesigner files are modified)
        if should_run_designer_e2e() and Path("tests/functional/e2e/pacdesigner").exists():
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

        # Script Tests (Executed when tests/scripts/ exists)
        if Path("tests/scripts").exists() and any(Path("tests/scripts").glob("test_*.py")):
            checks.append(
                (
                    "Pytest Repository Scripts",
                    [sys.executable, "-m", "pytest", "tests/scripts/", "-v", "--tb=short"],
                    ".",
                )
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
        results.append(run_check(name=name, command=command, cwd=cwd, verbose=is_verbose))

    elapsed = time.time() - start_time
    all_passed = all(res.passed for res in results)

    if is_json:
        payload = {
            "passed": all_passed,
            "elapsed_seconds": round(elapsed, 2),
            "log_file": str(LOG_FILE_PATH),
            "checks": [
                {
                    "name": res.name,
                    "passed": res.passed,
                    "return_code": res.return_code,
                    "diagnostics": res.diagnostics,
                }
                for res in results
            ],
        }
        print(json.dumps(payload, indent=2))
        sys.exit(0 if all_passed else 1)

    # Print summary table
    print(f"\n{SEPARATOR}")
    print(f"  SUMMARY ({elapsed:.2f}s elapsed)")
    print(SEPARATOR)

    for res in results:
        status_tag = "[PASS]" if res.passed else "[FAIL]"
        print(f"  {status_tag:7s} {res.name}")

    print(SEPARATOR)
    print(f"  Full log saved to: {LOG_FILE_PATH.resolve()}")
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

