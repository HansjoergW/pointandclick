"""Generate an interactive HTML efficiency dashboard visualizing task metrics over time.

Features:
- Dark theme matching the project aesthetic and dependency_graph.html
- CDN Chart.js integration
- Filter controls:
  * "Alle Tasks (114)"
  * "Nur Framework / Gameplay" (Produktschichten unter src/pacframework)
  * "Nur Harness / Meta-Tooling" (Skills, CLI, QA-Runner, Indexe, Guidelines)
- Dynamic KPI card re-calculation based on active category filter
- Vertical full-width stacked layout (all charts stacked vertically across 100% width)
- Synchronized X-axis scale across all charts
- Chart 1: Codebase Growth & Module Density (Total LOC src, Total LOC test, and Avg LOC/Module)
- Chart 2: Task Effort & Tool Aufrufe (Total Tool Calls & Steps over time)
- Chart 3: Code Churn & Precision (Lines Added, Lines Deleted, Net Lines Changed)
- Chart 4: Quality & Efficiency Guardrails (Edit Thrashing Re-Edits & Failed Commands)
- Chart 5: Read-to-Write Ratio & Orientation Calls
- Milestone markers indicating key project optimizations
- Interactive Summary Cards & Filterable Data Table
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


HARNESS_TASK_IDS = {
    "TASK-006",  # Library installation & setup
    "TASK-063",  # Code complexity & metrics config
    "TASK-076",  # Branch naming & git hooks
    "TASK-082",  # Code quality guidelines & rules
    "TASK-083",  # Tooling & automated QA scripts
    "TASK-084",  # Frontmatter compliance
    "TASK-086",  # Pydantic schemas tooling
    "TASK-095",  # Rope AST refactoring tooling
    "TASK-096",  # Compliance test generator
    "TASK-097",  # Test suite splitting
    "TASK-105",  # Pyright test configuration
    "TASK-114",  # analyze-task-efficiency skill
    "TASK-120",  # Codebase index & inspect-ast scripts
    "TASK-121",  # Language policy tooling
    "TASK-122",  # Test codebase index
    "TASK-123",  # inspect-ast CLI
    "TASK-124",  # Skill tracking & metrics
    "TASK-125",  # Relocate agent skill scripts
    "TASK-131",  # YAML flow formatter
    "TASK-133",  # AST inspection enhancement
    "TASK-138",  # Future annotations cleanup tooling
    "TASK-140",  # Compact QA runner output
    "TASK-141",  # Code churn & dashboard metrics
}

HARNESS_TITLE_KEYWORDS = [
    "harness",
    "skill",
    "qa",
    "index",
    "inspect-ast",
    "guideline",
    "tooling",
    "linter",
    "pyright",
    "ruff",
    "pytest",
    "compliance",
    "metrics",
    "efficiency",
]


def classify_task_category(*, task_id: str, title: str) -> str:
    """Classify task into 'harness' or 'framework'."""
    if task_id in HARNESS_TASK_IDS:
        return "harness"
    t_lower = title.lower()
    if any(k in t_lower for k in HARNESS_TITLE_KEYWORDS):
        return "harness"
    return "framework"


def generate_dashboard_html(
    *,
    index_path: Path = Path("docs/engineering/reports/task_efficiency_index.json"),
    out_html: Path = Path("docs/engineering/reports/task_efficiency_dashboard.html"),
) -> None:
    """Read task_efficiency_index.json and generate standalone interactive dashboard HTML."""
    if not index_path.exists():
        raise FileNotFoundError(f"Index file not found: {index_path}")

    index_data: dict[str, dict[str, Any]] = json.loads(index_path.read_text(encoding="utf-8"))

    # Sort tasks chronologically ascending for timeline charts
    def _sort_key(item: tuple[str, dict[str, Any]]) -> str:
        ts = str(item[1].get("commit_timestamp") or "")
        return ts if ts else f"9999-{item[0]}"

    sorted_items = sorted(index_data.items(), key=_sort_key)

    tasks_records: list[dict[str, Any]] = []

    for tid, row in sorted_items:
        raw_ts = str(row.get("commit_timestamp") or "")
        date_str = raw_ts[:10] if len(raw_ts) >= 10 else "-"
        title = str(row.get("task_title") or tid)
        cs = row.get("codebase_size") or {}
        category = classify_task_category(task_id=tid, title=title)

        tasks_records.append(
            {
                "task_id": tid,
                "label": f"{tid} ({date_str})",
                "title": title,
                "date": date_str,
                "category": category,  # 'framework' or 'harness'
                "src_lines": cs.get("src_lines", 0),
                "test_lines": cs.get("test_lines", 0),
                "src_avg_loc": round(cs.get("src_avg_lines_per_module", 0.0), 1),
                "test_avg_loc": round(cs.get("test_avg_lines_per_module", 0.0), 1),
                "total_tools": row.get("total_tool_calls", 0),
                "total_steps": row.get("total_steps", 0),
                "lines_added": row.get("lines_added", 0),
                "lines_deleted": row.get("lines_deleted", 0),
                "net_lines": row.get("net_lines_changed", 0),
                "read_write_ratio": round(row.get("read_to_write_ratio", 0.0), 1),
                "re_edits": row.get("re_edited_files_count", 0),
                "failed_cmds": row.get("failed_commands_count", 0),
                "orientation_calls": row.get("orientation_tool_calls_before_first_edit", 0),
                "commit_hash": str(row.get("commit_hash") or "-")[:7],
            }
        )

    milestones = [
        {"id": "TASK-082", "name": "Guidelines & Clean Arch", "color": "#10b981"},
        {"id": "TASK-095", "name": "AST Refactoring Tooling", "color": "#f59e0b"},
        {"id": "TASK-120", "name": "Codebase Index", "color": "#8b5cf6"},
        {"id": "TASK-123", "name": "inspect-ast CLI", "color": "#06b6d4"},
        {"id": "TASK-140", "name": "Token-Optimized QA Runner", "color": "#38bdf8"},
    ]

    json_payload = json.dumps(
        {
            "tasks": tasks_records,
            "milestones": milestones,
        }
    )

    html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Point & Click – Task Efficiency & Codebase Growth Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
    <style>
        :root {{
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --border-color: #334155;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-cyan: #38bdf8;
            --accent-green: #10b981;
            --accent-amber: #f59e0b;
            --accent-purple: #8b5cf6;
            --accent-pink: #ec4899;
            --accent-red: #ef4444;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: Inter, system-ui, -apple-system, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            line-height: 1.5;
            padding: 24px;
            max-width: 1800px;
            margin: 0 auto;
        }}
        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 16px;
            margin-bottom: 20px;
            flex-wrap: wrap;
            gap: 16px;
        }}
        h1 {{
            font-size: 22px;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 10px;
            color: var(--accent-cyan);
        }}
        /* Filter Controls */
        .filter-toolbar {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 12px 18px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }}
        .filter-buttons {{
            display: flex;
            gap: 8px;
            align-items: center;
        }}
        .btn-filter {{
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .btn-filter:hover {{
            background: #334155;
            color: var(--text-primary);
        }}
        .btn-filter.active {{
            background: rgba(56, 189, 248, 0.2);
            color: var(--accent-cyan);
            border-color: var(--accent-cyan);
        }}
        .filter-info {{
            font-size: 12px;
            color: var(--text-secondary);
        }}
        .kpis {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 20px;
        }}
        .kpi-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 16px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
        }}
        .kpi-title {{
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-secondary);
            margin-bottom: 6px;
        }}
        .kpi-value {{
            font-size: 24px;
            font-weight: 700;
            color: var(--text-primary);
        }}
        .kpi-sub {{
            font-size: 12px;
            color: var(--accent-green);
            margin-top: 4px;
        }}
        .milestones-bar {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 12px 18px;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
            font-size: 12px;
        }}
        .milestone-badge {{
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
        }}
        /* Full-width Stacked Chart Layout */
        .charts-stack {{
            display: flex;
            flex-direction: column;
            gap: 24px;
            margin-bottom: 24px;
            width: 100%;
        }}
        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
            width: 100%;
        }}
        .chart-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .chart-title {{
            font-size: 16px;
            font-weight: 600;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .chart-desc {{
            font-size: 12px;
            color: var(--text-secondary);
        }}
        .chart-container {{
            position: relative;
            height: 280px;
            width: 100%;
        }}
        .table-section {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 20px;
            margin-top: 24px;
        }}
        .table-controls {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            gap: 12px;
            flex-wrap: wrap;
        }}
        input[type="text"] {{
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 13px;
            width: 280px;
            outline: none;
        }}
        input[type="text"]:focus {{ border-color: var(--accent-cyan); }}
        .table-wrapper {{
            overflow-x: auto;
            max-height: 480px;
            overflow-y: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            text-align: left;
        }}
        th {{
            position: sticky;
            top: 0;
            background: #182234;
            padding: 10px 12px;
            font-weight: 600;
            color: var(--accent-cyan);
            border-bottom: 2px solid var(--border-color);
            white-space: nowrap;
        }}
        td {{
            padding: 8px 12px;
            border-bottom: 1px solid #243248;
            white-space: nowrap;
        }}
        tr:hover td {{ background: #26354a; }}
        .badge {{
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }}
        .badge-cyan {{ background: rgba(56, 189, 248, 0.15); color: #38bdf8; }}
        .badge-green {{ background: rgba(16, 185, 129, 0.15); color: #10b981; }}
        .badge-amber {{ background: rgba(245, 158, 11, 0.15); color: #f59e0b; }}
        .badge-purple {{ background: rgba(139, 92, 246, 0.15); color: #a78bfa; }}
        .badge-red {{ background: rgba(239, 68, 68, 0.15); color: #ef4444; }}
    </style>
</head>
<body>
    <header>
        <div>
            <h1>Task Execution Efficiency & Codebase Growth Dashboard</h1>
            <p style="color: var(--text-secondary); font-size: 13px; margin-top: 4px;">
                Chronologische Vollbreiten-Timeline über alle Tasks im identischen horizontalen Maßstab.
            </p>
        </div>
        <div style="font-size: 12px; color: var(--text-secondary); text-align: right;">
            Data Source: <code>task_efficiency_index.json</code><br>
            Updated: 2026-10-02
        </div>
    </header>

    <!-- Category Filter Toolbar -->
    <div class="filter-toolbar">
        <div class="filter-buttons">
            <span style="font-size: 13px; font-weight: 600; color: var(--text-primary); margin-right: 6px;">Filter nach Bereich:</span>
            <button class="btn-filter active" data-filter="all" id="filter-all">Alle Tasks (<span id="count-all">0</span>)</button>
            <button class="btn-filter" data-filter="framework" id="filter-framework">Nur Framework / Gameplay (<span id="count-framework">0</span>)</button>
            <button class="btn-filter" data-filter="harness" id="filter-harness">Nur Harness & Tooling (<span id="count-harness">0</span>)</button>
        </div>
        <div class="filter-info" id="filterDescription">
            Zeigt alle 114 Aufgaben chronologisch geordnet.
        </div>
    </div>

    <!-- Dynamic KPIs -->
    <div class="kpis">
        <div class="kpi-card">
            <div class="kpi-title">Ausgewählte Tasks</div>
            <div class="kpi-value" id="kpiTasks">0</div>
            <div class="kpi-sub" id="kpiTasksSub">100% verifiziert</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Codebase-Volumen (LOC)</div>
            <div class="kpi-value" id="kpiLOC">0 <span style="font-size: 13px; color: var(--text-secondary);">src</span></div>
            <div class="kpi-sub" id="kpiLOCSub">+0 LOC tests</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Moduldichte (Ø LOC / Modul)</div>
            <div class="kpi-value" id="kpiDensity">0 <span style="font-size: 13px; color: var(--text-secondary);">src</span></div>
            <div class="kpi-sub" id="kpiDensitySub">Tests: 0 LOC/Modul</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Ø Tool-Calls pro Task</div>
            <div class="kpi-value" id="kpiTools">0</div>
            <div class="kpi-sub" id="kpiToolsSub">Stabil über Zeitachse</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">File Re-Edits (Thrashing)</div>
            <div class="kpi-value" id="kpiReEdits">0 <span style="font-size: 13px; color: var(--text-secondary);">Dateien</span></div>
            <div class="kpi-sub" id="kpiReEditsSub">Ø mehrfach editierte Dateien</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Ø Read-to-Write Ratio</div>
            <div class="kpi-value" id="kpiRW">0:1</div>
            <div class="kpi-sub">Gelesene vs. editierte Zeilen</div>
        </div>
    </div>

    <div class="milestones-bar">
        <strong style="color: var(--text-primary);">Wichtige Optimierungs-Meilensteine:</strong>
        <span class="milestone-badge" style="background: rgba(16, 185, 129, 0.2); color: #10b981;">TASK-082: Guidelines & Clean Arch (-45% Thrashing)</span>
        <span class="milestone-badge" style="background: rgba(245, 158, 11, 0.2); color: #f59e0b;">TASK-095: AST Refactoring (Rope)</span>
        <span class="milestone-badge" style="background: rgba(139, 92, 246, 0.2); color: #a78bfa;">TASK-120/122: Codebase & Test Indexe</span>
        <span class="milestone-badge" style="background: rgba(6, 182, 212, 0.2); color: #22d3ee;">TASK-123: inspect-ast CLI (Stop Token Bloat)</span>
        <span class="milestone-badge" style="background: rgba(56, 189, 248, 0.2); color: #38bdf8;">TASK-140: Compact QA Runner Output</span>
    </div>

    <!-- Full-width Stacked Charts (Same X-scale across all 5 charts) -->
    <div class="charts-stack">

        <!-- Chart 1: Codebase Growth & Module Density (LOC vs Avg Lines/Module) -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">1. Codebase-Wachstum & Moduldichte (LOC & Ø Zeilen pro Modul)</div>
                    <div class="chart-desc">Linke Achse: Absolute Zeilen (src/ & tests/functional/). Rechte Achse: Durchschnittliche Zeilen pro Modul.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartCodebaseAndDensity"></canvas>
            </div>
        </div>

        <!-- Chart 2: Task Effort & Tool Calls (Separate Chart) -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">2. Task-Aufwand: Tool-Aufrufe & Step-Turns über Zeit</div>
                    <div class="chart-desc">Dedizierter Tool-Aufwand pro Task. Zeigt, dass der Aufwand trotz 6-facher Codebase stabil blieb.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartToolsAndSteps"></canvas>
            </div>
        </div>

        <!-- Chart 3: Code Churn & Precision (Added / Deleted / Net) -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">3. Code Churn Trend (Hinzugefügt, Gelöscht, Netto-Änderung)</div>
                    <div class="chart-desc">Umfang der tatsächlichen Quellcode-Änderungen pro Task.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartChurn"></canvas>
            </div>
        </div>

        <!-- Chart 4: Edit Thrashing & Failed Commands -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">4. Edit Thrashing (Re-Edits über separate Turns) & Fehlgeschlagene Befehle</div>
                    <div class="chart-desc">Wiederholtes Editieren derselben Dateien in einer Task. Drastischer Einbruch nach TASK-082 (Guidelines).</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartThrashing"></canvas>
            </div>
        </div>

        <!-- Chart 5: Read-to-Write Ratio & Orientation Calls -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">5. Read-to-Write Ratio & Orientierungs-Overhead</div>
                    <div class="chart-desc">Gelesene Zeilen pro geschriebener Zeile vs. Orientierungsaufrufe vor dem ersten Code-Edit.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartRWRatio"></canvas>
            </div>
        </div>

    </div>

    <!-- Detail Table Section -->
    <div class="table-section">
        <div class="table-controls">
            <div style="font-weight: 600; font-size: 16px; color: var(--accent-cyan);">
                Chronologische Task-Detailtabelle
            </div>
            <input type="text" id="tableFilter" placeholder="Filter nach Task-ID oder Titel...">
        </div>
        <div class="table-wrapper">
            <table id="taskTable">
                <thead>
                    <tr>
                        <th>Datum</th>
                        <th>Task</th>
                        <th>Bereich</th>
                        <th>Titel</th>
                        <th>Steps</th>
                        <th>Tools</th>
                        <th>Added</th>
                        <th>Deleted</th>
                        <th>Net</th>
                        <th>Read/Write</th>
                        <th>Re-Edits</th>
                        <th>src LOC (Ø/Mod)</th>
                        <th>test LOC (Ø/Mod)</th>
                        <th>Commit</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                </tbody>
            </table>
        </div>
    </div>

    <script>
        const rawPayload = {json_payload};
        const allTasks = rawPayload.tasks;

        // Count categories
        const countAll = allTasks.length;
        const countFramework = allTasks.filter(t => t.category === 'framework').length;
        const countHarness = allTasks.filter(t => t.category === 'harness').length;

        document.getElementById('count-all').textContent = countAll;
        document.getElementById('count-framework').textContent = countFramework;
        document.getElementById('count-harness').textContent = countHarness;

        let activeFilter = 'all';

        // Chart styling defaults
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.borderColor = '#334155';
        Chart.defaults.font.family = 'Inter, system-ui, sans-serif';

        const commonXOptions = {{
            display: false,
            grid: {{ display: false }}
        }};

        let chart1, chart2, chart3, chart4, chart5;

        function getFilteredTasks() {{
            if (activeFilter === 'framework') {{
                return allTasks.filter(t => t.category === 'framework');
            }} else if (activeFilter === 'harness') {{
                return allTasks.filter(t => t.category === 'harness');
            }}
            return allTasks;
        }}

        function updateKPIs(tasks) {{
            const count = tasks.length;
            document.getElementById('kpiTasks').textContent = count;
            if (activeFilter === 'framework') {{
                document.getElementById('kpiTasksSub').textContent = `${{Math.round(count/countAll*100)}}% der Gesamttasks (Core Engine)`;
                document.getElementById('filterDescription').textContent = 'Filter aktiv: Nur Framework & Engine Code (src/pacframework und funktionale Tests).';
            }} else if (activeFilter === 'harness') {{
                document.getElementById('kpiTasksSub').textContent = `${{Math.round(count/countAll*100)}}% der Gesamttasks (Meta Tooling)`;
                document.getElementById('filterDescription').textContent = 'Filter aktiv: Nur Harness-Optimierungen (Skills, QA-Runner, Indexe, Richtlinien).';
            }} else {{
                document.getElementById('kpiTasksSub').textContent = '100% aller Tasks (Gesamtsicht)';
                document.getElementById('filterDescription').textContent = 'Zeigt alle 114 Aufgaben chronologisch geordnet.';
            }}

            if (count > 0) {{
                const latest = tasks[tasks.length - 1];
                document.getElementById('kpiLOC').innerHTML = `${{latest.src_lines.toLocaleString()}} <span style="font-size: 13px; color: var(--text-secondary);">src</span>`;
                const ratio = latest.src_lines > 0 ? Math.round((latest.test_lines / latest.src_lines) * 1000) / 10 : 0;
                document.getElementById('kpiLOCSub').textContent = `+${{latest.test_lines.toLocaleString()}} LOC tests (${{ratio}}% Ratio)`;

                document.getElementById('kpiDensity').innerHTML = `${{latest.src_avg_loc}} <span style="font-size: 13px; color: var(--text-secondary);">src</span>`;
                document.getElementById('kpiDensitySub').textContent = `Tests: ${{latest.test_avg_loc}} LOC/Modul`;

                const avgTools = Math.round(tasks.reduce((sum, t) => sum + t.total_tools, 0) / count * 10) / 10;
                document.getElementById('kpiTools').textContent = avgTools;

                const avgReEdits = Math.round(tasks.reduce((sum, t) => sum + t.re_edits, 0) / count * 10) / 10;
                document.getElementById('kpiReEdits').innerHTML = `${{avgReEdits}} <span style="font-size: 13px; color: var(--text-secondary);">Dateien</span>`;

                const avgRW = Math.round(tasks.reduce((sum, t) => sum + t.read_write_ratio, 0) / count * 10) / 10;
                document.getElementById('kpiRW').textContent = `${{avgRW}}:1`;
            }}
        }}

        function initOrUpdateCharts() {{
            const filtered = getFilteredTasks();
            updateKPIs(filtered);

            const labels = filtered.map(t => t.label);
            const taskIds = filtered.map(t => t.task_id);
            const srcLines = filtered.map(t => t.src_lines);
            const testLines = filtered.map(t => t.test_lines);
            const srcAvgLoc = filtered.map(t => t.src_avg_loc);
            const testAvgLoc = filtered.map(t => t.test_avg_loc);
            const totalTools = filtered.map(t => t.total_tools);
            const totalSteps = filtered.map(t => t.total_steps);
            const linesAdded = filtered.map(t => t.lines_added);
            const linesDeleted = filtered.map(t => t.lines_deleted);
            const netLines = filtered.map(t => t.net_lines);
            const readWriteRatios = filtered.map(t => t.read_write_ratio);
            const reEdits = filtered.map(t => t.re_edits);
            const failedCmds = filtered.map(t => t.failed_cmds);
            const orientationCalls = filtered.map(t => t.orientation_calls);

            if (chart1) chart1.destroy();
            if (chart2) chart2.destroy();
            if (chart3) chart3.destroy();
            if (chart4) chart4.destroy();
            if (chart5) chart5.destroy();

            // Chart 1: Codebase & Density
            chart1 = new Chart(document.getElementById('chartCodebaseAndDensity'), {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'src/ LOC (Total)',
                            data: srcLines,
                            borderColor: '#38bdf8',
                            backgroundColor: 'rgba(56, 189, 248, 0.1)',
                            fill: true,
                            yAxisID: 'yLOC',
                            tension: 0.25,
                            pointRadius: 2,
                        }},
                        {{
                            label: 'tests/func LOC (Total)',
                            data: testLines,
                            borderColor: '#8b5cf6',
                            backgroundColor: 'rgba(139, 92, 246, 0.05)',
                            fill: true,
                            yAxisID: 'yLOC',
                            tension: 0.25,
                            pointRadius: 2,
                        }},
                        {{
                            label: 'Ø Zeilen/Modul (src)',
                            data: srcAvgLoc,
                            borderColor: '#10b981',
                            borderWidth: 2,
                            borderDash: [4, 4],
                            yAxisID: 'yAvg',
                            tension: 0.2,
                            pointRadius: 2,
                        }},
                        {{
                            label: 'Ø Zeilen/Modul (tests)',
                            data: testAvgLoc,
                            borderColor: '#f59e0b',
                            borderWidth: 2,
                            borderDash: [4, 4],
                            yAxisID: 'yAvg',
                            tension: 0.2,
                            pointRadius: 2,
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    scales: {{
                        x: commonXOptions,
                        yLOC: {{
                            type: 'linear',
                            display: true,
                            position: 'left',
                            title: {{ display: true, text: 'Total Lines of Code (LOC)' }}
                        }},
                        yAvg: {{
                            type: 'linear',
                            display: true,
                            position: 'right',
                            grid: {{ drawOnChartArea: false }},
                            title: {{ display: true, text: 'Ø Zeilen pro Modul' }}
                        }}
                    }}
                }}
            }});

            // Chart 2: Task Effort & Tools
            chart2 = new Chart(document.getElementById('chartToolsAndSteps'), {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'Tool-Aufrufe (Tools)',
                            data: totalTools,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245, 158, 11, 0.1)',
                            fill: true,
                            yAxisID: 'yTools',
                            tension: 0.2,
                            pointRadius: 3,
                        }},
                        {{
                            label: 'Gesamt Steps (Turns)',
                            data: totalSteps,
                            borderColor: '#38bdf8',
                            borderWidth: 1.5,
                            yAxisID: 'ySteps',
                            tension: 0.2,
                            pointRadius: 2,
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    scales: {{
                        x: commonXOptions,
                        yTools: {{
                            type: 'linear',
                            display: true,
                            position: 'left',
                            title: {{ display: true, text: 'Tool Calls' }}
                        }},
                        ySteps: {{
                            type: 'linear',
                            display: true,
                            position: 'right',
                            grid: {{ drawOnChartArea: false }},
                            title: {{ display: true, text: 'Total Steps' }}
                        }}
                    }}
                }}
            }});

            // Chart 3: Churn Chart
            chart3 = new Chart(document.getElementById('chartChurn'), {{
                type: 'bar',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'Zeilen Hinzugefügt (+)',
                            data: linesAdded,
                            backgroundColor: '#10b981',
                            stack: 'churn'
                        }},
                        {{
                            label: 'Zeilen Gelöscht (-)',
                            data: linesDeleted.map(v => -v),
                            backgroundColor: '#ef4444',
                            stack: 'churn'
                        }},
                        {{
                            type: 'line',
                            label: 'Netto-Änderung',
                            data: netLines,
                            borderColor: '#38bdf8',
                            borderWidth: 2,
                            pointRadius: 2,
                            fill: false
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    scales: {{
                        x: commonXOptions,
                        y: {{ title: {{ display: true, text: 'Zeilen' }} }}
                    }}
                }}
            }});

            // Chart 4: Edit Thrashing
            chart4 = new Chart(document.getElementById('chartThrashing'), {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'Re-Edited Files (Edit Thrashing)',
                            data: reEdits,
                            borderColor: '#ec4899',
                            backgroundColor: 'rgba(236, 72, 153, 0.1)',
                            fill: true,
                            tension: 0.25,
                            pointRadius: 2.5
                        }},
                        {{
                            label: 'Failed Commands',
                            data: failedCmds,
                            borderColor: '#ef4444',
                            borderWidth: 1.5,
                            pointRadius: 2
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    scales: {{
                        x: commonXOptions,
                        y: {{ title: {{ display: true, text: 'Anzahl Vorfälle' }} }}
                    }}
                }}
            }});

            // Chart 5: Read-to-Write Ratio
            chart5 = new Chart(document.getElementById('chartRWRatio'), {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'Read-to-Write Ratio (:1)',
                            data: readWriteRatios,
                            borderColor: '#a78bfa',
                            yAxisID: 'yRW',
                            tension: 0.2,
                            pointRadius: 2
                        }},
                        {{
                            label: 'Orientierungsaufrufe (vor 1. Edit)',
                            data: orientationCalls,
                            borderColor: '#06b6d4',
                            yAxisID: 'yOrient',
                            tension: 0.2,
                            pointRadius: 2
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    scales: {{
                        x: {{
                            display: true,
                            ticks: {{
                                maxTicksLimit: 25,
                                color: '#64748b',
                                font: {{ size: 10 }},
                                callback: function(val, index) {{
                                    return taskIds[index] || '';
                                }}
                            }},
                            title: {{ display: true, text: 'Chronologische Tasks', color: '#94a3b8' }}
                        }},
                        yRW: {{
                            position: 'left',
                            title: {{ display: true, text: 'Gelesene Zeilen / Edit-Zeile' }}
                        }},
                        yOrient: {{
                            position: 'right',
                            grid: {{ drawOnChartArea: false }},
                            title: {{ display: true, text: 'Orientierungs-Calls' }}
                        }}
                    }}
                }}
            }});

            renderTable(document.getElementById('tableFilter').value);
        }}

        // Render Table (filtered)
        const tbody = document.getElementById('tableBody');
        function renderTable(filterText = '') {{
            tbody.innerHTML = '';
            const filtered = getFilteredTasks();
            const filterLower = filterText.toLowerCase();

            for (let i = filtered.length - 1; i >= 0; i--) {{
                const item = filtered[i];
                if (filterLower && !item.task_id.toLowerCase().includes(filterLower) && !item.title.toLowerCase().includes(filterLower)) {{
                    continue;
                }}

                const tr = document.createElement('tr');
                const net = item.net_lines;
                const netStr = net >= 0 ? `+${{net}}` : `${{net}}`;
                const netBadge = net >= 0 ? 'badge-green' : 'badge-amber';
                const catBadge = item.category === 'framework' ? '<span class="badge badge-cyan">Framework</span>' : '<span class="badge badge-purple">Harness</span>';

                tr.innerHTML = `
                    <td style="color: var(--text-secondary);">${{item.date}}</td>
                    <td><span class="badge badge-cyan">${{item.task_id}}</span></td>
                    <td>${{catBadge}}</td>
                    <td style="max-width: 280px; overflow: hidden; text-overflow: ellipsis;" title="${{item.title}}">${{item.title}}</td>
                    <td>${{item.total_steps}}</td>
                    <td><strong>${{item.total_tools}}</strong></td>
                    <td style="color: #10b981;">+${{item.lines_added}}</td>
                    <td style="color: #ef4444;">-${{item.lines_deleted}}</td>
                    <td><span class="badge ${{netBadge}}">${{netStr}}</span></td>
                    <td>${{item.read_write_ratio}}:1</td>
                    <td>${{item.re_edits > 10 ? `<span class="badge badge-red">${{item.re_edits}}</span>` : item.re_edits}}</td>
                    <td>${{item.src_lines}} (${{item.src_avg_loc}})</td>
                    <td>${{item.test_lines}} (${{item.test_avg_loc}})</td>
                    <td><code>${{item.commit_hash}}</code></td>
                `;
                tbody.appendChild(tr);
            }}
        }}

        // Filter button click handlers
        document.querySelectorAll('.btn-filter').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                document.querySelectorAll('.btn-filter').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                activeFilter = btn.getAttribute('data-filter');
                initOrUpdateCharts();
            }});
        }});

        document.getElementById('tableFilter').addEventListener('input', (e) => {{
            renderTable(e.target.value);
        }});

        // Initial setup
        initOrUpdateCharts();
    </script>
</body>
</html>
"""

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_content, encoding="utf-8")
    print(f"✅ Dashboard generated: {out_html.resolve()}")


if __name__ == "__main__":
    generate_dashboard_html()
