"""HTML/CSS/JS templates and palettes for interactive architecture visualization."""

from __future__ import annotations

COLOR_PALETTE: dict[str, str] = {
    "core": "#3b82f6",  # Blue
    "presentation": "#10b981",  # Green
    "rendering": "#f59e0b",  # Amber
    "builder": "#8b5cf6",  # Purple
    "cli": "#ec4899",  # Pink
    "testing": "#6b7280",  # Gray
    "root": "#06b6d4",  # Cyan
    "designer": "#a855f7",  # Violet/Purple
    "canvas": "#8b5cf6",  # Indigo/Purple
    "items": "#9333ea",  # Deep Purple
    "tools": "#c084fc",  # Light Purple
    "hierarchy": "#38bdf8",  # Sky Blue
    "inspector": "#f97316",  # Orange
    "preview": "#06b6d4",  # Teal
    "state": "#14b8a6",  # Teal Green
    "app": "#6366f1",  # Indigo
}

HUB_KEYWORDS: list[str] = [
    "geometry",
    "events.",
    "exceptions",
    "constants",
    "models",
    "direction",
]

HTML_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>PACFramework Architecture Graph</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background: #0f172a; color: #f8fafc; overflow: hidden; height: 100vh; display: flex; flex-direction: column; }}
        header {{
            background: #1e293b; padding: 10px 16px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
            border-bottom: 1px solid #334155; z-index: 10; gap: 10px;
        }}
        h1 {{ font-size: 15px; font-weight: 600; color: #38bdf8; display: flex; align-items: center; gap: 8px; }}
        .filter-bar {{
            background: #162032; padding: 8px 16px; display: flex; align-items: center; gap: 14px; font-size: 12px;
            border-bottom: 1px solid #334155; flex-wrap: wrap; z-index: 10;
        }}
        .filter-group {{ display: flex; align-items: center; gap: 6px; }}
        .filter-group label {{ cursor: pointer; user-select: none; color: #cbd5e1; display: flex; align-items: center; gap: 4px; }}
        .filter-group input[type="checkbox"] {{ cursor: pointer; accent-color: #38bdf8; }}
        .controls {{ display: flex; gap: 8px; align-items: center; }}
        input[type="text"] {{
            background: #0f172a; border: 1px solid #475569; color: #f8fafc; padding: 5px 10px;
            border-radius: 6px; font-size: 12px; width: 200px; outline: none;
        }}
        input[type="text"]:focus {{ border-color: #38bdf8; }}
        button {{
            background: #334155; color: #f8fafc; border: 1px solid #475569; padding: 5px 10px;
            border-radius: 6px; font-size: 12px; cursor: pointer; transition: all 0.15s ease;
        }}
        button:hover {{ background: #475569; }}
        .btn-danger {{ background: #ef4444; border-color: #b91c1c; }}
        .btn-danger:hover {{ background: #dc2626; }}
        .btn-reset {{ background: #0284c7; border-color: #0369a1; font-weight: 500; }}
        .btn-reset:hover {{ background: #0369a1; }}
        #network {{ flex: 1; width: 100%; height: 100%; }}
        #details {{
            position: absolute; right: 20px; top: 110px; width: 340px; max-height: calc(100vh - 140px);
            background: rgba(30, 41, 59, 0.95); backdrop-filter: blur(8px); border: 1px solid #475569;
            border-radius: 8px; padding: 16px; font-size: 13px; display: none; overflow-y: auto; z-index: 10;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
        }}
        #details h3 {{ font-size: 14px; margin-bottom: 4px; color: #38bdf8; word-break: break-all; }}
        #details ul {{ list-style-type: none; margin-top: 6px; }}
        #details li {{ padding: 3px 0; color: #cbd5e1; font-size: 12px; font-family: monospace; }}
        .badge {{ padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: 600; }}
        .hidden-badge {{ background: #991b1b; color: #fecaca; padding: 2px 6px; border-radius: 4px; font-size: 11px; margin-left: 6px; }}
    </style>
</head>
<body>
    <header>
        <h1>PACFramework Architecture Graph <span id="stats" style="color: #94a3b8; font-size: 12px;"></span></h1>
        <div class="controls">
            <input type="text" id="search" placeholder="Modul suchen (z.B. audio, scene)...">
            <button id="btn-fit">Zentrieren</button>
            <button id="btn-physics">Physik Ein/Aus</button>
            <button id="btn-reset" class="btn-reset">↺ Reset Alles</button>
        </div>
    </header>

    <div class="filter-bar">
        <span style="font-weight: 600; color: #38bdf8;">Filter:</span>
        <div class="filter-group">
            <label style="color: #f87171; font-weight: 600;"><input type="checkbox" id="chk-only-bidi"> ⇄ Nur bidirektionale Zyklen anzeigen</label>
        </div>
        <div class="filter-group">
            <label><input type="checkbox" id="chk-hide-leafs"> Reine Endknoten ausblenden (nur ankommend)</label>
        </div>
        <div class="filter-group">
            <label><input type="checkbox" id="chk-hide-roots"> Reine Wurzelknoten ausblenden (nur ausgehend)</label>
        </div>
        <div class="filter-group">
            <label><input type="checkbox" id="chk-hide-hubs"> Zentrale Utilities ausblenden (Events, Geometry, Models)</label>
        </div>
        <span id="hidden-counter" style="display: none;" class="hidden-badge">0 manuell ausgeblendet</span>
    </div>

    <div class="filter-bar" style="background: #111a28; border-bottom: 1px solid #1e293b; padding: 6px 16px;">
        <span style="font-weight: 600; color: #10b981; min-width: 140px; display: inline-flex; align-items: center; gap: 6px;">
            <span>📦 Framework:</span>
        </span>
        <div class="filter-group">
            <label><input type="checkbox" class="pkg-filter" value="core" checked> Core</label>
            <label><input type="checkbox" class="pkg-filter" value="presentation" checked> Presentation</label>
            <label><input type="checkbox" class="pkg-filter" value="rendering" checked> Rendering</label>
            <label><input type="checkbox" class="pkg-filter" value="builder" checked> Builder</label>
            <label><input type="checkbox" class="pkg-filter" value="cli" checked> CLI</label>
            <label><input type="checkbox" class="pkg-filter" value="testing" checked> Testing</label>
        </div>
    </div>

    <div class="filter-bar" style="background: #14162e; border-bottom: 1px solid #2d264f; padding: 6px 16px;">
        <span style="font-weight: 600; color: #c084fc; min-width: 140px; display: inline-flex; align-items: center; gap: 6px;">
            <span>🎨 Designer:</span>
        </span>
        <div class="filter-group">
            <label><input type="checkbox" class="pkg-filter" value="canvas" checked> Canvas & Tools</label>
            <label><input type="checkbox" class="pkg-filter" value="inspector" checked> Inspector</label>
            <label><input type="checkbox" class="pkg-filter" value="hierarchy" checked> Hierarchy</label>
            <label><input type="checkbox" class="pkg-filter" value="state" checked> State & Model</label>
            <label><input type="checkbox" class="pkg-filter" value="preview" checked> Preview</label>
            <label><input type="checkbox" class="pkg-filter" value="app" checked> App Shell</label>
        </div>
    </div>

    <div id="network"></div>
    <div id="details">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
            <h3 id="det-title">Details</h3>
            <button id="btn-hide-selected" class="btn-danger" style="font-size: 11px; padding: 3px 8px;">✕ Ausblenden</button>
        </div>
        <p id="det-desc" style="color: #94a3b8; margin-bottom: 10px;"></p>
        <div style="font-weight: 600; color: #f87171; margin-top: 8px;">Importiert folgende Module (Out):</div>
        <ul id="det-out"></ul>
        <div style="font-weight: 600; color: #60a5fa; margin-top: 10px;">Wird importiert von (In):</div>
        <ul id="det-in"></ul>
    </div>

    <script>
        const allNodes = {nodes_json};
        const allEdges = {edges_json};

        let manuallyHiddenNodes = new Set();
        let selectedNodeId = null;

        let visibleNodes = new vis.DataSet([]);
        let visibleEdges = new vis.DataSet([]);

        const container = document.getElementById("network");
        const data = {{ nodes: visibleNodes, edges: visibleEdges }};

        let physicsEnabled = true;
        const options = {{
            nodes: {{
                shape: "box",
                shadow: true,
                borderWidth: 1.5,
                scaling: {{ min: 10, max: 30 }}
            }},
            edges: {{
                width: 1.5,
                arrows: {{ to: {{ enabled: true, scaleFactor: 0.8 }} }},
                selectionWidth: 3
            }},
            physics: {{
                solver: "forceAtlas2Based",
                forceAtlas2Based: {{
                    gravitationalConstant: -70,
                    centralGravity: 0.008,
                    springLength: 130,
                    springConstant: 0.08,
                    damping: 0.8
                }},
                maxVelocity: 50,
                minVelocity: 0.1,
                stabilization: {{ iterations: 120 }}
            }},
            interaction: {{
                hover: true,
                navigationButtons: true,
                keyboard: true,
                zoomView: true
            }}
        }};

        const network = new vis.Network(container, data, options);

        function applyFilters() {{
            const onlyBidi = document.getElementById("chk-only-bidi").checked;
            const hideLeafs = document.getElementById("chk-hide-leafs").checked;
            const hideRoots = document.getElementById("chk-hide-roots").checked;
            const hideHubs = document.getElementById("chk-hide-hubs").checked;
            const allowedPkgs = Array.from(document.querySelectorAll(".pkg-filter:checked")).map(cb => cb.value);

            const filteredNodes = allNodes.filter(n => {{
                if (manuallyHiddenNodes.has(n.id)) return false;
                if (!allowedPkgs.includes(n.group)) return false;
                if (onlyBidi && !n.hasBidirectional) return false;
                if (hideLeafs && n.isLeafOnly) return false;
                if (hideRoots && n.isRootOnly) return false;
                if (hideHubs && n.isHubUtil) return false;
                return true;
            }});

            const visibleNodeIds = new Set(filteredNodes.map(n => n.id));
            const filteredEdges = allEdges.filter(e => {{
                if (!visibleNodeIds.has(e.from) || !visibleNodeIds.has(e.to)) return false;
                if (onlyBidi && !e.isBidirectional) return false;
                return true;
            }});

            visibleNodes.clear();
            visibleNodes.add(filteredNodes);

            visibleEdges.clear();
            visibleEdges.add(filteredEdges);

            const hiddenBadge = document.getElementById("hidden-counter");
            if (manuallyHiddenNodes.size > 0) {{
                hiddenBadge.style.display = "inline-block";
                hiddenBadge.innerText = `${{manuallyHiddenNodes.size}} manuell ausgeblendet`;
            }} else {{
                hiddenBadge.style.display = "none";
            }}

            document.getElementById("stats").innerText = `(${{filteredNodes.length}} / ${{allNodes.length}} Module, ${{filteredEdges.length}} Kanten)`;
        }}

        document.getElementById("chk-only-bidi").addEventListener("change", applyFilters);
        document.getElementById("chk-hide-leafs").addEventListener("change", applyFilters);
        document.getElementById("chk-hide-roots").addEventListener("change", applyFilters);
        document.getElementById("chk-hide-hubs").addEventListener("change", applyFilters);
        document.querySelectorAll(".pkg-filter").forEach(el => el.addEventListener("change", applyFilters));

        document.getElementById("btn-hide-selected").addEventListener("click", () => {{
            if (selectedNodeId) {{
                manuallyHiddenNodes.add(selectedNodeId);
                document.getElementById("details").style.display = "none";
                selectedNodeId = null;
                applyFilters();
            }}
        }});

        document.getElementById("btn-reset").addEventListener("click", () => {{
            manuallyHiddenNodes.clear();
            document.getElementById("chk-only-bidi").checked = false;
            document.getElementById("chk-hide-leafs").checked = false;
            document.getElementById("chk-hide-roots").checked = false;
            document.getElementById("chk-hide-hubs").checked = false;
            document.querySelectorAll(".pkg-filter").forEach(cb => cb.checked = true);
            document.getElementById("search").value = "";
            document.getElementById("details").style.display = "none";
            selectedNodeId = null;
            applyFilters();
            network.fit({{ animation: {{ duration: 400, easingFunction: "easeInOutQuad" }} }});
        }});

        applyFilters();

        document.getElementById("btn-fit").addEventListener("click", () => {{
            network.fit({{ animation: {{ duration: 400, easingFunction: "easeInOutQuad" }} }});
        }});

        document.getElementById("btn-physics").addEventListener("click", (e) => {{
            physicsEnabled = !physicsEnabled;
            network.setOptions({{ physics: {{ enabled: physicsEnabled }} }});
            e.target.style.background = physicsEnabled ? "#334155" : "#0284c7";
            e.target.innerText = physicsEnabled ? "Physik Ein/Aus" : "Physik fixiert (Aus)";
        }});

        document.getElementById("search").addEventListener("input", (e) => {{
            const val = e.target.value.toLowerCase().trim();
            if (!val) return;
            const matched = visibleNodes.get({{
                filter: n => n.id.toLowerCase().includes(val) || n.label.toLowerCase().includes(val)
            }});
            if (matched.length > 0) {{
                const target = matched[0];
                network.focus(target.id, {{
                    scale: 1.3,
                    animation: {{ duration: 500, easingFunction: "easeInOutQuad" }}
                }});
                network.selectNodes([target.id]);
                showDetails(target.id);
            }}
        }});

        function showDetails(nodeId) {{
            selectedNodeId = nodeId;
            const detailsDiv = document.getElementById("details");
            const node = allNodes.find(n => n.id === nodeId);
            if (!node) return;

            document.getElementById("det-title").innerText = node.label;
            document.getElementById("det-desc").innerHTML = `${{node.id}}<br><span class="badge" style="background:#334155">In: ${{node.inDegree}}</span> <span class="badge" style="background:#334155">Out: ${{node.outDegree}}</span>`;

            const outEdges = allEdges.filter(e => e.from === nodeId);
            const inEdges = allEdges.filter(e => e.to === nodeId);

            const outList = document.getElementById("det-out");
            const inList = document.getElementById("det-in");
            outList.innerHTML = outEdges.length ? "" : "<li style='color:#64748b'>(keine)</li>";
            inList.innerHTML = inEdges.length ? "" : "<li style='color:#64748b'>(keine)</li>";

            outEdges.forEach(e => {{
                const li = document.createElement("li");
                const isBidi = e.isBidirectional ? " <b style='color:#f87171'>[⇄ Zyklus]</b>" : "";
                const cleanTo = e.to.startsWith("pacdesigner.") 
                    ? "🎨 " + e.to.replace("pacdesigner.", "") 
                    : e.to.replace("pacframework.", "");
                li.innerHTML = "➔ " + cleanTo + isBidi;
                li.style.cursor = "pointer";
                li.onclick = () => {{
                    if (visibleNodes.get(e.to)) {{
                        network.selectNodes([e.to]); showDetails(e.to); network.focus(e.to, {{ scale: 1.2 }});
                    }}
                }};
                outList.appendChild(li);
            }});

            inEdges.forEach(e => {{
                const li = document.createElement("li");
                const isBidi = e.isBidirectional ? " <b style='color:#f87171'>[⇄ Zyklus]</b>" : "";
                const cleanFrom = e.from.startsWith("pacdesigner.") 
                    ? "🎨 " + e.from.replace("pacdesigner.", "") 
                    : e.from.replace("pacframework.", "");
                li.innerHTML = "🠔 " + cleanFrom + isBidi;
                li.style.cursor = "pointer";
                li.onclick = () => {{
                    if (visibleNodes.get(e.from)) {{
                        network.selectNodes([e.from]); showDetails(e.from); network.focus(e.from, {{ scale: 1.2 }});
                    }}
                }};
                inList.appendChild(li);
            }});

            detailsDiv.style.display = "block";
        }}

        network.on("selectNode", (params) => {{
            if (params.nodes.length > 0) {{
                showDetails(params.nodes[0]);
            }}
        }});

        network.on("deselectNode", () => {{
            document.getElementById("details").style.display = "none";
            selectedNodeId = null;
        }});
    </script>
</body>
</html>
"""
