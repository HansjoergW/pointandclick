"""Unit tests for tools.arch_graph.interactive_graph."""

from __future__ import annotations

from pathlib import Path

from tools.arch_graph.interactive_graph import generate_interactive_html


def test_generate_interactive_html(tmp_path: Path) -> None:
    """Verify HTML generation with embedded JSON data."""
    src_dir = tmp_path / "src" / "pacframework"
    src_dir.mkdir(parents=True)

    (src_dir / "a.py").write_text("import pacframework.b\n", encoding="utf-8")
    (src_dir / "b.py").write_text("import pacframework.a\n", encoding="utf-8")

    out_html = tmp_path / "graph.html"
    changed = generate_interactive_html(
        source_roots=(src_dir,),
        package_prefixes=("pacframework.",),
        out_html=out_html,
    )

    assert changed is True
    assert out_html.exists()
    content = out_html.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in content
    assert "pacframework.a" in content
    assert "pacframework.b" in content
    assert "vis.Network" in content

    # Second call returns False
    assert (
        generate_interactive_html(
            source_roots=(src_dir,),
            package_prefixes=("pacframework.",),
            out_html=out_html,
        )
        is False
    )

