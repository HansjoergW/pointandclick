"""Unit tests for specification overview generator (tools.ase_compliance.governance.spec.overview)."""

from __future__ import annotations

from pathlib import Path

from tools.ase_compliance.governance.spec.overview import (
    SpecItem,
    build_mermaid_graph,
    collect_specs,
    generate_domain_readme,
    generate_root_readme,
    update_all_spec_overviews,
)


def test_collect_specs_finds_dsn_specifications() -> None:
    """Validate that collect_specs successfully parses all scaffolded DSN specs."""
    specs = collect_specs()
    dsn_specs = [s for s in specs if s.domain == "dsn"]
    assert len(dsn_specs) >= 7

    context_ids = {s.context_id for s in dsn_specs}
    assert "DSN-SHELL" in context_ids
    assert "DSN-CANVAS" in context_ids
    assert "DSN-COMMAND-UNDO" in context_ids
    assert "DSN-INSPECTOR" in context_ids
    assert "DSN-HIERARCHY" in context_ids
    assert "DSN-PREVIEW-RUNNER" in context_ids
    assert "DSN-PROJECT-IO" in context_ids

    # Check properties
    shell_spec = next(s for s in dsn_specs if s.context_id == "DSN-SHELL")
    assert shell_spec.status in {"DRAFT", "ACTIVE"}
    assert shell_spec.feature_count >= 1
    assert "SPEC-DSN-CANVAS" in shell_spec.related_specs


def test_build_mermaid_graph_renders_subgraphs_and_edges() -> None:
    """Validate that Mermaid graph contains subgraphs and directed dependency edges."""
    sample_specs = [
        SpecItem(
            context_id="DSN-SHELL",
            doc_id="SPEC-DSN-SHELL",
            title="Shell Window",
            status="DRAFT",
            domain="dsn",
            description="Window shell",
            file_path=Path("docs/product/specs/dsn/DSN-SHELL.md"),
            related_specs=["SPEC-DSN-CANVAS"],
            feature_count=1,
        ),
        SpecItem(
            context_id="DSN-CANVAS",
            doc_id="SPEC-DSN-CANVAS",
            title="Canvas",
            status="DRAFT",
            domain="dsn",
            description="Canvas viewport",
            file_path=Path("docs/product/specs/dsn/DSN-CANVAS.md"),
            related_specs=[],
            feature_count=1,
        ),
    ]

    graph = build_mermaid_graph(specs=sample_specs)
    assert "graph TD" in graph
    assert "subgraph DSN" in graph
    assert "DSN-SHELL --> DSN-CANVAS" in graph


def test_generate_root_readme_contains_table_and_diagram() -> None:
    """Validate that generate_root_readme produces valid frontmatter, table, and links."""
    specs = collect_specs()
    readme = generate_root_readme(specs=specs)

    assert "id: SPEC-OVERVIEW-ROOT" in readme
    assert "type: architecture" in readme
    assert "| `dsn` | `[DSN-CANVAS]" in readme
    assert "```mermaid" in readme


def test_generate_domain_readme_for_dsn() -> None:
    """Validate that generate_domain_readme produces domain-specific markdown content."""
    specs = collect_specs()
    readme = generate_domain_readme(domain="dsn", specs=specs)

    assert "id: SPEC-OVERVIEW-DSN" in readme
    assert "type: architecture" in readme
    assert "[DSN-CANVAS]" in readme


def test_update_all_spec_overviews_is_idempotent(tmp_path: Path) -> None:
    """Validate that update_all_spec_overviews creates expected files and is idempotent."""
    # Run against real repo root
    results1 = update_all_spec_overviews()
    results2 = update_all_spec_overviews()

    for path in results1:
        assert path.exists()
        assert results1[path] == results2[path]
        assert len(results1[path]) > 0
