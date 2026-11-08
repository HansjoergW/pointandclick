"""Unit tests for tools.arch_graph.dependency_graph."""

from __future__ import annotations

from pathlib import Path

from tools.arch_graph.dependency_graph import generate_mermaid_graph, update_dependency_graph


def test_generate_mermaid_graph(tmp_path: Path) -> None:
    """Verify Mermaid graph syntax and edge formatting."""
    src_dir = tmp_path / "src" / "pacframework"
    src_dir.mkdir(parents=True)

    (src_dir / "a.py").write_text("from pacframework.b import helper\n", encoding="utf-8")
    (src_dir / "b.py").write_text("def helper(): pass\n", encoding="utf-8")

    mermaid = generate_mermaid_graph(
        source_roots=(src_dir,),
        package_prefixes=("pacframework.",),
    )

    assert "```mermaid" in mermaid
    assert "graph TD" in mermaid
    assert "pacframework_a --> pacframework_b" in mermaid


def test_update_dependency_graph(tmp_path: Path) -> None:
    """Verify markdown output file generation."""
    src_dir = tmp_path / "src" / "pacframework"
    src_dir.mkdir(parents=True)
    (src_dir / "a.py").write_text("x = 1\n", encoding="utf-8")

    out_file = tmp_path / "graph.md"
    assert update_dependency_graph(out_file=out_file, source_roots=(src_dir,)) is True
    assert out_file.exists()
    assert "ARC-MODULE-DEPENDENCIES-GRAPH" in out_file.read_text(encoding="utf-8")

    # Second call returns False
    assert update_dependency_graph(out_file=out_file, source_roots=(src_dir,)) is False

