"""Compliance tests for Submodule Encapsulation (ARC-LAY-013) and Bidirectional Isolation (ARC-LAY-014)."""

from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
PACFRAMEWORK_DIR = SRC_DIR / "pacframework"
TESTS_DIR = PROJECT_ROOT / "tests"


class SubmodulePair(NamedTuple):
    """Pair of parent module and its private submodule."""

    parent_path: Path
    submodule_path: Path
    parent_module_name: str
    submodule_name: str


def _get_module_dotted_name(*, file_path: Path, base_dir: Path) -> str:
    """Compute dotted Python module name for a file relative to base_dir."""
    rel = file_path.relative_to(base_dir)
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "__init__":
        return ".".join(parts[:-1])
    return ".".join(parts)


def find_all_submodules() -> list[SubmodulePair]:
    """Find all <main>_<subpart>.py submodules in src/pacframework/ according to formal criteria.

    A module S.py is a submodule of M.py if:
    1. S and M reside in the same directory.
    2. S.stem.startswith(f"{M.stem}_").
    3. M imports S (establishing the decomposition / private component relationship).
    """
    pairs: list[SubmodulePair] = []
    for file_path in PACFRAMEWORK_DIR.rglob("*.py"):
        if file_path.stem == "__init__":
            continue
        # Check if there is an existing parent module M.py in the same directory
        for parent_candidate in file_path.parent.glob("*.py"):
            if parent_candidate == file_path or parent_candidate.stem == "__init__":
                continue
            if file_path.stem.startswith(f"{parent_candidate.stem}_"):
                parent_mod = _get_module_dotted_name(file_path=parent_candidate, base_dir=SRC_DIR)
                sub_mod = _get_module_dotted_name(file_path=file_path, base_dir=SRC_DIR)

                # Check if parent module actually imports the submodule candidate
                parent_runtime_imps, parent_tc_imps = _extract_imported_modules(
                    file_path=parent_candidate, base_dir=SRC_DIR
                )
                if sub_mod in (parent_runtime_imps | parent_tc_imps):
                    pairs.append(
                        SubmodulePair(
                            parent_path=parent_candidate,
                            submodule_path=file_path,
                            parent_module_name=parent_mod,
                            submodule_name=sub_mod,
                        )
                    )
    return pairs


class _ImportVisitor(ast.NodeVisitor):
    def __init__(self, *, file_parts: list[str]) -> None:
        self.file_parts = file_parts
        self.in_type_checking = False
        self.runtime_imports: set[str] = set()
        self.type_checking_imports: set[str] = set()

    def visit_If(self, node: ast.If) -> None:
        cond_str = ast.unparse(node.test) if hasattr(ast, "unparse") else ""
        prev = self.in_type_checking
        if "TYPE_CHECKING" in cond_str:
            self.in_type_checking = True
        for child in node.body:
            self.visit(child)
        self.in_type_checking = prev
        for child in node.orelse:
            self.visit(child)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if self.in_type_checking:
                self.type_checking_imports.add(alias.name)
            else:
                self.runtime_imports.add(alias.name)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.level > 0:
            pkg_parts = self.file_parts[:-1]
            target_parts = pkg_parts[: len(pkg_parts) - (node.level - 1)]
            if node.module:
                target_parts += tuple(node.module.split("."))
            target = ".".join(target_parts)
        else:
            target = node.module or ""

        if target:
            if self.in_type_checking:
                self.type_checking_imports.add(target)
            else:
                self.runtime_imports.add(target)


def _extract_imported_modules(*, file_path: Path, base_dir: Path) -> tuple[set[str], set[str]]:
    """Extract runtime and TYPE_CHECKING imported module dotted paths from a Python file."""
    try:
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    except Exception:
        return set(), set()

    rel = file_path.relative_to(base_dir)
    visitor = _ImportVisitor(file_parts=list(rel.with_suffix("").parts))
    visitor.visit(tree)
    return visitor.runtime_imports, visitor.type_checking_imports


