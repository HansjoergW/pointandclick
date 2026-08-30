"""Meta-test verifying that all guideline rules of Type: Test are covered by a compliance test."""

import re
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
GUIDELINES_DIR = PROJECT_ROOT / "docs" / "engineering" / "guidelines"
COMPLIANCE_TESTS_DIR = PROJECT_ROOT / "tests" / "compliance"

# Regex patterns
CHECK_ID_PATTERN = re.compile(r"([A-Z]{3}-[A-Z]{3,4}-\d{3}-C-\d{2})")


def test_guideline_test_coverage() -> None:
    """Verifies that all guideline rules of Type: Test have a matching compliance test."""
    required_test_ids: set[str] = set()

    # 1. Scan guidelines for checklist items of Type: Test
    for md_file in GUIDELINES_DIR.rglob("*.md"):
        with open(md_file, encoding="utf-8") as f:
            for line in f:
                if "|" in line:
                    columns = [col.strip() for col in line.split("|")]
                    if len(columns) >= 4:
                        check_id = columns[1]
                        check_type = columns[3]
                        if CHECK_ID_PATTERN.match(check_id) and check_type == "Test":
                            required_test_ids.add(check_id)

    assert required_test_ids, "No compliance tests of Type: Test were found in guidelines."

    # 2. Scan compliance test files in both framework and demo_game
    found_test_ids: set[str] = set()
    search_dirs = [COMPLIANCE_TESTS_DIR, PROJECT_ROOT / "demo_game" / "tests" / "compliance"]
    for search_dir in search_dirs:
        if not search_dir.exists():
            continue
        for py_file in search_dir.rglob("*.py"):
            with open(py_file, encoding="utf-8") as f:
                content = f.read()
                for check_id in required_test_ids:
                    if check_id in content:
                        found_test_ids.add(check_id)

    # 3. Assert all required tests are implemented
    missing = required_test_ids - found_test_ids
    assert not missing, f"Missing compliance tests for: {sorted(missing)}"
