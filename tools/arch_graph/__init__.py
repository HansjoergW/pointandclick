"""Architecture Graph & Visualization Package."""

from __future__ import annotations

from tools.arch_graph.dependency_graph import generate_mermaid_graph, update_dependency_graph
from tools.arch_graph.extractor import extract_modules_and_edges
from tools.arch_graph.interactive_graph import generate_interactive_html

__all__ = [
    "extract_modules_and_edges",
    "generate_interactive_html",
    "generate_mermaid_graph",
    "update_dependency_graph",
]

