"""Automated Codebase Index Generator.

Scans `src/pacframework/` and `src/pacdesigner/` to generate `docs/product/architecture/code_index.json`
mapping modules to architectural layer, docstring summary, exported AST symbols,
and SHA-256 content hashes for agentic navigation and integrity verification.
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

DEFAULT_INDEX_PATH = Path("docs/product/architecture/code_index.json")
SOURCE_DIRS = [Path("src/pacframework"), Path("src/pacdesigner")]


def compute_normalized_sha256(*, file_path: Path) -> str:
    """Compute SHA-256 hash of file content with normalized LF line endings."""
    raw_bytes = file_path.read_bytes()
    normalized = raw_bytes.replace(b"\r\n", b"\n")
    digest = hashlib.sha256(normalized).hexdigest()
    return f"sha256:{digest}"


def extract_module_summary(*, tree: ast.Module) -> str:
    """Extract the first non-empty line of the module docstring."""
    return get_first_docstring_line(docstring=ast.get_docstring(tree))


def _extract_explicit_all(*, tree: ast.Module) -> list[str] | None:
    """Return sorted string literals from module-level __all__ if explicitly defined."""
    for stmt in tree.body:
        if not isinstance(stmt, ast.Assign) or not isinstance(stmt.value, (ast.List, ast.Tuple)):
            continue
        if any(isinstance(target, ast.Name) and target.id == "__all__" for target in stmt.targets):
            all_symbols = [
                elt.value for elt in stmt.value.elts if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
            ]
            return sorted(set(all_symbols))
    return None


def extract_exported_symbols(*, tree: ast.Module) -> list[str]:
    """Extract public exported symbols from a module AST.

    Respects explicit __all__ lists if defined as string literals;
    otherwise extracts all non-private top-level classes and functions.
    """
    explicit_all = _extract_explicit_all(tree=tree)
    if explicit_all is not None:
        return explicit_all

    symbols: set[str] = {
        stmt.name
        for stmt in tree.body
        if isinstance(stmt, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and not stmt.name.startswith("_")
    }
    return sorted(symbols)


def determine_layer(*, source_root: Path, relative_path: Path) -> str:
    """Determine architectural layer from path relative to source directory."""
    if "pacdesigner" in source_root.parts:
        parts = relative_path.parts
        if len(parts) <= 1:
            return "designer"
        return f"designer.{parts[0]}"

    parts = relative_path.parts
    if len(parts) <= 1:
        return "core"
    return parts[0]


def build_code_index(*, root_dir: Path | None = None) -> dict[str, Any]:
    """Scan framework and designer source and construct the complete codebase index."""
    root = (root_dir or Path()).resolve()
    modules_dict: dict[str, Any] = {}

    for src_dir_rel in SOURCE_DIRS:
        target_dir = root / src_dir_rel
        if not target_dir.is_dir():
            continue

        py_files = sorted(
            [p for p in target_dir.rglob("*.py") if "__pycache__" not in p.parts and not p.name.startswith(".#")]
        )

        for py_file in py_files:
            rel_to_root = py_file.relative_to(root).as_posix()
            rel_to_src = py_file.relative_to(target_dir)

            file_hash = compute_normalized_sha256(file_path=py_file)

            raw_content = py_file.read_text(encoding="utf-8")
            try:
                tree = ast.parse(raw_content, filename=str(py_file))
                summary = extract_module_summary(tree=tree)
                symbols = extract_exported_symbols(tree=tree)
            except SyntaxError:
                summary = ""
                symbols = []

            layer = determine_layer(source_root=src_dir_rel, relative_path=rel_to_src)

            modules_dict[rel_to_root] = {
                "summary": summary,
                "layer": layer,
                "hash": file_hash,
                "symbols": symbols,
            }

    iso_timestamp = datetime.datetime.now(datetime.UTC).isoformat()
    return {
        "version": "1.0",
        "generated_at": iso_timestamp,
        "modules": modules_dict,
    }


def update_code_index_file(
    *,
    index_path: Path | None = None,
    root_dir: Path | None = None,
) -> bool:
    """Generate and write the codebase index file if changes are detected."""
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_INDEX_PATH)

    new_index = build_code_index(root_dir=root)

    if target_path.exists():
        try:
            existing_content = target_path.read_text(encoding="utf-8")
            existing_data = json.loads(existing_content)
            if existing_data.get("modules") == new_index["modules"]:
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


def verify_code_index_sync(*, index_path: Path | None = None, root_dir: Path | None = None) -> list[str]:
    """Verify synchronization between disk modules and the codebase index."""
    root = (root_dir or Path()).resolve()
    target_path = root / (index_path or DEFAULT_INDEX_PATH)

    if not target_path.exists():
        return [f"Codebase index file '{target_path.as_posix()}' does not exist."]

    try:
        index_data = json.loads(target_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Failed to parse codebase index JSON: {exc}"]

    indexed_modules: dict[str, Any] = index_data.get("modules", {})
    current_index = build_code_index(root_dir=root)
    current_modules: dict[str, Any] = current_index["modules"]

    errors: list[str] = []

    for mod_path, cur_info in current_modules.items():
        if mod_path not in indexed_modules:
            errors.append(f"Module '{mod_path}' exists on disk but is missing from codebase index.")
        else:
            idx_info = indexed_modules[mod_path]
            if idx_info.get("hash") != cur_info["hash"]:
                errors.append(
                    f"Hash mismatch for '{mod_path}': disk={cur_info['hash']} vs index={idx_info.get('hash')}"
                )

    for mod_path in indexed_modules:
        if mod_path not in current_modules:
            errors.append(f"Codebase index contains orphaned module '{mod_path}' which does not exist on disk.")

    return errors


# Alias for backward compatibility / API consistency
generate_code_index = build_code_index
update_code_index = update_code_index_file


def main() -> None:
    """CLI entry point for update_code_index."""
    parser = argparse.ArgumentParser(description="Generate and verify pacframework codebase index.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify if code_index.json is synchronized with disk without modifying it.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_INDEX_PATH,
        help=f"Target output file path (default: {DEFAULT_INDEX_PATH})",
    )

    args = parser.parse_args()

    if args.check:
        errors = verify_code_index_sync(index_path=args.output)
        if errors:
            print("Codebase index synchronization check FAILED:")
            for err in errors:
                print(f"  - {err}")
            sys.exit(1)
        print("Codebase index is synchronized with disk.")
        sys.exit(0)

    changed = update_code_index_file(index_path=args.output)
    if changed:
        print(f"Updated codebase index: {args.output}")
    else:
        print(f"Codebase index already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
