"""Meta-test verifying that all guideline rules of Type: Test are covered by a compliance test."""

import re
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
GUIDELINES_DIR = PROJECT_ROOT / "docs" / "engineering" / "guidelines"
COMPLIANCE_TESTS_DIR = PROJECT_ROOT / "tests" / "compliance"

# Regex patterns
CHECK_ID_PATTERN = re.compile(r"([A-Z]{3}-[A-Z]{3,4}-\d{3}-C-\d{2})")


def _collect_test_ids_from_md_file(md_file: Path, required_test_ids: set[str]) -> None:
    with Path(md_file).open(encoding="utf-8") as f:
        for line in f:
            if "|" not in line:
                continue
            columns = [col.strip() for col in line.split("|")]
            if len(columns) >= 4 and CHECK_ID_PATTERN.match(columns[1]) and columns[3] == "Test":
                required_test_ids.add(columns[1])


def _scan_file_for_test_ids(py_file: Path, required_test_ids: set[str], found_test_ids: set[str]) -> None:
    with Path(py_file).open(encoding="utf-8") as f:
        content = f.read()
    for check_id in required_test_ids:
        if check_id in content:
            found_test_ids.add(check_id)


def test_guideline_test_coverage() -> None:
    """Verifies that all guideline rules of Type: Test have a matching compliance test."""
    required_test_ids: set[str] = set()
    for md_file in GUIDELINES_DIR.rglob("*.md"):
        _collect_test_ids_from_md_file(md_file, required_test_ids)

    assert required_test_ids, "No compliance tests of Type: Test were found in guidelines."

    found_test_ids: set[str] = set()
    search_dirs = [COMPLIANCE_TESTS_DIR, PROJECT_ROOT / "demo_game" / "tests" / "compliance"]
    for search_dir in search_dirs:
        if not search_dir.exists():
            continue
        for py_file in search_dir.rglob("*.py"):
            _scan_file_for_test_ids(py_file, required_test_ids, found_test_ids)

    missing = required_test_ids - found_test_ids
    assert not missing, f"Missing compliance tests for: {sorted(missing)}"
