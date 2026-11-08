"""Unit tests for tools.arch_graph.extractor."""

from __future__ import annotations

from pathlib import Path

from tools.arch_graph.extractor import extract_modules_and_edges


def test_extract_modules_and_edges(tmp_path: Path) -> None:
    """Verify AST extraction of internal module nodes and dependency edges."""
    src_dir = tmp_path / "src" / "pacframework"
    src_dir.mkdir(parents=True)

    mod_a = src_dir / "alpha.py"
    mod_b = src_dir / "beta.py"

    mod_a.write_text("import pacframework.beta\n", encoding="utf-8")
    mod_b.write_text("x = 10\n", encoding="utf-8")

    data = extract_modules_and_edges(
        source_roots=(src_dir,),
        package_prefixes=("pacframework.",),
        include_init=False,
    )

    assert "pacframework.alpha" in data.modules
    assert "pacframework.beta" in data.modules
    assert ("pacframework.alpha", "pacframework.beta") in data.edges

