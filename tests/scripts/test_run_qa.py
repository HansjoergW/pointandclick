"""Unit tests for run_qa.py output parsers, CheckResult data model, and runner flags."""

from run_qa import (
    CheckResult,
    parse_coverage_output,
    parse_pyright_output,
    parse_pytest_compliance_output,
    parse_pytest_functional_output,
    parse_pytest_output,
    parse_ruff_output,
)


def test_check_result_defaults() -> None:
    """Verify default values of CheckResult."""
    res = CheckResult(name="Test Check", passed=True, return_code=0)
    assert res.name == "Test Check"
    assert res.passed is True
    assert res.return_code == 0
    assert res.raw_output == ""
    assert res.diagnostics is None


def test_parse_ruff_output_lint_violations() -> None:
    """Verify ruff lint violations are parsed concisely."""
    raw = (
        "src/pacframework/core/scene.py:12:1: E402 Module level import not at top of file\n"
        "src/pacframework/core/scene.py:88:5: F841 Local variable `unused` is assigned to but never used\n"
        "Found 2 errors.\n"
    )
    diagnostics = parse_ruff_output(raw=raw)
    assert "src/pacframework/core/scene.py:12:1: E402 Module level import not at top of file" in diagnostics
    assert (
        "src/pacframework/core/scene.py:88:5: F841 Local variable `unused` is assigned to but never used" in diagnostics
    )
    assert "Found 2 errors." not in diagnostics


def test_parse_ruff_output_formatting_violations() -> None:
    """Verify ruff formatting check violations are extracted."""
    raw = (
        "Would reformat: src/pacframework/core/scene.py\n"
        "Would reformat: tests/test_main.py\n"
        "2 files would be reformatted\n"
    )
    diagnostics = parse_ruff_output(raw=raw)
    assert "Would reformat: src/pacframework/core/scene.py" in diagnostics
    assert "Would reformat: tests/test_main.py" in diagnostics


def test_parse_ruff_output_empty_or_clean() -> None:
    """Verify empty or clean ruff output returns empty diagnostics."""
    assert parse_ruff_output(raw="") == ""
    assert parse_ruff_output(raw="All checks passed!\n") == ""


def test_parse_pyright_output_errors() -> None:
    """Verify pyright errors are extracted and headers/stats are omitted."""
    err1 = (
        r"c:\ieu\projects\pointAndClick\src\pacframework\core\scene.py:45:12 - error: "
        r"Expression of type 'None' cannot be assigned to return type 'Room' (reportReturnType)"
    )
    err2 = (
        r"c:\ieu\projects\pointAndClick\src\pacframework\core\scene.py:52:8 - error: "
        r"Cannot access member 'visible' for type 'Entity | None' (reportOptionalMemberAccess)"
    )
    raw = (
        "Pyright 1.1.390\n"
        "Analyzing 42 files...\n"
        f"{err1}\n"
        f"{err2}\n"
        "2 errors, 0 warnings, 0 informations\n"
        "Completed in 1.45sec\n"
    )
    diagnostics = parse_pyright_output(raw=raw)
    assert r"src\pacframework\core\scene.py:45:12 - error: Expression of type 'None'" in diagnostics
    assert r"src\pacframework\core\scene.py:52:8 - error: Cannot access member 'visible'" in diagnostics
    assert "2 errors, 0 warnings" in diagnostics
    assert "Analyzing 42 files" not in diagnostics
    assert "Completed in" not in diagnostics


def test_parse_pyright_output_clean() -> None:
    """Verify clean pyright run returns empty string."""
    raw = "0 errors, 0 warnings, 0 informations\nCompleted in 0.9s\n"
    assert parse_pyright_output(raw=raw) == ""


