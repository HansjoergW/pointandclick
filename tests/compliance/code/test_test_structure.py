"""Compliance tests for functional and unit test directory and file structure."""

from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
FUNCTIONAL_TESTS_DIR = PROJECT_ROOT / "tests" / "functional"
UNIT_TESTS_DIR = FUNCTIONAL_TESTS_DIR / "unit"
SRC_DIR = PROJECT_ROOT / "src"


@pytest.mark.compliance("CDE-TST-002-C-01")
def test_no_loose_tests_in_functional_root() -> None:
    """Verifies that no test_*.py files exist directly in the tests/functional/ root directory."""
    loose_tests = [p.name for p in FUNCTIONAL_TESTS_DIR.glob("test_*.py")]
    assert not loose_tests, (
        f"Loose test files found directly in '{FUNCTIONAL_TESTS_DIR.relative_to(PROJECT_ROOT)}': {loose_tests}. "
        "Move them into 'unit/', 'integration/', or 'e2e/'."
    )


@pytest.mark.compliance("CDE-TST-001-C-01")
def test_unit_tests_mirror_source_structure() -> None:
    """Verifies that each unit test under tests/functional/unit/ mirrors a valid module or package in src/."""
    assert UNIT_TESTS_DIR.exists(), f"Unit tests directory does not exist: {UNIT_TESTS_DIR}"

    violations: list[str] = []

    for test_file in UNIT_TESTS_DIR.rglob("test_*.py"):
        rel_to_unit = test_file.relative_to(UNIT_TESTS_DIR)

        # Expected source file name: strip 'test_' prefix
        module_name = test_file.name
        if module_name.startswith("test_"):
            src_module_name = module_name[5:]  # strip 'test_'
        else:
            src_module_name = module_name

        src_rel_path = rel_to_unit.parent / src_module_name
        expected_src_file = SRC_DIR / src_rel_path

        # If src module file does not exist directly, check if it corresponds to an __init__.py package
        if not expected_src_file.exists():
            pkg_init_path = SRC_DIR / rel_to_unit.parent / module_name[5:].replace(".py", "") / "__init__.py"
            if not pkg_init_path.exists():
                violations.append(
                    f"Unit test '{rel_to_unit}' has no matching source module at "
                    f"'{expected_src_file.relative_to(PROJECT_ROOT)}' or '{pkg_init_path.relative_to(PROJECT_ROOT)}'"
                )

    assert not violations, (
        "Unit tests do not strictly mirror source directory structure:\n" + "\n".join(violations)
    )
