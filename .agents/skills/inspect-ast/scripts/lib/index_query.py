"""Index query functions for code_index.json and test_index.json."""

from __future__ import annotations

import json
from pathlib import Path

from lib.ast_extractor import get_symbol_overview_markdown


def load_code_index(*, root_path: Path | None = None) -> dict[str, object]:
    """Load code_index.json from docs/product/architecture/."""
    candidates = [
        Path("docs/product/architecture/code_index.json"),
        Path.cwd() / "docs" / "product" / "architecture" / "code_index.json",
    ]
    if root_path:
        candidates.insert(0, root_path / "docs" / "product" / "architecture" / "code_index.json")

    for cand in candidates:
        if cand.is_file():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {}


def load_test_index(*, root_path: Path | None = None) -> dict[str, object]:
    """Load test_index.json from docs/product/architecture/."""
    candidates = [
        Path("docs/product/architecture/test_index.json"),
        Path.cwd() / "docs" / "product" / "architecture" / "test_index.json",
    ]
    if root_path:
        candidates.insert(0, root_path / "docs" / "product" / "architecture" / "test_index.json")

    for cand in candidates:
        if cand.is_file():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {}


def resolve_symbol_file_path(*, symbol_name: str) -> Path | list[Path]:
    """Find file path(s) where symbol_name is defined according to code_index.json.

    Returns a single Path if unique match, list of Paths if multiple, or empty list if none.
    """
    index = load_code_index()
    modules = index.get("modules", {}) if isinstance(index, dict) else {}

    matched_paths: list[Path] = []
    for mod_path, mod_info in modules.items():
        if not isinstance(mod_info, dict):
            continue
        symbols = mod_info.get("symbols", [])
        # Check both direct symbol match or class.method prefix
        base_symbol = symbol_name.split(".")[0]
        if symbol_name in symbols or base_symbol in symbols:
            p = Path(str(mod_path))
            if p.is_file() and p not in matched_paths:
                matched_paths.append(p)

    # If multiple matches and one of them is an __init__.py re-export, prefer non-__init__.py definition
    if len(matched_paths) > 1:
        non_init = [p for p in matched_paths if p.name != "__init__.py"]
        if len(non_init) == 1:
            return non_init[0]

    if len(matched_paths) == 1:
        return matched_paths[0]
    return matched_paths


def find_symbol_in_code_index_markdown(*, symbol_name: str, inspect_direct: bool = True) -> str:
    """Find which module defines symbol_name using code_index.json and optionally inspect it."""
    index = load_code_index()
    modules = index.get("modules", {}) if isinstance(index, dict) else {}

    matches: list[tuple[str, str, str]] = []
    for mod_path, mod_info in modules.items():
        if not isinstance(mod_info, dict):
            continue
        symbols = mod_info.get("symbols", [])
        if symbol_name in symbols:
            matches.append((str(mod_path), str(mod_info.get("layer", "unknown")), str(mod_info.get("summary", ""))))

    if not matches:
        return f"Error: Symbol '{symbol_name}' was not found in codebase index (`code_index.json`)."

    lines: list[str] = [
        f"### Codebase Index Matches for `{symbol_name}`",
        f"- **Matches Found:** {len(matches)}",
        "",
    ]
    for mod_path, layer, summary in matches:
        summary_str = f" - _{summary}_" if summary else ""
        lines.append(f"- **`{mod_path}`** (Layer: `{layer}`){summary_str}")

    # If single match or inspect_direct is True, print the symbol details directly
    if inspect_direct and len(matches) == 1:
        first_path = Path(matches[0][0])
        if first_path.is_file():
            lines.append("\n---\n")
            try:
                lines.append(get_symbol_overview_markdown(file_path=first_path, symbol_name=symbol_name))
            except Exception as exc:
                lines.append(f"_Could not extract symbol AST details: {exc}_")

    return "\n".join(lines)


def find_tests_in_test_index_markdown(*, target: str) -> str:
    """Find tests matching target module path, test file, or symbol using test_index.json."""
    index = load_test_index()
    tests = index.get("tests", {}) if isinstance(index, dict) else {}

    normalized_target = target.replace("\\", "/")
    stem = Path(normalized_target).stem
    if stem.startswith("test_"):
        stem = stem[5:]

    matched_files: dict[str, list[str]] = {}

    for test_file, test_info in tests.items():
        if not isinstance(test_info, dict):
            continue
        test_file_norm = str(test_file).replace("\\", "/")
        test_cases = test_info.get("test_cases", [])
        matched_cases: list[str] = []

        if (
            normalized_target in test_file_norm
            or f"test_{stem}" in test_file_norm
            or stem.lower() in test_file_norm.lower()
        ):
            matched_cases.extend(str(tc) for tc in test_cases)
        else:
            for tc in test_cases:
                tc_str = str(tc)
                if target.lower() in tc_str.lower() or stem.lower() in tc_str.lower():
                    matched_cases.append(tc_str)

        if matched_cases:
            matched_files[test_file_norm] = sorted(set(matched_cases))

    lines: list[str] = [
        f"### Test Mapping for `{target}`",
        f"- **Covering Test Files Found:** {len(matched_files)}",
        "",
    ]

    if not matched_files:
        lines.append(f"_No matching tests found in `test_index.json` for `{target}`._")
    else:
        for t_file, cases in matched_files.items():
            lines.append(f"- **`{t_file}`** ({len(cases)} test cases)")
            for case in cases[:10]:
                lines.append(f"  - `{case}`")
            if len(cases) > 10:
                lines.append(f"  - _... and {len(cases) - 10} more test cases_")

    return "\n".join(lines)
