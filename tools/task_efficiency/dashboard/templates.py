"""HTML template and CSS/JS generator for the Task Efficiency interactive dashboard."""

from __future__ import annotations


def render_dashboard_html(*, json_payload: str) -> str:
    """Render full HTML document embedding the JSON payload and interactive Chart.js scripts."""
    return f"""<!DOCTYPE html>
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
            margin-bottom: 24px;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            flex-wrap: wrap;
            gap: 16px;
        }}
        h1 {{ font-size: 24px; font-weight: 700; color: var(--text-primary); }}
        .header-meta {{ font-size: 13px; color: var(--text-secondary); }}
        .toolbar {{
            display: flex;
            gap: 16px;
            margin-bottom: 24px;
            flex-wrap: wrap;
            background: var(--card-bg);
            padding: 16px;
            border-radius: 8px;
            border: 1px solid var(--border-color);
        }}
        .filter-group {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .filter-group label {{
            font-size: 13px;
            font-weight: 600;
            color: var(--text-secondary);
        }}
        select {{
            background: #0f172a;
            color: var(--text-primary);
            border: 1px solid var(--border-color);
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 13px;
            outline: none;
        }}
        select:focus {{ border-color: var(--accent-cyan); }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .kpi-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}
        .kpi-title {{ font-size: 12px; font-weight: 600; color: var(--text-secondary); text-transform: uppercase; }}
        .kpi-value {{ font-size: 24px; font-weight: 700; color: var(--text-primary); }}
        .kpi-subtext {{ font-size: 11px; color: var(--text-secondary); }}
        .charts-container {{
            display: flex;
            flex-direction: column;
            gap: 24px;
            margin-bottom: 32px;
        }}
        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 16px;
            height: 380px;
            display: flex;
            flex-direction: column;
        }}
        .chart-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}
        .chart-title {{ font-size: 15px; font-weight: 600; color: var(--text-primary); }}
        .chart-wrapper {{ flex: 1; position: relative; min-height: 0; }}
        .table-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 16px;
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            text-align: left;
        }}
        th, td {{
            padding: 8px 12px;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{ color: var(--text-secondary); font-weight: 600; white-space: nowrap; }}
        tr:hover {{ background-color: rgba(255, 255, 255, 0.02); }}
        .badge {{
            display: inline-block;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge-framework {{ background: rgba(56, 189, 248, 0.2); color: #38bdf8; border: 1px solid #38bdf8; }}
        .badge-harness {{ background: rgba(245, 158, 11, 0.2); color: #f59e0b; border: 1px solid #f59e0b; }}
        .spec-bar {{
            display: flex;
            width: 100%;
            height: 20px;
            border-radius: 4px;
            overflow: hidden;
            background: rgba(148, 163, 184, 0.15);
            font-size: 11px;
            font-weight: 700;
        }}
        .spec-bar-seg {{
            display: flex;
            align-items: center;
            justify-content: center;
            white-space: nowrap;
            overflow: hidden;
            min-width: 18px;
        }}
        .seg-draft {{ background: #eab308; color: #0f172a; }}
        .seg-impl-untested {{ background: #3b82f6; color: #ffffff; }}
        .seg-impl-tested {{ background: #22c55e; color: #0f172a; }}
        .seg-e2e-covered {{ background: #22c55e; color: #0f172a; }}
        .seg-e2e-implicit {{ background: #0ea5e9; color: #ffffff; }}
        .seg-e2e-skipped {{ background: #64748b; color: #f8fafc; }}
        .seg-e2e-uncovered {{ background: #f59e0b; color: #0f172a; }}
        .e2e-none {{ color: var(--text-muted); font-size: 11px; font-style: italic; }}
        .spec-doc-divider td {{ border-top: 1px solid rgba(148, 163, 184, 0.25); }}
        .drift-alert {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            background: #fef08a;
            color: #0f172a;
            font-weight: 700;
        }}
    </style>
</head>
<body>
    <header>
        <div>
            <h1>Task Efficiency & Codebase Growth Dashboard</h1>
            <div class="header-meta">Autonomous Software Engineering &bull; Quantitative Execution Metrics</div>
        </div>
        <div id="stats-counter" class="header-meta">Loading dataset...</div>
    </header>

    <div class="toolbar">
        <div class="filter-group">
            <label for="scope-filter">Scope:</label>
            <select id="scope-filter">
                <option value="all">All Scopes</option>
                <option value="framework">Framework &amp; Gameplay</option>
                <option value="harness">Harness &amp; Tooling</option>
            </select>
        </div>
        <div class="filter-group">
            <label for="churn-filter">Churn Size:</label>
            <select id="churn-filter">
                <option value="all">All Sizes</option>
                <option value="micro">Micro-Tasks (&lt; 100 lines churn)</option>
                <option value="major">Major-Tasks (&ge; 100 lines churn)</option>
            </select>
        </div>
    </div>

    <div class="kpi-grid" style="margin-bottom: 16px;">
        <div class="kpi-card">
            <div class="kpi-title">Spec Docs</div>
            <div id="kpi-spec-docs" class="kpi-value">-</div>
            <div class="kpi-subtext">Specification documents</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Spec Features</div>
            <div id="kpi-spec-features" class="kpi-value">-</div>
            <div id="kpi-spec-features-sub" class="kpi-subtext">-</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Spec Constraints</div>
            <div id="kpi-spec-constraints" class="kpi-value">-</div>
            <div id="kpi-spec-constraints-sub" class="kpi-subtext">-</div>
        </div>
    </div>

    <div class="card" id="spec-docs-breakdown" style="margin-bottom: 16px;">
        <h3 style="margin-top: 0; margin-bottom: 12px;">SpecDocs Status &amp; Drift Breakdown <span style="font-size: 12px; font-weight: normal; color: var(--text-muted); margin-left: 8px;">(Status: Yellow = Draft/Defined · Blue = Impl. Untested · Green = Impl. Tested | E2E: Green = Covered · Blue = Implicit · Gray = Skipped · Amber = Partial/Uncovered)</span></h3>
        <div style="overflow-x: auto;">
            <table>
                <thead>
                    <tr>
                        <th>Spec Document</th>
                        <th>Total F</th>
                        <th>Drift F</th>
                        <th style="width: 18%;">Status Distribution F</th>
                        <th style="width: 18%;">E2E Distribution F</th>
                        <th>Total C</th>
                        <th>Drift C</th>
                        <th style="width: 18%;">Status Distribution C</th>
                        <th style="width: 18%;">E2E Distribution C</th>
                    </tr>
                </thead>
                <tbody id="spec-docs-tbody"></tbody>
            </table>
        </div>
    </div>

    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-title">Selected Tasks</div>
            <div id="kpi-total-tasks" class="kpi-value">-</div>
            <div class="kpi-subtext">Evaluated execution logs</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Average Tool Calls</div>
            <div id="kpi-avg-tools" class="kpi-value">-</div>
            <div class="kpi-subtext">Tools invoked per task</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Average Read:Write Ratio</div>
            <div id="kpi-avg-rw" class="kpi-value">-</div>
            <div class="kpi-subtext">Lines inspected vs churned</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Total Churn</div>
            <div id="kpi-total-churn" class="kpi-value">-</div>
            <div class="kpi-subtext">Net lines changed</div>
        </div>
    </div>

    <div class="charts-container">
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">Chart 1: Codebase Growth &amp; Module Density</div>
            </div>
            <div class="chart-wrapper"><canvas id="chart-growth"></canvas></div>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">Chart 2: Task Effort &amp; Tool Calls</div>
            </div>
            <div class="chart-wrapper"><canvas id="chart-effort"></canvas></div>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">Chart 3: Code Churn &amp; Precision</div>
            </div>
            <div class="chart-wrapper"><canvas id="chart-churn"></canvas></div>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">Chart 4: Quality &amp; Efficiency Guardrails</div>
            </div>
            <div class="chart-wrapper"><canvas id="chart-guardrails"></canvas></div>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">Chart 5: Read-to-Write Ratio &amp; Orientation Overhead</div>
            </div>
            <div class="chart-wrapper"><canvas id="chart-ratio"></canvas></div>
        </div>
    </div>

    <div class="table-card">
        <h3 style="margin-bottom: 12px; font-size: 15px;">Task Execution Details</h3>
        <table>
            <thead>
                <tr>
                    <th>Task</th>
                    <th>Date</th>
                    <th>Type</th>
                    <th>Steps</th>
                    <th>Tools</th>
                    <th>Added</th>
                    <th>Deleted</th>
                    <th>Net</th>
                    <th>R:W Ratio</th>
                    <th>Commit</th>
                </tr>
            </thead>
            <tbody id="table-body"></tbody>
        </table>
    </div>

    <script>
        const RAW_DATA = {json_payload};

        let chartGrowth, chartEffort, chartChurn, chartGuardrails, chartRatio;

        function getFilteredData() {{
            const scope = document.getElementById("scope-filter").value;
            const churn = document.getElementById("churn-filter").value;

            return RAW_DATA.tasks.filter(t => {{
                if (scope !== "all" && t.category !== scope) return false;
                if (churn === "micro" && t.total_churn >= 100) return false;
                if (churn === "major" && t.total_churn < 100) return false;
                return true;
            }});
        }}

        function updateKPIs(data) {{
            const total = data.length;
            document.getElementById("kpi-total-tasks").textContent = total;
            document.getElementById("stats-counter").textContent = `Showing ${{total}} of ${{RAW_DATA.tasks.length}} tasks`;

            if (total === 0) {{
                document.getElementById("kpi-avg-tools").textContent = "0";
                document.getElementById("kpi-avg-rw").textContent = "0.0:1";
                document.getElementById("kpi-total-churn").textContent = "0";
                return;
            }}

            const avgTools = Math.round(data.reduce((acc, t) => acc + (t.total_tools || 0), 0) / total);
            const avgRw = (data.reduce((acc, t) => acc + (t.read_write_ratio || 0), 0) / total).toFixed(1);
            const totalNet = data.reduce((acc, t) => acc + (t.net_lines || 0), 0);

            document.getElementById("kpi-avg-tools").textContent = avgTools;
            document.getElementById("kpi-avg-rw").textContent = avgRw + ":1";
            document.getElementById("kpi-total-churn").textContent = (totalNet > 0 ? "+" : "") + totalNet;
        }}

        function updateTable(data) {{
            const tbody = document.getElementById("table-body");
            tbody.innerHTML = "";
            const recent = data.slice(-50).reverse();
            for (const t of recent) {{
                const tr = document.createElement("tr");
                const badgeClass = t.category === "harness" ? "badge-harness" : "badge-framework";
                tr.innerHTML = `
                    <td><strong>${{t.task_id}}</strong>: ${{t.title}}</td>
                    <td>${{t.date}}</td>
                    <td><span class="badge ${{badgeClass}}">${{t.task_type}}</span></td>
                    <td>${{t.total_steps}}</td>
                    <td>${{t.total_tools}}</td>
                    <td style="color: #10b981;">+${{t.lines_added}}</td>
                    <td style="color: #ef4444;">-${{t.lines_deleted}}</td>
                    <td>${{t.net_lines > 0 ? '+' : ''}}${{t.net_lines}}</td>
                    <td>${{t.read_write_ratio}}:1</td>
                    <td><code>${{t.commit_hash}}</code></td>
                `;
                tbody.appendChild(tr);
            }}
        }}

        function initCharts() {{
            const commonOptions = {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    x: {{ grid: {{ color: "rgba(255, 255, 255, 0.05)" }}, ticks: {{ color: "#94a3b8", maxRotation: 45, minRotation: 45 }} }},
                    y: {{ grid: {{ color: "rgba(255, 255, 255, 0.05)" }}, ticks: {{ color: "#94a3b8" }} }}
                }},
                plugins: {{
                    legend: {{ labels: {{ color: "#f8fafc", boxWidth: 12 }} }}
                }}
            }};

            chartGrowth = new Chart(document.getElementById("chart-growth"), {{
                type: "line",
                data: {{ labels: [], datasets: [] }},
                options: commonOptions
            }});
            chartEffort = new Chart(document.getElementById("chart-effort"), {{
                type: "line",
                data: {{ labels: [], datasets: [] }},
                options: commonOptions
            }});
            chartChurn = new Chart(document.getElementById("chart-churn"), {{
                type: "bar",
                data: {{ labels: [], datasets: [] }},
                options: commonOptions
            }});
            chartGuardrails = new Chart(document.getElementById("chart-guardrails"), {{
                type: "line",
                data: {{ labels: [], datasets: [] }},
                options: commonOptions
            }});
            chartRatio = new Chart(document.getElementById("chart-ratio"), {{
                type: "line",
                data: {{ labels: [], datasets: [] }},
                options: commonOptions
            }});
        }}

        function refreshCharts(data) {{
            const labels = data.map(t => t.label);

            chartGrowth.data = {{
                labels: labels,
                datasets: [
                    {{ label: "src LOC", data: data.map(t => t.src_lines), borderColor: "#38bdf8", tension: 0.2 }},
                    {{ label: "tests LOC", data: data.map(t => t.test_lines), borderColor: "#10b981", tension: 0.2 }}
                ]
            }};
            chartGrowth.update();

            chartEffort.data = {{
                labels: labels,
                datasets: [
                    {{ label: "Total Tools", data: data.map(t => t.total_tools), borderColor: "#f59e0b", tension: 0.2 }},
                    {{ label: "Total Steps", data: data.map(t => t.total_steps), borderColor: "#8b5cf6", tension: 0.2 }}
                ]
            }};
            chartEffort.update();

            chartChurn.data = {{
                labels: labels,
                datasets: [
                    {{ label: "Added", data: data.map(t => t.lines_added), backgroundColor: "#10b981" }},
                    {{ label: "Deleted", data: data.map(t => t.lines_deleted), backgroundColor: "#ef4444" }}
                ]
            }};
            chartChurn.update();

            chartGuardrails.data = {{
                labels: labels,
                datasets: [
                    {{ label: "Re-Edits", data: data.map(t => t.re_edits), borderColor: "#ec4899", tension: 0.2 }},
                    {{ label: "Failed Commands", data: data.map(t => t.failed_cmds), borderColor: "#ef4444", tension: 0.2 }}
                ]
            }};
            chartGuardrails.update();

            chartRatio.data = {{
                labels: labels,
                datasets: [
                    {{ label: "Read:Write Ratio", data: data.map(t => t.read_write_ratio), borderColor: "#06b6d4", tension: 0.2 }},
                    {{ label: "Orientation Overhead", data: data.map(t => t.impl_orient), borderColor: "#f59e0b", tension: 0.2 }}
                ]
            }};
            chartRatio.update();
        }}

        function renderSegmentedBar(total, segs) {{
            if (total === 0) {{
                return `<div class="spec-bar"><div class="spec-bar-seg" style="width:100%;color:#94a3b8;">0</div></div>`;
            }}
            const inner = segs
                .filter(s => s.count > 0)
                .map(s => `<div class="spec-bar-seg ${{s.cls}}" style="width:${{(s.count / total) * 100}}%;" title="${{s.label}}: ${{s.count}}">${{s.count}}</div>`)
                .join("");
            return `<div class="spec-bar">${{inner}}</div>`;
        }}

        function renderSpecBar(item) {{
            return renderSegmentedBar(item.total || 0, [
                {{ count: item.draft_defined || 0, cls: "seg-draft", label: "Draft/Defined" }},
                {{ count: item.implemented_untested || 0, cls: "seg-impl-untested", label: "Implemented (untested)" }},
                {{ count: item.implemented_tested || 0, cls: "seg-impl-tested", label: "Implemented (tested)" }}
            ]);
        }}

        function renderE2EBar(e2e) {{
            if (!e2e) {{
                return `<span class="e2e-none">No E2E manifest</span>`;
            }}
            return renderSegmentedBar(e2e.total || 0, [
                {{ count: e2e.covered || 0, cls: "seg-e2e-covered", label: "E2E Covered" }},
                {{ count: e2e.implicit || 0, cls: "seg-e2e-implicit", label: "E2E Implicit" }},
                {{ count: e2e.skipped || 0, cls: "seg-e2e-skipped", label: "E2E Skipped" }},
                {{ count: e2e.partial_uncovered || 0, cls: "seg-e2e-uncovered", label: "E2E Partial/Uncovered" }}
            ]);
        }}

        function renderDriftCell(drift) {{
            return drift > 0 ? `<span class="drift-alert">${{drift}}</span>` : `${{drift}}`;
        }}

        function renderSpecDocsTable(documents) {{
            const tbody = document.getElementById("spec-docs-tbody");
            if (!tbody) return;
            tbody.innerHTML = documents.map((doc) => {{
                const f = doc.features || {{ total: 0, drift: 0, draft_defined: 0, implemented_untested: 0, implemented_tested: 0 }};
                const c = doc.constraints || {{ total: 0, drift: 0, draft_defined: 0, implemented_untested: 0, implemented_tested: 0 }};
                return `
                    <tr>
                        <td><strong>${{doc.name}}</strong></td>
                        <td>${{f.total}}</td>
                        <td>${{renderDriftCell(f.drift)}}</td>
                        <td>${{renderSpecBar(f)}}</td>
                        <td>${{renderE2EBar(doc.e2e_features)}}</td>
                        <td>${{c.total}}</td>
                        <td>${{renderDriftCell(c.drift)}}</td>
                        <td>${{renderSpecBar(c)}}</td>
                        <td>${{renderE2EBar(doc.e2e_constraints)}}</td>
                    </tr>
                `;
            }}).join("");
        }}

        function render() {{
            const specStats = RAW_DATA.spec_stats || {{ spec_docs: 0, features: {{ total: 0, draft_planned: 0, implemented: 0, tested: 0, e2e_covered: 0, e2e_implicit: 0 }}, constraints: {{ total: 0, draft_planned: 0, implemented: 0, tested: 0, e2e_covered: 0, e2e_implicit: 0 }}, documents: [] }};
            document.getElementById("kpi-spec-docs").textContent = specStats.spec_docs;
            document.getElementById("kpi-spec-features").textContent = specStats.features.total;
            document.getElementById("kpi-spec-features-sub").textContent =
                `Draft/Planned: ${{specStats.features.draft_planned}} · Implemented: ${{specStats.features.implemented}} · Tested: ${{specStats.features.tested}} · E2E: ${{specStats.features.e2e_covered || 0}} covered / ${{specStats.features.e2e_implicit || 0}} implicit`;
            document.getElementById("kpi-spec-constraints").textContent = specStats.constraints.total;
            document.getElementById("kpi-spec-constraints-sub").textContent =
                `Draft/Planned: ${{specStats.constraints.draft_planned}} · Implemented: ${{specStats.constraints.implemented}} · Tested: ${{specStats.constraints.tested}} · E2E: ${{specStats.constraints.e2e_covered || 0}} covered / ${{specStats.constraints.e2e_implicit || 0}} implicit`;
            renderSpecDocsTable(specStats.documents || []);

            const data = getFilteredData();
            updateKPIs(data);
            updateTable(data);
            refreshCharts(data);
        }}

        document.getElementById("scope-filter").addEventListener("change", render);
        document.getElementById("churn-filter").addEventListener("change", render);

        initCharts();
        render();
    </script>
</body>
</html>
"""
