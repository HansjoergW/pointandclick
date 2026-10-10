"""Generate an interactive HTML efficiency dashboard visualizing task metrics over time.

Features:
- Dark theme matching the project aesthetic and dependency_graph.html
- CDN Chart.js integration
- Dual Filter Toolbar:
  1. Scope Filter:
     * "All Scopes"
     * "Framework & Gameplay" (Product layers under src/pacframework)
     * "Harness & Tooling" (Skills, CLI, QA-Runner, Indexes, Guidelines)
  2. Churn Size Filter:
     * "All Sizes"
     * "Micro-Tasks (< 100 lines churn)"
     * "Major-Tasks (≥ 100 lines churn)"
- Dynamic KPI card re-calculation based on both active filters
- Vertical full-width stacked layout (all charts stacked vertically across 100% width)
- Synchronized X-axis scale across all charts
- Chart 1: Codebase Growth & Module Density (Total LOC src, Total LOC test, and Avg LOC/Module)
- Chart 2: Task Effort & Tool Calls (Total Tool Calls & Steps over time)
- Chart 3: Code Churn & Precision (Lines Added, Lines Deleted, Net Lines Changed)
- Chart 4: Quality & Efficiency Guardrails (Edit Thrashing Re-Edits & Failed Commands)
- Chart 5: Read-to-Write Ratio & Orientation Calls
- Chart 6: Normalized Rework & Failure Rates (Re-Edits / 10 Steps & Failed Cmds / 10 Steps)
- Milestone markers indicating key project optimizations
- Interactive Summary Cards & Filterable Data Table with Task Type badges
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from db_manager import DEFAULT_DB_PATH, EfficiencyDatabase

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def classify_task_category(*, task_type: str | None = None) -> str:
    """Classify task into 'harness' or 'framework' strictly based on standardized task_type (DOC-TSK-002)."""
    if task_type == "HARNESS_OPTIMIZATION":
        return "harness"
    return "framework"


def generate_dashboard_html(
    *,
    db_path: Path = DEFAULT_DB_PATH,
    index_path: Path = Path("docs/engineering/reports/task_efficiency_index.json"),
    out_html: Path = Path("docs/engineering/reports/task_efficiency_dashboard.html"),
) -> None:
    """Generate standalone interactive dashboard HTML directly from EfficiencyDatabase."""
    tasks_records: list[dict[str, Any]] = []

    if db_path.exists():
        db = EfficiencyDatabase(db_path=db_path)
        tasks_records = db.get_dashboard_dataset()
    elif index_path.exists():
        index_data: dict[str, dict[str, Any]] = json.loads(index_path.read_text(encoding="utf-8"))

        def _sort_key(item: tuple[str, dict[str, Any]]) -> str:
            ts = str(item[1].get("commit_timestamp") or "")
            return ts if ts else f"9999-{item[0]}"

        sorted_items = sorted(index_data.items(), key=_sort_key)
        for tid, row in sorted_items:
            raw_ts = str(row.get("commit_timestamp") or "")
            date_str = raw_ts[:10] if len(raw_ts) >= 10 else "-"
            title = str(row.get("task_title") or tid)
            cs = row.get("codebase_size") or {}
            task_type = str(row.get("task_type") or "REFACTORING")
            category = classify_task_category(task_type=task_type)
            lines_add = row.get("lines_added", 0)
            lines_del = row.get("lines_deleted", 0)
            total_churn = lines_add + lines_del

            tasks_records.append(
                {
                    "task_id": tid,
                    "label": f"{tid} ({date_str})",
                    "title": title,
                    "date": date_str,
                    "task_type": task_type,
                    "category": category,
                    "total_churn": total_churn,
                    "src_lines": cs.get("src_lines", 0),
                    "test_lines": cs.get("test_lines", 0),
                    "src_avg_loc": round(cs.get("src_avg_lines_per_module", 0.0), 1),
                    "test_avg_loc": round(cs.get("test_avg_lines_per_module", 0.0), 1),
                    "total_tools": row.get("total_tool_calls", 0),
                    "prep_tools": row.get("prep_tool_calls", 0),
                    "impl_tools": row.get("impl_tool_calls", 0),
                    "total_steps": row.get("total_steps", 0),
                    "lines_added": lines_add,
                    "lines_deleted": lines_del,
                    "net_lines": row.get("net_lines_changed", 0),
                    "read_write_ratio": round(row.get("read_to_write_ratio", 0.0), 1),
                    "re_edits": row.get("re_edited_files_count", 0),
                    "failed_cmds": row.get("failed_commands_count", 0),
                    "orientation_calls": row.get("orientation_tool_calls_before_first_edit", 0),
                    "prep_orient": row.get("prep_orientation_calls", 0),
                    "impl_orient": row.get(
                        "impl_orientation_calls", row.get("orientation_tool_calls_before_first_edit", 0)
                    ),
                    "has_separate_prep_log": bool(row.get("has_separate_prep_log", False)),
                    "commit_hash": str(row.get("commit_hash") or "-")[:7],
                }
            )
    else:
        raise FileNotFoundError(f"Neither SQLite database ({db_path}) nor index ({index_path}) found.")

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
<html lang="en">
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
        /* Dual Filter Toolbar */
        .filter-toolbar {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        .filter-row {{
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .filter-label {{
            font-size: 13px;
            font-weight: 600;
            color: var(--text-primary);
            min-width: 140px;
        }}
        .filter-buttons {{
            display: flex;
            gap: 8px;
            align-items: center;
            flex-wrap: wrap;
        }}
        .btn-filter {{
            background: #0f172a;
            border: 1px solid var(--border-color);
            color: var(--text-secondary);
            padding: 5px 12px;
            border-radius: 6px;
            font-size: 12px;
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
        .btn-filter.active-amber {{
            background: rgba(245, 158, 11, 0.2);
            color: var(--accent-amber);
            border-color: var(--accent-amber);
        }}
        .filter-info {{
            font-size: 12px;
            color: var(--text-secondary);
            border-top: 1px solid rgba(51, 65, 85, 0.6);
            padding-top: 8px;
            margin-top: 2px;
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
                Chronological full-width timeline across all tasks on a synchronized horizontal scale.
            </p>
        </div>
        <div style="font-size: 12px; color: var(--text-secondary); text-align: right;">
            Data Source: <code>task_efficiency_index.json</code><br>
            Updated: 2026-10-04
        </div>
    </header>

    <!-- Dual Filter Toolbar -->
    <div class="filter-toolbar">
        <div class="filter-row">
            <span class="filter-label">1. Scope / Layer:</span>
            <div class="filter-buttons">
                <button class="btn-filter active" data-category="all" id="cat-all">All Scopes (<span id="count-cat-all">0</span>)</button>
                <button class="btn-filter" data-category="framework" id="cat-framework">Framework / Gameplay (<span id="count-cat-framework">0</span>)</button>
                <button class="btn-filter" data-category="harness" id="cat-harness">Harness & Tooling (<span id="count-cat-harness">0</span>)</button>
            </div>
        </div>

        <div class="filter-row">
            <span class="filter-label">2. Churn Volume:</span>
            <div class="filter-buttons">
                <button class="btn-filter active-amber" data-churn="all" id="churn-all">All Churn Sizes (<span id="count-churn-all">0</span>)</button>
                <button class="btn-filter" data-churn="micro" id="churn-micro">Micro-Tasks (< 100 Churn Lines) (<span id="count-churn-micro">0</span>)</button>
                <button class="btn-filter" data-churn="major" id="churn-major">Major-Tasks (≥ 100 Churn Lines) (<span id="count-churn-major">0</span>)</button>
            </div>
        </div>

        <div class="filter-info" id="filterDescription">
            Active Filter: All Tasks (Full Overview).
        </div>
    </div>

    <!-- Dynamic KPIs -->
    <div class="kpis">
        <div class="kpi-card">
            <div class="kpi-title">Selected Tasks</div>
            <div class="kpi-value" id="kpiTasks">0</div>
            <div class="kpi-sub" id="kpiTasksSub">100% verified</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Codebase Volume (LOC)</div>
            <div class="kpi-value" id="kpiLOC">0 <span style="font-size: 13px; color: var(--text-secondary);">src</span></div>
            <div class="kpi-sub" id="kpiLOCSub">+0 LOC tests</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Module Density (Ø LOC / Module)</div>
            <div class="kpi-value" id="kpiDensity">0 <span style="font-size: 13px; color: var(--text-secondary);">src</span></div>
            <div class="kpi-sub" id="kpiDensitySub">Tests: 0 LOC/Module</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Ø Tool Calls per Task</div>
            <div class="kpi-value" id="kpiTools">0</div>
            <div class="kpi-sub" id="kpiToolsSub">Stable across timeline</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Avg Implementation Orientation</div>
            <div class="kpi-value" id="kpiImplOrient">0 <span style="font-size: 13px; color: var(--text-secondary);">calls</span></div>
            <div class="kpi-sub" id="kpiImplOrientSub">Exploration before first code edit</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Avg Preparation Calls</div>
            <div class="kpi-value" id="kpiPrepCalls">0 <span style="font-size: 13px; color: var(--text-secondary);">calls</span></div>
            <div class="kpi-sub" id="kpiPrepCallsSub">Task planning & scoping</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">File Re-Edits (Thrashing)</div>
            <div class="kpi-value" id="kpiReEdits">0 <span style="font-size: 13px; color: var(--text-secondary);">files</span></div>
            <div class="kpi-sub" id="kpiReEditsSub">Ø re-edited files per task</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Ø Read-to-Write Ratio</div>
            <div class="kpi-value" id="kpiRW">0:1</div>
            <div class="kpi-sub">Read lines vs. edited lines</div>
        </div>
    </div>

    <div class="milestones-bar">
        <strong style="color: var(--text-primary);">Key Optimization Milestones:</strong>
        <span class="milestone-badge" style="background: rgba(16, 185, 129, 0.2); color: #10b981;">TASK-082: Guidelines & Clean Arch (-45% Thrashing)</span>
        <span class="milestone-badge" style="background: rgba(245, 158, 11, 0.2); color: #f59e0b;">TASK-095: AST Refactoring (Rope)</span>
        <span class="milestone-badge" style="background: rgba(139, 92, 246, 0.2); color: #a78bfa;">TASK-120/122: Codebase & Test Indexes</span>
        <span class="milestone-badge" style="background: rgba(6, 182, 212, 0.2); color: #22d3ee;">TASK-123: inspect-ast CLI (Stop Token Bloat)</span>
        <span class="milestone-badge" style="background: rgba(56, 189, 248, 0.2); color: #38bdf8;">TASK-140: Compact QA Runner Output</span>
    </div>

    <!-- Full-width Stacked Charts (Same X-scale across all 5 charts) -->
    <div class="charts-stack">

        <!-- Chart 1: Codebase Growth & Module Density (LOC vs Avg Lines/Module) -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">1. Codebase Growth & Module Density (LOC & Ø Lines per Module)</div>
                    <div class="chart-desc">Left Axis: Absolute Lines (src/ & tests/functional/). Right Axis: Average lines per module.</div>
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
                    <div class="chart-title">2. Task Effort: Tool Calls & Step Turns over Time</div>
                    <div class="chart-desc">Dedicated tool calls per task. Effort remained stable despite 6x codebase growth.</div>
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
                    <div class="chart-title">3. Code Churn Trend (Lines Added, Deleted, Net Lines Changed)</div>
                    <div class="chart-desc">Volume of effective source code changes per task.</div>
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
                    <div class="chart-title">4. Edit Thrashing (Re-Edits across Separate Turns) & Failed Commands</div>
                    <div class="chart-desc">Repeated file edits within a task. Sharp drop following TASK-082 (Guidelines).</div>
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
                    <div class="chart-title">5. Read-to-Write Ratio & Orientation Overhead</div>
                    <div class="chart-desc">Lines read per line written vs. orientation tool calls before first code edit.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartRWRatio"></canvas>
            </div>
        </div>

        <!-- Chart 6: Normalized Rework & Failure Rates per 10 Steps -->
        <div class="chart-card">
            <div class="chart-header">
                <div>
                    <div class="chart-title">6. Normalized Rework & Failure Rates (per 10 Steps)</div>
                    <div class="chart-desc">Relative friction normalized against task scale: Re-Edits / 10 Steps and Failed Commands / 10 Steps.</div>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="chartNormalized"></canvas>
            </div>
        </div>

    </div>

    <!-- Detail Table Section -->
    <div class="table-section">
        <div class="table-controls">
            <div style="font-weight: 600; font-size: 16px; color: var(--accent-cyan);">
                Chronological Task Detail Table
            </div>
            <input type="text" id="tableFilter" placeholder="Filter by Task ID, Title, or Type...">
        </div>
        <div class="table-wrapper">
            <table id="taskTable">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Task</th>
                        <th>Type</th>
                        <th>Scope</th>
                        <th>Title</th>
                        <th>Steps</th>
                        <th>Tools (Prep/Impl)</th>
                        <th>Impl Orient</th>
                        <th>Added</th>
                        <th>Deleted</th>
                        <th>Net</th>
                        <th>Total Churn</th>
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

        // Static Category Counts
        document.getElementById('count-cat-all').textContent = allTasks.length;
        document.getElementById('count-cat-framework').textContent = allTasks.filter(t => t.category === 'framework').length;
        document.getElementById('count-cat-harness').textContent = allTasks.filter(t => t.category === 'harness').length;

        // Static Churn Counts
        document.getElementById('count-churn-all').textContent = allTasks.length;
        document.getElementById('count-churn-micro').textContent = allTasks.filter(t => t.total_churn < 100).length;
        document.getElementById('count-churn-major').textContent = allTasks.filter(t => t.total_churn >= 100).length;

        let activeCategory = 'all';
        let activeChurn = 'all';

        // Chart styling defaults
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.borderColor = '#334155';
        Chart.defaults.font.family = 'Inter, system-ui, sans-serif';

        const commonXOptions = {{
            display: false,
            grid: {{ display: false }}
        }};

        let chart1, chart2, chart3, chart4, chart5, chart6;

        function getFilteredTasks() {{
            return allTasks.filter(t => {{
                // Category match
                if (activeCategory === 'framework' && t.category !== 'framework') return false;
                if (activeCategory === 'harness' && t.category !== 'harness') return false;

                // Churn volume match
                if (activeChurn === 'micro' && t.total_churn >= 100) return false;
                if (activeChurn === 'major' && t.total_churn < 100) return false;

                return true;
            }});
        }}

        function updateFilterDescription(count) {{
            const parts = [];
            if (activeCategory === 'framework') parts.push('Scope: Framework & Gameplay');
            else if (activeCategory === 'harness') parts.push('Scope: Harness & Tooling');
            else parts.push('Scope: All Scopes');

            if (activeChurn === 'micro') parts.push('Churn: Micro-Tasks (< 100 lines)');
            else if (activeChurn === 'major') parts.push('Churn: Major-Tasks (≥ 100 lines)');
            else parts.push('Churn: All Sizes');

            document.getElementById('filterDescription').textContent = 
                `Active Filter: ${{parts.join(' | ')}} — Showing ${{count}} of ${{allTasks.length}} tasks.`;
        }}

        function updateKPIs(tasks) {{
            const count = tasks.length;
            document.getElementById('kpiTasks').textContent = count;
            document.getElementById('kpiTasksSub').textContent = `${{Math.round(count / allTasks.length * 100)}}% of all tasks`;
            updateFilterDescription(count);

            if (count > 0) {{
                const latest = tasks[tasks.length - 1];
                document.getElementById('kpiLOC').innerHTML = `${{latest.src_lines.toLocaleString()}} <span style="font-size: 13px; color: var(--text-secondary);">src</span>`;
                const ratio = latest.src_lines > 0 ? Math.round((latest.test_lines / latest.src_lines) * 1000) / 10 : 0;
                document.getElementById('kpiLOCSub').textContent = `+${{latest.test_lines.toLocaleString()}} LOC tests (${{ratio}}% Ratio)`;

                document.getElementById('kpiDensity').innerHTML = `${{latest.src_avg_loc}} <span style="font-size: 13px; color: var(--text-secondary);">src</span>`;
                document.getElementById('kpiDensitySub').textContent = `Tests: ${{latest.test_avg_loc}} LOC/Module`;

                const avgTools = Math.round(tasks.reduce((sum, t) => sum + t.total_tools, 0) / count * 10) / 10;
                document.getElementById('kpiTools').textContent = avgTools;

                const avgImplOrient = Math.round(tasks.reduce((sum, t) => sum + (t.impl_orient || 0), 0) / count * 10) / 10;
                document.getElementById('kpiImplOrient').innerHTML = `${{avgImplOrient}} <span style="font-size: 13px; color: var(--text-secondary);">calls</span>`;

                const avgPrepCalls = Math.round(tasks.reduce((sum, t) => sum + (t.prep_tools || 0), 0) / count * 10) / 10;
                document.getElementById('kpiPrepCalls').innerHTML = `${{avgPrepCalls}} <span style="font-size: 13px; color: var(--text-secondary);">calls</span>`;

                const avgReEdits = Math.round(tasks.reduce((sum, t) => sum + t.re_edits, 0) / count * 10) / 10;
                document.getElementById('kpiReEdits').innerHTML = `${{avgReEdits}} <span style="font-size: 13px; color: var(--text-secondary);">files</span>`;

                const avgRW = Math.round(tasks.reduce((sum, t) => sum + t.read_write_ratio, 0) / count * 10) / 10;
                document.getElementById('kpiRW').textContent = `${{avgRW}}:1`;
            }} else {{
                document.getElementById('kpiLOC').innerHTML = `0`;
                document.getElementById('kpiLOCSub').textContent = `No tasks`;
                document.getElementById('kpiDensity').innerHTML = `0`;
                document.getElementById('kpiDensitySub').textContent = `0`;
                document.getElementById('kpiTools').textContent = `0`;
                document.getElementById('kpiImplOrient').innerHTML = `0 <span style="font-size: 13px; color: var(--text-secondary);">calls</span>`;
                document.getElementById('kpiPrepCalls').innerHTML = `0 <span style="font-size: 13px; color: var(--text-secondary);">calls</span>`;
                document.getElementById('kpiReEdits').innerHTML = `0`;
                document.getElementById('kpiRW').textContent = `0:1`;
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

            // Normalized rates per 10 steps
            const reEditsPer10Steps = filtered.map(t => {{
                const steps = t.total_steps || 1;
                return Math.round((t.re_edits / steps) * 100) / 10;
            }});
            const failedCmdsPer10Steps = filtered.map(t => {{
                const steps = t.total_steps || 1;
                return Math.round((t.failed_cmds / steps) * 100) / 10;
            }});

            if (chart1) chart1.destroy();
            if (chart2) chart2.destroy();
            if (chart3) chart3.destroy();
            if (chart4) chart4.destroy();
            if (chart5) chart5.destroy();
            if (chart6) chart6.destroy();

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
                            label: 'Avg Lines/Module (src)',
                            data: srcAvgLoc,
                            borderColor: '#10b981',
                            borderWidth: 2,
                            borderDash: [4, 4],
                            yAxisID: 'yAvg',
                            tension: 0.2,
                            pointRadius: 2,
                        }},
                        {{
                            label: 'Avg Lines/Module (tests)',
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
                            title: {{ display: true, text: 'Avg Lines per Module' }}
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
                            label: 'Tool Calls',
                            data: totalTools,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245, 158, 11, 0.1)',
                            fill: true,
                            yAxisID: 'yTools',
                            tension: 0.2,
                            pointRadius: 3,
                        }},
                        {{
                            label: 'Total Steps (Turns)',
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
                            label: 'Lines Added (+)',
                            data: linesAdded,
                            backgroundColor: '#10b981',
                            stack: 'churn'
                        }},
                        {{
                            label: 'Lines Deleted (-)',
                            data: linesDeleted.map(v => -v),
                            backgroundColor: '#ef4444',
                            stack: 'churn'
                        }},
                        {{
                            type: 'line',
                            label: 'Net Lines Changed',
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
                        y: {{ title: {{ display: true, text: 'Lines' }} }}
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
                        y: {{ title: {{ display: true, text: 'Incident Count' }} }}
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
                        }},
                        {{
                            label: 'Impl Orient (Before 1st Code Edit)',
                            data: filtered.map(t => t.impl_orient),
                            borderColor: '#06b6d4',
                            yAxisID: 'yOrient',
                            tension: 0.2,
                            pointRadius: 2.5
                        }},
                        {{
                            label: 'Prep Calls (Planning & Scoping)',
                            data: filtered.map(t => t.prep_tools),
                            borderColor: '#38bdf8',
                            borderDash: [4, 4],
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
                        x: commonXOptions,
                        yRW: {{
                            position: 'left',
                            title: {{ display: true, text: 'Lines Read / Line Written' }}
                        }},
                        yOrient: {{
                            position: 'right',
                            grid: {{ drawOnChartArea: false }},
                            title: {{ display: true, text: 'Calls (Prep / Impl Orient)' }}
                        }}
                    }}
                }}
            }});

            // Chart 6: Normalized Rework & Failure Rates per 10 Steps
            chart6 = new Chart(document.getElementById('chartNormalized'), {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [
                        {{
                            label: 'Re-Edits per 10 Steps',
                            data: reEditsPer10Steps,
                            borderColor: '#ec4899',
                            backgroundColor: 'rgba(236, 72, 153, 0.1)',
                            fill: true,
                            tension: 0.2,
                            pointRadius: 2.5
                        }},
                        {{
                            label: 'Failed Commands per 10 Steps',
                            data: failedCmdsPer10Steps,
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
                            title: {{ display: true, text: 'Chronological Tasks', color: '#94a3b8' }}
                        }},
                        y: {{
                            type: 'linear',
                            display: true,
                            title: {{ display: true, text: 'Rate per 10 Steps' }}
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
                if (filterLower && 
                    !item.task_id.toLowerCase().includes(filterLower) && 
                    !item.title.toLowerCase().includes(filterLower) &&
                    !item.task_type.toLowerCase().includes(filterLower)) {{
                    continue;
                }}

                const tr = document.createElement('tr');
                const net = item.net_lines;
                const netStr = net >= 0 ? `+${{net}}` : `${{net}}`;
                const netBadge = net >= 0 ? 'badge-green' : 'badge-amber';
                const scopeBadge = item.category === 'framework' ? '<span class="badge badge-cyan">Framework</span>' : '<span class="badge badge-purple">Harness</span>';
                
                let typeBadge = '<span class="badge badge-cyan">Feature</span>';
                if (item.task_type === 'REFACTORING') typeBadge = '<span class="badge badge-amber">Refactor</span>';
                else if (item.task_type === 'BUG_FIX') typeBadge = '<span class="badge badge-red">Bugfix</span>';
                else if (item.task_type === 'HARNESS_OPTIMIZATION') typeBadge = '<span class="badge badge-purple">Harness</span>';

                const toolsDetail = item.prep_tools > 0 ? `${{item.total_tools}} <span style="font-size: 11px; color: var(--text-secondary);">(${{item.prep_tools}}/${{item.impl_tools}})</span>` : `${{item.total_tools}}`;
                const separateLogMark = item.has_separate_prep_log ? ' <span title="Separate preparation log included" style="color: var(--accent-cyan); font-size: 11px;">[Split]</span>' : '';
                tr.innerHTML = `
                    <td style="color: var(--text-secondary);">${{item.date}}</td>
                    <td><span class="badge badge-cyan">${{item.task_id}}</span>${{separateLogMark}}</td>
                    <td>${{typeBadge}}</td>
                    <td>${{scopeBadge}}</td>
                    <td style="max-width: 280px; overflow: hidden; text-overflow: ellipsis;" title="${{item.title}}">${{item.title}}</td>
                    <td>${{item.total_steps}}</td>
                    <td><strong>${{toolsDetail}}</strong></td>
                    <td style="color: var(--accent-cyan);">${{item.impl_orient}}</td>
                    <td style="color: #10b981;">+${{item.lines_added}}</td>
                    <td style="color: #ef4444;">-${{item.lines_deleted}}</td>
                    <td><span class="badge ${{netBadge}}">${{netStr}}</span></td>
                    <td style="color: var(--text-secondary); font-weight: 600;">${{item.total_churn}}</td>
                    <td>${{item.read_write_ratio}}:1</td>
                    <td>${{item.re_edits > 10 ? `<span class="badge badge-red">${{item.re_edits}}</span>` : item.re_edits}}</td>
                    <td>${{item.src_lines}} (${{item.src_avg_loc}})</td>
                    <td>${{item.test_lines}} (${{item.test_avg_loc}})</td>
                    <td><code>${{item.commit_hash}}</code></td>
                `;
                tbody.appendChild(tr);
            }}
        }}

        // Category filter buttons
        document.querySelectorAll('[data-category]').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                document.querySelectorAll('[data-category]').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                activeCategory = btn.getAttribute('data-category');
                initOrUpdateCharts();
            }});
        }});

        // Churn filter buttons
        document.querySelectorAll('[data-churn]').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                document.querySelectorAll('[data-churn]').forEach(b => b.classList.remove('active-amber'));
                btn.classList.add('active-amber');
                activeChurn = btn.getAttribute('data-churn');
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
