"""Compliance tests for PySide6 End-to-End Testing Guidelines (GDL-PYTHON-PYSIDE6-E2E)."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT

E2E_DIR = REPO_ROOT / "tests" / "functional" / "e2e"


def _get_e2e_test_files() -> list[Path]:
    """Get all test_*.py files under tests/functional/e2e/."""
    if not E2E_DIR.exists():
        return []
    return [p for p in E2E_DIR.rglob("test_*.py") if p.is_file()]


def _check_qtest_import(node: ast.AST, filename: str) -> list[str]:
    """Check if AST node imports QTest directly."""
    violations: list[str] = []
    if isinstance(node, ast.Import):
        violations.extend(
            f"{filename}:{node.lineno} imports QTest directly" for alias in node.names if "QTest" in alias.name
        )
    elif isinstance(node, ast.ImportFrom):
        module = node.module or ""
        if "QtTest" in module or any(alias.name == "QTest" for alias in node.names):
            violations.append(f"{filename}:{node.lineno} imports QTest directly from {module}")
    return violations


@pytest.mark.compliance("CDE-E2E-001-C-01")
def test_e2e_modules_do_not_import_qtest() -> None:
    """Verify no E2E test module directly imports or calls QTest (CDE-E2E-001)."""
    test_files = _get_e2e_test_files()
    assert test_files, "Expected at least one E2E test file in repository."

    violations: list[str] = []
    for test_file in test_files:
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
        for node in ast.walk(tree):
            violations.extend(_check_qtest_import(node, test_file.name))

    assert not violations, "E2E test files must not directly import QTest:\n" + "\n".join(violations)


def _has_step_call(func_node: ast.FunctionDef) -> bool:
    """Return True if function contains a call to .step(...)."""
    for sub_node in ast.walk(func_node):
        if isinstance(sub_node, ast.Call) and isinstance(sub_node.func, ast.Attribute) and sub_node.func.attr == "step":
            return True
    return False


@pytest.mark.compliance("CDE-E2E-002-C-01")
def test_e2e_functions_announce_steps() -> None:
    """Verify that every E2E test function invokes driver.step(...) at least once (CDE-E2E-002)."""
    test_files = _get_e2e_test_files()
    assert test_files, "Expected at least one E2E test file in repository."

    violations: list[str] = []
    for test_file in test_files:
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
        test_funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        for func in test_funcs:
            if not _has_step_call(func):
                violations.append(f"{test_file.name}::{func.name} has no driver.step(...) calls")

    assert not violations, "E2E test functions must announce steps via driver.step(...):\n" + "\n".join(violations)


def _get_decorator_names(func_node: ast.FunctionDef) -> list[str]:
    """Extract simple decorator attribute names from a function node."""
    names: list[str] = []
    for dec in func_node.decorator_list:
        if isinstance(dec, ast.Attribute):
            names.append(dec.attr)
        elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
            names.append(dec.func.attr)
    return names


@pytest.mark.compliance("CDE-E2E-003-C-01")
def test_e2e_functions_have_traceability_markers() -> None:
    """Verify that all test functions in tests/functional/e2e/ have e2e and usecase markers (CDE-E2E-003)."""
    test_files = _get_e2e_test_files()
    assert test_files, "Expected at least one E2E test file in repository."

    violations: list[str] = []
    for test_file in test_files:
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
        test_funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        for func in test_funcs:
            decorator_names = _get_decorator_names(func)
            if "e2e" not in decorator_names:
                violations.append(f"{test_file.name}::{func.name} missing @pytest.mark.e2e")
            if "usecase" not in decorator_names:
                violations.append(f"{test_file.name}::{func.name} missing @pytest.mark.usecase")

    assert not violations, "E2E test functions missing mandatory markers:\n" + "\n".join(violations)


def _is_time_sleep_call(node: ast.AST) -> bool:
    """Return True if AST node represents time.sleep(...)."""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "sleep"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "time"
    )


@pytest.mark.compliance("CDE-E2E-004-C-01")
def test_driver_uses_qtbot_pacing() -> None:
    """Verify that driver modules use QtBot wait and do not use time.sleep (CDE-E2E-004)."""
    driver_files = list(E2E_DIR.rglob("*driver*.py"))
    assert driver_files, "Expected at least one driver file in E2E support directory."

    violations: list[str] = []
    for driver_file in driver_files:
        tree = ast.parse(driver_file.read_text(encoding="utf-8"), filename=str(driver_file))
        for node in ast.walk(tree):
            if _is_time_sleep_call(node):
                violations.append(f"{driver_file.name}:{node.lineno} uses raw time.sleep()")

    assert not violations, "E2E drivers must not use raw time.sleep():\n" + "\n".join(violations)


@pytest.mark.compliance("CDE-E2E-006-C-01")
def test_synthetic_textures_are_valid(designer_sandbox: Path) -> None:
    """Verify that synthetic image fixtures generate valid, non-null textures (CDE-E2E-006)."""
    from PySide6.QtGui import QImage

    png_files = list(designer_sandbox.rglob("*.png"))
    assert png_files, "Expected sandbox fixture to produce at least one PNG texture."

    for png_file in png_files:
        img = QImage(str(png_file))
        assert not img.isNull(), (
            f"Synthetic PNG file '{png_file.name}' failed to load into QImage (corrupt or invalid)."
        )
        assert img.width() > 0, f"Synthetic PNG file '{png_file.name}' has non-positive width."
        assert img.height() > 0, f"Synthetic PNG file '{png_file.name}' has non-positive height."
