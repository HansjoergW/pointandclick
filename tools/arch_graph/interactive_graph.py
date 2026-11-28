"""Generate an interactive HTML dependency graph viewer using Vis.js."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.arch_graph.extractor import extract_modules_and_edges
from tools.arch_graph.html_templates import COLOR_PALETTE, HTML_PAGE_TEMPLATE, HUB_KEYWORDS

DEFAULT_HTML_PATH = Path("docs/product/architecture/dependency_graph.html")


def generate_interactive_html(
    *,
    source_roots: tuple[Path, ...] = (Path("src/pacframework"), Path("src/pacdesigner")),
    package_prefixes: tuple[str, ...] = ("pacframework.", "pacdesigner."),
    out_html: Path = DEFAULT_HTML_PATH,
) -> bool:
    """Analyze Python files and generate an interactive standalone HTML with Vis.js."""
    data = extract_modules_and_edges(
        source_roots=source_roots,
        package_prefixes=package_prefixes,
        include_init=False,
    )

    out_degree_map: dict[str, int] = {m: 0 for m in data.modules}
    in_degree_map: dict[str, int] = {m: 0 for m in data.modules}

    for src, dst in data.edges:
        out_degree_map[src] = out_degree_map.get(src, 0) + 1
        in_degree_map[dst] = in_degree_map.get(dst, 0) + 1

    bidirectional_pairs: set[frozenset[str]] = set()
    for src, dst in data.edges:
        if (dst, src) in data.edges:
            bidirectional_pairs.add(frozenset([src, dst]))

    nodes: list[dict[str, object]] = []
    for mod in sorted(data.modules):
        parts = mod.split(".")
        is_designer = mod.startswith("pacdesigner.")
        if is_designer:
            group = parts[1] if len(parts) > 1 else "designer"
            short_name = f"🎨 {mod.replace('pacdesigner.', '')}"
            border_color = "#c084fc"
            border_width = 2
        else:
            group = parts[1] if len(parts) > 1 else "root"
            short_name = mod.replace("pacframework.", "")
            border_color = "#1e293b"
            border_width = 1

        bg_color = COLOR_PALETTE.get(group, COLOR_PALETTE.get("designer", "#64748b"))
        is_leaf_only = out_degree_map[mod] == 0 and in_degree_map[mod] > 0
        is_root_only = in_degree_map[mod] == 0 and out_degree_map[mod] > 0
        is_hub_util = any(k in mod for k in HUB_KEYWORDS)
        has_bidirectional = any(mod in pair for pair in bidirectional_pairs)

        nodes.append(
            {
                "id": mod,
                "label": short_name,
                "title": (
                    f"<b>{mod}</b><br>Out (Imports): {out_degree_map[mod]}<br>In (Imported by): {in_degree_map[mod]}"
                ),
                "group": group,
                "outDegree": out_degree_map[mod],
                "inDegree": in_degree_map[mod],
                "isLeafOnly": is_leaf_only,
                "isRootOnly": is_root_only,
                "isHubUtil": is_hub_util,
                "hasBidirectional": has_bidirectional,
                "borderWidth": border_width,
                "color": {
                    "background": bg_color,
                    "border": border_color,
                    "highlight": {"background": "#ef4444", "border": "#b91c1c"},
                },
                "font": {"color": "#ffffff", "size": 13, "face": "Inter, system-ui, sans-serif"},
                "shape": "box",
                "margin": 8,
            }
        )

    edges: list[dict[str, object]] = []
    edge_id = 0
    for src, dst in sorted(data.edges):
        edge_id += 1
        is_bidi = frozenset([src, dst]) in bidirectional_pairs
        edges.append(
            {
                "id": edge_id,
                "from": src,
                "to": dst,
                "isBidirectional": is_bidi,
                "arrows": "to",
                "color": {
                    "color": "#ef4444" if is_bidi else "#94a3b8",
                    "highlight": "#ef4444",
                    "opacity": 0.8 if is_bidi else 0.5,
                },
                "width": 2.5 if is_bidi else 1.2,
                "smooth": {
                    "type": "curvedCW" if is_bidi else "cubicBezier",
                    "roundness": 0.2 if is_bidi else 0.4,
                },
            }
        )

    nodes_json = json.dumps(nodes, indent=2)
    edges_json = json.dumps(edges, indent=2)

    html_content = HTML_PAGE_TEMPLATE.format(nodes_json=nodes_json, edges_json=edges_json)

    if out_html.exists():
        existing = out_html.read_text(encoding="utf-8")
        if existing == html_content:
            return False

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_content, encoding="utf-8", newline="\n")
    return True


update_interactive_graph = generate_interactive_html


def main() -> None:
    """CLI entrypoint for interactive graph generator."""
    parser = argparse.ArgumentParser(description="Generate interactive HTML dependency graph.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_HTML_PATH,
        help=f"Target output file path (default: {DEFAULT_HTML_PATH})",
    )
    args = parser.parse_args()

    changed = generate_interactive_html(out_html=args.output)
    if changed:
        print(f"Generated interactive dependency graph at: {args.output}")
    else:
        print(f"Interactive dependency graph already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
