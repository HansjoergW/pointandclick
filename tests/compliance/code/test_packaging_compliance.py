"""Compliance tests for CDE-PYT-004: Python Packaging and Dependency Hygiene."""

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.compliance(rule="CDE-PYT-004", check="CDE-PYT-004-C-01")
def test_pyproject_contains_poetry_or_project_section() -> None:
    """Verifies that pyproject.toml exists and contains project configuration."""
    pyproject_file = PROJECT_ROOT / "pyproject.toml"
    assert pyproject_file.exists(), "pyproject.toml missing in repository root."

    content = pyproject_file.read_text(encoding="utf-8")
    assert "[tool.poetry]" in content or "[project]" in content, (
        "pyproject.toml lacks valid packaging section ([tool.poetry] or [project])."
    )


@pytest.mark.compliance(rule="CDE-PYT-004", check="CDE-PYT-004-C-02")
def test_poetry_lock_exists_in_root() -> None:
    """Verifies that poetry.lock exists in repository root to guarantee reproducible builds."""
    lock_file = PROJECT_ROOT / "poetry.lock"
    assert lock_file.exists(), "poetry.lock must exist in repository root."


@pytest.mark.compliance(rule="CDE-PYT-004", check="CDE-PYT-004-C-03")
def test_requirements_txt_is_absent() -> None:
    """Verifies that no legacy requirements.txt exists in root, enforcing single-source dependencies."""
    req_file = PROJECT_ROOT / "requirements.txt"
    assert not req_file.exists(), "Legacy requirements.txt found in repository root; use Poetry exclusively."