def test_parse_pytest_output_failures() -> None:
    """Verify pytest failure extraction isolates assertion and summary without warnings."""
    raw = (
        "============================= test session starts =============================\n"
        "collecting ... collected 150 items\n"
        "tests/functional/test_foo.py ...F...                                     [ 50%]\n"
        "=================================== FAILURES ===================================\n"
        "____________________________ test_sample_failure _____________________________\n"
        "tests/functional/test_foo.py:25: in test_sample_failure\n"
        "    assert result == 42\n"
        "E   AssertionError: assert 10 == 42\n"
        "=============================== warnings summary ===============================\n"
        "site-packages/pyglet/gl/lib.py:12: DeprecationWarning: ctypes deprecated\n"
        "=========================== short test summary info ===========================\n"
        "FAILED tests/functional/test_foo.py::test_sample_failure - AssertionError: assert 10 == 42\n"
        "======================== 1 failed, 149 passed in 2.30s ========================\n"
    )
    diagnostics = parse_pytest_output(raw=raw)
    assert "FAILED tests/functional/test_foo.py::test_sample_failure" in diagnostics
    assert "AssertionError: assert 10 == 42" in diagnostics
    assert "test_sample_failure" in diagnostics
    assert "warnings summary" not in diagnostics
    assert "ctypes deprecated" not in diagnostics
    assert "collecting" not in diagnostics


def test_parse_pytest_output_clean() -> None:
    """Verify passing pytest output produces empty diagnostics."""
    raw = (
        "============================= test session starts =============================\n"
        "........................................................................ [100%]\n"
        "======================== 150 passed in 1.20s ========================\n"
    )
    assert parse_pytest_output(raw=raw) == ""


def test_parse_coverage_output_below_threshold() -> None:
    """Verify coverage failure parser reports failing files."""
    raw = (
        "Name                                    Stmts   Miss  Cover   Missing\n"
        "---------------------------------------------------------------------\n"
        "src/pacframework/core/scene.py             100      5    95%   12-16\n"
        "src/pacframework/core/bad.py               100     30    70%   1-30\n"
        "---------------------------------------------------------------------\n"
        "TOTAL                                      200     35    82%\n"
        "FAIL Required test coverage of 90% not reached. Total coverage: 82.50%\n"
    )
    diagnostics = parse_coverage_output(raw=raw)
    assert "Required test coverage of 90% not reached" in diagnostics
    assert "src/pacframework/core/bad.py" in diagnostics
    assert "70%" in diagnostics
    # Passing file (95%) should not clutter the failure diagnostic
    assert "src/pacframework/core/scene.py" not in diagnostics


def test_parse_pytest_compliance_output_extracts_rules_and_actions() -> None:
    """Verify compliance failure parser extracts actionable rule blocks and omits internal pytest assert frames."""
    raw = (
        "============================= test session starts =============================\n"
        "collecting ... collected 10 items\n"
        "tests/compliance/code/test_docstring_completeness.py F...                 [ 10%]\n"
        "=================================== FAILURES ===================================\n"
        "________________ test_public_functions_have_complete_google_docstrings ________________\n"
        "tests/compliance/code/test_docstring_completeness.py:159: in test_docstrings\n"
        '    assert not all_violations, "Public functions missing docstrings:"\n'
        "E   AssertionError: Public functions missing complete Google docstrings:\n"
        "E   \n"
        "E   [CDE-PYT-016] src/pacframework/core/scene.py:42 in 'render'\n"
        "E     Problem: Public function/method has no docstring.\n"
        "E     Fix: Add a Google-style docstring explaining its purpose, arguments, and return value.\n"
        "=========================== short test summary info ===========================\n"
        "FAILED tests/compliance/code/test_docstring_completeness.py::test_docstrings - AssertionError: ...\n"
        "======================== 1 failed, 9 passed in 0.88s ========================\n"
    )
    diagnostics = parse_pytest_compliance_output(raw=raw)
    assert "FAILED CHECK: test_public_functions_have_complete_google_docstrings" in diagnostics
    assert "[CDE-PYT-016] src/pacframework/core/scene.py:42 in 'render'" in diagnostics
    assert "Problem: Public function/method has no docstring." in diagnostics
    assert "Fix: Add a Google-style docstring" in diagnostics
    # Internal assertion frame shouldn't be dumped
    assert "assert not all_violations" not in diagnostics
    assert "FAILED tests/compliance/code/test_docstring_completeness.py" in diagnostics


def test_parse_pytest_functional_and_alias() -> None:
    """Verify parse_pytest_output is an alias to parse_pytest_functional_output."""
    raw = "=================================== FAILURES ===================================\nE   assert 1 == 2\n"
    assert parse_pytest_output(raw=raw) == parse_pytest_functional_output(raw=raw)
