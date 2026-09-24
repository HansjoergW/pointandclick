"""Automated Test Codebase Index Generator.

Scans `tests/` and generates `docs/product/architecture/test_index.json`
mapping test modules to their test category, docstring summary, test cases/classes,
referenced compliance markers, and SHA-256 content hashes for agentic navigation
and integrity verification.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_TEST_INDEX_PATH = Path("docs/product/architecture/test_index.json")
TESTS_DIR = Path("tests")


def compute_normalized_sha256(*, file_path: Path) -> str:
    """Compute SHA-256 hash of file content with normalized LF line endings.

    Args:
        file_path: Path to the target file.

    Returns:
        Hex-encoded SHA-256 string prefixed with 'sha256:'.
    """
    raw_bytes = file_path.read_bytes()
    normalized = raw_bytes.replace(b"\r\n", b"\n")
    digest = hashlib.sha256(normalized).hexdigest()
    return f"sha256:{digest}"


def extract_module_summary(*, tree: ast.Module) -> str:
    """Extract the first non-empty line of the module docstring.

    Args:
        tree: Parsed AST module node.

    Returns:
        First non-empty line of the docstring or an empty string.
    """
    docstring = ast.get_docstring(tree)
    if not docstring:
        return ""
    for line in docstring.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def determine_test_category(*, relative_path: Path) -> str:
    """Determine test category from path relative to tests/.

    Args:
        relative_path: Relative path under tests/.

    Returns:
        Category string: 'compliance', 'unit', 'integration', 'e2e', 'skills', or 'other'.
    """
    parts = relative_path.parts
    if not parts:
        return "other"
    first = parts[0]
    if first == "compliance":
        return "compliance"
    if first == "skills":
        return "skills"
    if first == "functional":
        if len(parts) > 1 and parts[1] in {"unit", "integration", "e2e"}:
            return parts[1]
        return "functional"
    return first


def extract_test_cases_and_rules(*, tree: ast.Module) -> tuple[list[str], list[str]]:
    """Extract test case names and compliance rule markers from module AST.

    Args:
        tree: Parsed AST module node.

    Returns:
        Tuple of (sorted list of test cases, sorted list of compliance rule IDs).
    """
    test_cases: set[str] = set()
    compliance_rules: set[str] = set()

    for node in ast.walk(tree):
        # Collect test classes and test functions
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            test_cases.add(node.name)
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"):
                    test_cases.add(f"{node.name}.{item.name}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            test_cases.add(node.name)

        # Collect compliance markers: @pytest.mark.compliance("RULE-ID")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for decorator in node.decorator_list:
                rule_id = _extract_compliance_rule_from_decorator(decorator=decorator)
                if rule_id:
                    compliance_rules.add(rule_id)

    return sorted(test_cases), sorted(compliance_rules)


def _extract_compliance_rule_from_decorator(*, decorator: ast.expr) -> str | None:
    """Extract rule ID string from a compliance decorator if matching.

    Matches patterns like `@pytest.mark.compliance("RULE-ID")` or
    `@pytest.mark.compliance(rule="RULE-ID", check="RULE-ID-C-01")`.

    Args:
        decorator: Decorator AST node.

    Returns:
        Compliance rule ID string or None.
    """
    if not isinstance(decorator, ast.Call):
        return None

    func = decorator.func
    # Check for mark.compliance or pytest.mark.compliance
    is_compliance_mark = False
    if isinstance(func, ast.Attribute) and func.attr == "compliance":
        has_attr_mark = isinstance(func.value, ast.Attribute) and func.value.attr == "mark"
        has_name_mark = isinstance(func.value, ast.Name) and func.value.id == "mark"
        is_compliance_mark = has_attr_mark or has_name_mark

    if not is_compliance_mark:
        return None

    # Check keyword argument 'check' first (e.g. check="ARC-GAM-001-C-01")
    for kw in decorator.keywords:
        if kw.arg == "check" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
            return kw.value.value

    # Check keyword argument 'rule'
    for kw in decorator.keywords:
        if kw.arg == "rule" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
            return kw.value.value

    # Check positional args
    if decorator.args:
        first_arg = decorator.args[0]
        if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
            return first_arg.value

    return None


def build_test_index(*, root_dir: Path | None = None) -> dict[str, Any]:
    """Scan tests directory and construct the complete test codebase index.

    Args:
        root_dir: Workspace root directory (defaults to current working directory).

    Returns:
        Dictionary containing index metadata and tests dictionary.
    """
    root = (root_dir or Path()).resolve()
    tests_dir = root / TESTS_DIR

    tests_dict: dict[str, Any] = {}
    py_files = sorted(
        [
            p
            for p in tests_dir.rglob("test_*.py")
            if "__pycache__" not in p.parts
            and not p.name.startswith(".#")
            and p.name != "conftest.py"
            and "resources" not in p.parts
        ]
    )

    for py_file in py_files:
        rel_to_root = py_file.relative_to(root).as_posix()
        rel_to_tests = py_file.relative_to(tests_dir)

        file_hash = compute_normalized_sha256(file_path=py_file)

        raw_content = py_file.read_text(encoding="utf-8")
        try:
            tree = ast.parse(raw_content, filename=str(py_file))
            summary = extract_module_summary(tree=tree)
            test_cases, compliance_rules = extract_test_cases_and_rules(tree=tree)
        except SyntaxError:
            summary = ""
            test_cases = []
            compliance_rules = []

        category = determine_test_category(relative_path=rel_to_tests)

        tests_dict[rel_to_root] = {
            "summary": summary,
            "category": category,
            "hash": file_hash,
            "compliance_rules": compliance_rules,
            "test_cases": test_cases,
        }

    iso_timestamp = datetime.datetime.now(datetime.UTC).isoformat()
    return {
        "version": "1.0",
        "generated_at": iso_timestamp,
        "tests": tests_dict,
    }


def update_test_index_file(
    *,
    index_path: Path | None = None,
    root_dir: Path | None = None,
) -> bool:
    """Generate and write the test codebase index file if changes are detected.

    Preserves generated_at timestamp if test modules and hashes have not changed.

    Args:
        index_path: Target path for test_index.json.
        root_dir: Workspace root directory.

    Returns:
        True if the file was created or updated, False if already up-to-date.
    """
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_TEST_INDEX_PATH)

    new_index = build_test_index(root_dir=root)

    if target_path.exists():
        try:
            existing_content = target_path.read_text(encoding="utf-8")
            existing_data = json.loads(existing_content)
            if existing_data.get("tests") == new_index["tests"]:
                return False
        except (json.JSONDecodeError, OSError):
            pass

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(
        json.dumps(new_index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return True


def verify_test_index_sync(*, index_path: Path | None = None, root_dir: Path | None = None) -> list[str]:
    """Verify synchronization between disk test files and the test index.

    Args:
        index_path: Path to test_index.json.
        root_dir: Workspace root directory.

    Returns:
        List of error description strings. Empty list indicates full sync.
    """
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_TEST_INDEX_PATH)

    if not target_path.exists():
        return [f"Test codebase index file '{target_path.as_posix()}' does not exist."]

    try:
        index_data = json.loads(target_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Failed to parse test codebase index JSON: {exc}"]

    indexed_tests: dict[str, Any] = index_data.get("tests", {})
    current_index = build_test_index(root_dir=root)
    current_tests: dict[str, Any] = current_index["tests"]

    errors: list[str] = []

    # Check for missing or altered test files
    for test_path, cur_info in current_tests.items():
        if test_path not in indexed_tests:
            errors.append(f"Test file '{test_path}' exists on disk but is missing from test index.")
        else:
            idx_info = indexed_tests[test_path]
            if idx_info.get("hash") != cur_info["hash"]:
                errors.append(
                    f"Hash mismatch for '{test_path}': disk={cur_info['hash']} vs index={idx_info.get('hash')}"
                )

    # Check for orphaned test files
    for test_path in indexed_tests:
        if test_path not in current_tests:
            errors.append(f"Test index contains orphaned file '{test_path}' which does not exist on disk.")

    return errors


def main() -> None:
    """CLI entry point for update_test_index.py."""
    parser = argparse.ArgumentParser(description="Generate and verify pacframework test codebase index.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify if test_index.json is synchronized with disk without modifying it.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_TEST_INDEX_PATH,
        help=f"Target output file path (default: {DEFAULT_TEST_INDEX_PATH})",
    )

    args = parser.parse_args()

    if args.check:
        errors = verify_test_index_sync(index_path=args.output)
        if errors:
            print("Test codebase index synchronization check FAILED:")
            for err in errors:
                print(f"  - {err}")
            sys.exit(1)
        print("Test codebase index is synchronized with disk.")
        sys.exit(0)

    changed = update_test_index_file(index_path=args.output)
    if changed:
        print(f"Updated test codebase index: {args.output}")
    else:
        print(f"Test codebase index already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
