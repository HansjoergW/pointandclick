"""Architecture Graph & Visualization Package."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tools.arch_graph.dependency_graph import generate_mermaid_graph, update_dependency_graph
    from tools.arch_graph.extractor import extract_modules_and_edges
    from tools.arch_graph.interactive_graph import generate_interactive_html

__all__ = [
    "extract_modules_and_edges",
    "generate_interactive_html",
    "generate_mermaid_graph",
    "update_dependency_graph",
]


def __getattr__(name: str) -> object:  # ruff: ignore[too-many-positional-arguments]
    """Lazy import symbols to prevent runpy sys.modules RuntimeWarning on python -m execution."""
    if name in ("generate_mermaid_graph", "update_dependency_graph"):
        import tools.arch_graph.dependency_graph as _mod

        return getattr(_mod, name)
    if name == "extract_modules_and_edges":
        import tools.arch_graph.extractor as _mod

        return getattr(_mod, name)
    if name == "generate_interactive_html":
        import tools.arch_graph.interactive_graph as _mod

        return getattr(_mod, name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
