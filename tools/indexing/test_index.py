"""Automated Test Codebase Index Generator.

Scans `tests/` and generates `docs/product/architecture/test_index.json`
mapping test modules to test category, docstring summary, test cases/classes,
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

from tools.indexing.ast_common import get_first_docstring_line

DEFAULT_TEST_INDEX_PATH = Path("docs/product/architecture/test_index.json")
TESTS_DIR = Path("tests")


def compute_normalized_sha256(*, file_path: Path) -> str:
    """Compute SHA-256 hash of file content with normalized LF line endings."""
    raw_bytes = file_path.read_bytes()
    normalized = raw_bytes.replace(b"\r\n", b"\n")
    digest = hashlib.sha256(normalized).hexdigest()
    return f"sha256:{digest}"


def extract_module_summary(*, tree: ast.Module) -> str:
    """Extract the first non-empty line of the module docstring."""
    return get_first_docstring_line(ast.get_docstring(tree))


def determine_test_category(*, relative_path: Path) -> str:
    """Determine test category from path relative to tests/."""
    parts = relative_path.parts
    if not parts:
        return "other"
    first = parts[0]
    if first == "compliance":
        return "compliance"
    if first == "skills":
        return "skills"
    if first == "tools":
        return "tools"
    if first == "functional":
        if len(parts) > 1 and parts[1] in {"unit", "integration", "e2e"}:
            return parts[1]
        return "functional"
    return first


def _extract_compliance_rule_from_decorator(*, decorator: ast.expr) -> str | None:
    """Extract rule ID string from a compliance decorator if matching."""
    if not isinstance(decorator, ast.Call):
        return None

    func = decorator.func
    is_compliance_mark = False
    if isinstance(func, ast.Attribute) and func.attr == "compliance":
        has_attr_mark = isinstance(func.value, ast.Attribute) and func.value.attr == "mark"
        has_name_mark = isinstance(func.value, ast.Name) and func.value.id == "mark"
        is_compliance_mark = has_attr_mark or has_name_mark

    if not is_compliance_mark:
        return None

    for kw in decorator.keywords:
        if kw.arg == "check" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
            return kw.value.value

    for kw in decorator.keywords:
        if kw.arg == "rule" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
            return kw.value.value

    if decorator.args:
        first_arg = decorator.args[0]
        if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
            return first_arg.value

    return None


def extract_test_cases_and_rules(*, tree: ast.Module) -> tuple[list[str], list[str]]:
    """Extract test case names and compliance rule markers from module AST."""
    test_cases: set[str] = set()
    compliance_rules: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            test_cases.add(node.name)
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"):
                    test_cases.add(f"{node.name}.{item.name}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            test_cases.add(node.name)

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for decorator in node.decorator_list:
                rule_id = _extract_compliance_rule_from_decorator(decorator=decorator)
                if rule_id:
                    compliance_rules.add(rule_id)

    return sorted(test_cases), sorted(compliance_rules)


def build_test_index(*, root_dir: Path | None = None) -> dict[str, Any]:
    """Scan tests directory and construct the complete test codebase index."""
    root = (root_dir or Path()).resolve()
    target_tests_dir = root / TESTS_DIR

    tests_dict: dict[str, Any] = {}
    rule_mapping: dict[str, list[str]] = {}

    if target_tests_dir.is_dir():
        py_files = sorted(
            [p for p in target_tests_dir.rglob("*.py") if "__pycache__" not in p.parts and not p.name.startswith(".#")]
        )

        for py_file in py_files:
            rel_to_root = py_file.relative_to(root).as_posix()
            rel_to_tests = py_file.relative_to(target_tests_dir)

            file_hash = compute_normalized_sha256(file_path=py_file)

            raw_content = py_file.read_text(encoding="utf-8")
            try:
                tree = ast.parse(raw_content, filename=str(py_file))
                summary = extract_module_summary(tree=tree)
                test_cases, rules = extract_test_cases_and_rules(tree=tree)
            except SyntaxError:
                summary = ""
                test_cases = []
                rules = []

            category = determine_test_category(relative_path=rel_to_tests)

            tests_dict[rel_to_root] = {
                "summary": summary,
                "category": category,
                "hash": file_hash,
                "test_cases": test_cases,
                "rules": rules,
            }

            for r in rules:
                rule_mapping.setdefault(r, []).append(rel_to_root)

    for r_id in rule_mapping:
        rule_mapping[r_id] = sorted(set(rule_mapping[r_id]))

    iso_timestamp = datetime.datetime.now(datetime.UTC).isoformat()
    return {
        "version": "1.0",
        "generated_at": iso_timestamp,
        "test_modules": tests_dict,
        "compliance_rules": dict(sorted(rule_mapping.items())),
    }


def update_test_index_file(
    *,
    index_path: Path | None = None,
    root_dir: Path | None = None,
) -> bool:
    """Generate and write the test codebase index file if changes are detected."""
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_TEST_INDEX_PATH)

    new_index = build_test_index(root_dir=root)

    if target_path.exists():
        try:
            existing_content = target_path.read_text(encoding="utf-8")
            existing_data = json.loads(existing_content)
            modules_match = existing_data.get("test_modules") == new_index["test_modules"]
            rules_match = existing_data.get("compliance_rules") == new_index["compliance_rules"]
            if modules_match and rules_match:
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


def verify_test_index_sync(
    *,
    index_path: Path | None = None,
    root_dir: Path | None = None,
) -> list[str]:
    """Verify synchronization between disk test modules and test_index.json."""
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_TEST_INDEX_PATH)

    if not target_path.exists():
        return [f"Test codebase index file '{target_path.as_posix()}' does not exist."]

    try:
        index_data = json.loads(target_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Failed to parse test codebase index JSON: {exc}"]

    indexed_tests: dict[str, Any] = index_data.get("test_modules", {})
    current_index = build_test_index(root_dir=root)
    current_tests: dict[str, Any] = current_index["test_modules"]

    errors: list[str] = []

    for test_path, cur_info in current_tests.items():
        if test_path not in indexed_tests:
            errors.append(f"Test module '{test_path}' exists on disk but is missing from test_index.json.")
        else:
            idx_info = indexed_tests[test_path]
            if idx_info.get("hash") != cur_info["hash"]:
                errors.append(
                    f"Hash mismatch for '{test_path}': disk={cur_info['hash']} vs index={idx_info.get('hash')}"
                )

    for test_path in indexed_tests:
        if test_path not in current_tests:
            errors.append(f"test_index.json contains orphaned test module '{test_path}' which does not exist on disk.")

    return errors


# Aliases
generate_test_index = build_test_index
update_test_index = update_test_index_file


def main() -> None:
    """CLI entry point for update_test_index."""
    parser = argparse.ArgumentParser(description="Generate and verify test codebase index.")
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
