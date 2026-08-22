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

    for test_file in UNIT_TESTS_DIR.rglob("*.py"):
        if test_file.name == "__init__.py":
            continue

        if not test_file.name.startswith("test_"):
            violations.append(
                f"Unit test file '{test_file.relative_to(UNIT_TESTS_DIR)}' does not start with 'test_'."
            )
            continue

        rel_to_unit = test_file.relative_to(UNIT_TESTS_DIR)
        stem_without_test = test_file.stem[5:]  # strip 'test_'

        # Check candidate source paths:
        # 1. Exact match: test_<modulename>.py -> <modulename>.py or <modulename>/__init__.py
        # 2. Subcase match: test_<modulename>_<subcase>.py -> find existing <candidate_prefix>.py in src/
        candidate_src_dir = SRC_DIR / rel_to_unit.parent

        matched = False
        if (candidate_src_dir / f"{stem_without_test}.py").exists():
            matched = True
        elif (candidate_src_dir / stem_without_test / "__init__.py").exists():
            matched = True
        else:
            # Check for subcase: test_<modulename>_<subcase>.py
            parts = stem_without_test.split("_")
            for i in range(len(parts) - 1, 0, -1):
                base_name = "_".join(parts[:i])
                if (candidate_src_dir / f"{base_name}.py").exists():
                    matched = True
                    break
                if (candidate_src_dir / base_name / "__init__.py").exists():
                    matched = True
                    break

        if not matched:
            violations.append(
                f"Unit test '{rel_to_unit}' has no matching source module (or package) under '{candidate_src_dir.relative_to(PROJECT_ROOT)}'"
            )

    assert not violations, (
        "Unit tests do not strictly mirror source directory structure:\n" + "\n".join(violations)
    )