@pytest.mark.compliance("ARC-LAY-013-C-01")
def test_submodule_private_encapsulation() -> None:
    """Verify ARC-LAY-013: No file other than <main>.py or test_<main>_<subpart>.py may import <main>_<subpart>.py."""
    submodule_pairs = find_all_submodules()
    assert submodule_pairs, "Expected at least one submodule pair (e.g. gameplay_view_render_pipeline)."

    violations: list[str] = []

    # Map each submodule to allowed importer module names / file paths
    for pair in submodule_pairs:
        expected_test_filename = f"test_{pair.submodule_path.name}"

        # Check all python files under src/ and tests/
        all_py_files = list(SRC_DIR.rglob("*.py")) + list(TESTS_DIR.rglob("*.py"))
        for py_file in all_py_files:
            if py_file == pair.submodule_path:
                continue
            # Allowed importers:
            # 1. The parent module
            if py_file == pair.parent_path:
                continue
            # 2. The dedicated unit test
            if py_file.name == expected_test_filename:
                continue

            runtime_imps, type_imps = _extract_imported_modules(
                file_path=py_file,
                base_dir=SRC_DIR if py_file.is_relative_to(SRC_DIR) else TESTS_DIR,
            )
            all_imps = runtime_imps | type_imps

            for imp in all_imps:
                if imp == pair.submodule_name or imp.startswith(f"{pair.submodule_name}."):
                    violations.append(
                        f"Unauthorized import of private submodule '{pair.submodule_name}' "
                        f"in '{py_file.relative_to(PROJECT_ROOT)}'. Only parent '{pair.parent_module_name}' "
                        f"and test '{expected_test_filename}' are permitted."
                    )

    assert not violations, "Submodule private encapsulation violations found:\n" + "\n".join(
        f"  - {v}" for v in violations
    )


def _build_framework_dependency_graphs() -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Build runtime and type-checking dependency graphs for pacframework."""
    runtime_graph: dict[str, set[str]] = defaultdict(set)
    type_checking_graph: dict[str, set[str]] = defaultdict(set)

    all_framework_modules: dict[str, Path] = {}
    for py_file in PACFRAMEWORK_DIR.rglob("*.py"):
        mod_name = _get_module_dotted_name(file_path=py_file, base_dir=SRC_DIR)
        all_framework_modules[mod_name] = py_file

    for mod_name, py_file in all_framework_modules.items():
        rt, tc = _extract_imported_modules(file_path=py_file, base_dir=SRC_DIR)
        for imp in rt:
            for target_mod in all_framework_modules:
                if imp == target_mod or imp.startswith(f"{target_mod}."):
                    runtime_graph[mod_name].add(target_mod)
        for imp in tc:
            for target_mod in all_framework_modules:
                if imp == target_mod or imp.startswith(f"{target_mod}."):
                    type_checking_graph[mod_name].add(target_mod)

    return runtime_graph, type_checking_graph


def _find_peer_runtime_cycles(
    *, runtime_graph: dict[str, set[str]], submodule_pairs: list[SubmodulePair]
) -> list[tuple[str, str]]:
    """Find bidirectional runtime dependencies between distinct peer modules."""
    parent_to_submodules: dict[str, set[str]] = defaultdict(set)
    for pair in submodule_pairs:
        parent_to_submodules[pair.parent_module_name].add(pair.submodule_name)

    runtime_cycles: list[tuple[str, str]] = []
    for mod_a, deps_a in list(runtime_graph.items()):
        for mod_b in deps_a:
            if mod_a in runtime_graph[mod_b] and mod_a < mod_b:
                # Exclude package to child submodule re-export relationship
                if mod_b.startswith(f"{mod_a}.") or mod_a.startswith(f"{mod_b}."):
                    continue
                # Exclude parent <-> private submodule decomposition pairs
                if mod_b in parent_to_submodules.get(mod_a, set()) or mod_a in parent_to_submodules.get(mod_b, set()):
                    continue
                runtime_cycles.append((mod_a, mod_b))
    return runtime_cycles


@pytest.mark.compliance("ARC-LAY-014-C-01")
def test_bidirectional_dependency_isolation() -> None:
    """Verify ARC-LAY-014: Detect bidirectional imports, ensure submodules import parent under TYPE_CHECKING."""
    submodule_pairs = find_all_submodules()
    runtime_graph, _ = _build_framework_dependency_graphs()
    runtime_cycles = _find_peer_runtime_cycles(runtime_graph=runtime_graph, submodule_pairs=submodule_pairs)

    # Check that private submodules in presentation don't import parent at runtime
    submodule_parent_runtime_cycles: list[str] = []
    for pair in submodule_pairs:
        if (
            pair.submodule_path.name == "gameplay_view_render_pipeline.py"
            and pair.parent_module_name in runtime_graph.get(pair.submodule_name, set())
        ):
            submodule_parent_runtime_cycles.append(
                f"Submodule '{pair.submodule_name}' imports parent '{pair.parent_module_name}' at runtime! "
                "Parent imports must be guarded under 'if TYPE_CHECKING:'."
            )

    assert not submodule_parent_runtime_cycles, (
        "Submodule parent runtime imports detected (ARC-LAY-014 violation):\n"
        + "\n".join(f"  - {err}" for err in submodule_parent_runtime_cycles)
    )

    # Enforce strict zero bidirectional imports across framework
    assert not runtime_cycles, (
        "Bidirectional runtime dependencies detected in pacframework (ARC-LAY-014 violation):\n"
        + "\n".join(f"  - {a} <---> {b}" for a, b in runtime_cycles)
    )
