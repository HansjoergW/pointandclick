"""Unit tests for check execution, environment detection, and suite building in tools.runqa.runner."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from tools.runqa.runner import (
    build_check_suite,
    get_demo_game_python,
    run_check,
    should_run_designer_e2e,
)


def test_get_demo_game_python_falls_back(monkeypatch) -> None:
    """Verify get_demo_game_python falls back to sys.executable if venv python doesn't exist."""
    with patch.object(Path, "exists", return_value=False):
        py_exe = get_demo_game_python()
        assert py_exe != ""


def test_should_run_designer_e2e_explicit_flag(monkeypatch) -> None:
    """Verify should_run_designer_e2e returns True when --e2e is in sys.argv."""
    monkeypatch.setattr("sys.argv", ["run_qa.py", "--e2e"])
    assert should_run_designer_e2e() is True


def test_should_run_designer_e2e_git_status() -> None:
    """Verify should_run_designer_e2e inspects git porcelain status."""
    mock_run = MagicMock(return_value=MagicMock(stdout=" M src/pacdesigner/main.py\n"))
    with patch("subprocess.run", mock_run):
        assert should_run_designer_e2e() is True


def test_run_check_success() -> None:
    """Verify run_check returns passing CheckResult on zero exit code."""
    mock_res = MagicMock(returncode=0, stdout="Success output\n")
    with patch("subprocess.run", return_value=mock_res):
        res = run_check(name="Sample Test", command=["python", "--version"])
        assert res.passed is True
        assert res.return_code == 0
        assert res.diagnostics is None
        assert "Success output" in res.raw_output


def test_run_check_failure_with_diagnostics() -> None:
    """Verify run_check extracts diagnostics on failure."""
    mock_res = MagicMock(returncode=1, stdout="src/foo.py:1:1: E402 Import error\nFound 1 error.\n")
    with patch("subprocess.run", return_value=mock_res):
        res = run_check(name="Ruff Lint Check", command=["ruff", "check"])
        assert res.passed is False
        assert res.return_code == 1
        assert res.diagnostics is not None
        assert "E402 Import error" in res.diagnostics


def test_build_check_suite_preflight() -> None:
    """Verify build_check_suite produces only fast static checks in preflight mode."""
    suite = build_check_suite(is_preflight=True, demo_python="python")
    names = [c.name for c in suite]
    assert "Ruff Format Check (Framework)" in names
    assert "Ruff Lint Check (Framework)" in names
    assert "Pyright Type Check (Framework)" in names
    assert "Docstring Audit Cache Check" in names
    assert "Pytest Functional (Framework)" not in names


def test_build_check_suite_full() -> None:
    """Verify build_check_suite includes functional tests and ASE static compliance in full mode."""
    suite = build_check_suite(is_preflight=False, demo_python="python")
    names = [c.name for c in suite]
    assert "Pytest Functional (Framework)" in names
    assert "ASE Static Compliance Check" in names
    assert "Docstring Audit Cache Check" not in names
    assert "Pytest Functional (Demo Game)" in names


def test_build_check_suite_includes_tools_in_ruff_checks() -> None:
    """Verify both Ruff format and Ruff lint checks target src/, tests/, and tools/."""
    for is_preflight in (True, False):
        suite = {c.name: c for c in build_check_suite(is_preflight=is_preflight, demo_python="python")}
        fmt_cmd = suite["Ruff Format Check (Framework)"].command
        lint_cmd = suite["Ruff Lint Check (Framework)"].command
        assert "src/" in fmt_cmd
        assert "tests/" in fmt_cmd
        assert "tools/" in fmt_cmd
        assert "src/" in lint_cmd
        assert "tests/" in lint_cmd
        assert "tools/" in lint_cmd
