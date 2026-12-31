"""HTML body section renderers for the tabbed Project Health & Task Efficiency dashboard."""

from __future__ import annotations


def render_header_and_tabs() -> str:
    """Render the persistent top header with health pills and the 4-tab navigation bar.

    Returns:
        HTML markup string for the header and tab bar.
    """
    return """
    <header class="top-header">
        <div class="header-title-group">
            <h1>Project Health &amp; Task Efficiency Dashboard</h1>
            <div class="header-meta">Generated: <span id="header-timestamp">-</span></div>
        </div>
        <div class="header-pills">
            <span id="pill-drift" class="pill">Drift: -</span>
            <span id="pill-active-task" class="pill">Active: None</span>
            <span id="pill-escalations" class="pill">Escalations: 0</span>
        </div>
    </header>

    <nav class="tab-bar" role="tablist" aria-label="Dashboard sections">
        <button class="tab-btn active" data-tab="overview" role="tab" aria-selected="true">Overview</button>
        <button class="tab-btn" data-tab="specs" role="tab" aria-selected="false">SpecDocs &amp; E2E</button>
        <button class="tab-btn" data-tab="history" role="tab" aria-selected="false">Code &amp; Efficiency History</button>
        <button class="tab-btn" data-tab="tasks" role="tab" aria-selected="false">All Tasks</button>
        <button class="tab-btn" data-tab="guide" role="tab" aria-selected="false">Metrics Guide</button>
    </nav>
    """


def render_overview_tab() -> str:
    """Render the Overview tab with 4 executive KPI clusters, context readiness bars, and recent tasks.

    Returns:
        HTML markup string for the Overview tab panel.
    """
    return """
    <section id="tab-overview" class="tab-panel active">
        <div class="cluster-grid">
            <div class="cluster-card">
                <div class="cluster-heading">1. Codebase &amp; Tests</div>
                <div id="kpi-src-loc" class="kpi-primary">-</div>
                <div id="kpi-codebase-sub" class="kpi-subtext">Framework + Designer LOC</div>
                <div class="metric-list">
                    <div class="metric-row"><span>FW / DSN / Tests LOC</span><strong id="kpi-fw-dsn">-</strong></div>
                    <div class="metric-row"><span>Tests (Unit / Compl. / E2E)</span><strong id="kpi-tests-breakdown">-</strong></div>
                    <div class="metric-row"><span>Tools / Docs Snapshot<span class="info-tip" data-tip="Live LOC of tools/*.py (excl. __pycache__) and docs/*.md (excl. generated reports &amp; zips).">?</span></span><strong id="kpi-tools-docs">-</strong></div>
                    <div class="metric-row"><span>Latest Full QA<span class="info-tip" data-tip="Most recent Full QA run duration and status from docs/engineering/reports/qa_runs.jsonl.">?</span></span><strong id="kpi-latest-qa">N/A</strong></div>
                </div>
            </div>

            <div class="cluster-card">
                <div class="cluster-heading">2. Specs &amp; E2E Readiness</div>
                <div id="kpi-spec-docs" class="kpi-primary">-</div>
                <div id="kpi-spec-docs-sub" class="kpi-subtext">Specification documents</div>
                <div class="metric-list">
                    <div class="metric-row"><span>Features Tested</span><strong id="kpi-spec-features">-</strong></div>
                    <div class="metric-row"><span>Constraints Tested</span><strong id="kpi-spec-constraints">-</strong></div>
                    <div class="metric-row"><span>E2E Covered (F)</span><strong id="kpi-spec-e2e">-</strong></div>
                    <div class="metric-row"><span>Spec Drift (F / C)<span class="info-tip" data-tip="Features/Constraints whose text hash changed without updating linked test markers. Should be 0.">?</span></span><strong id="kpi-spec-drift">-</strong></div>
                </div>
            </div>

            <div class="cluster-card">
                <div class="cluster-heading">3. Delivery &amp; Backlog</div>
                <div id="kpi-total-tasks" class="kpi-primary">-</div>
                <div class="kpi-subtext">Completed &amp; evaluated tasks</div>
                <div class="metric-list">
                    <div class="metric-row"><span>Active Task</span><strong id="kpi-backlog-active">None</strong></div>
                    <div class="metric-row"><span>Planned Backlog</span><strong id="kpi-backlog-planned">0</strong></div>
                    <div class="metric-row"><span>Lessons Learned [ESCALATE]</span><strong id="kpi-lessons-escalate">0</strong></div>
                    <div class="metric-row"><span>Harness Share (4W vs All)<span class="info-tip" data-tip="Weighted HARNESS_OPTIMIZATION share over the latest 4 ISO weeks vs. all-time average. Declining share indicates stabilizing harness and higher product velocity.">?</span></span><strong id="kpi-harness-share">N/A</strong></div>
                </div>
            </div>

            <div class="cluster-card">
                <div class="cluster-heading">4. Agent Efficiency (Last 10 vs. Overall)</div>
                <div id="kpi-avg-tools" class="kpi-primary">-</div>
                <div id="kpi-avg-tools-delta" class="kpi-subtext">Avg tool calls / task</div>
                <div class="metric-list">
                    <div class="metric-row"><span>Avg Read:Write Ratio<span class="info-tip" data-tip="Lines read/inspected divided by gross lines churned. Lower means less exploratory reading per code change.">?</span></span><strong id="kpi-avg-rw">-</strong></div>
                    <div class="metric-row"><span>AST / MCP Ratio<span class="info-tip" data-tip="AST/MCP inspection calls divided by raw file reads (ast_calls / view_calls). Higher indicates stronger targeted AST navigation.">?</span></span><strong id="kpi-avg-ast">-</strong></div>
                    <div class="metric-row"><span>Avg Active Duration<span class="info-tip" data-tip="Active execution time per task with 5-min idle-gap cap and shared-session deduplication.">?</span></span><strong id="kpi-avg-duration">N/A</strong></div>
                    <div class="metric-row"><span>Non-Cached Tok / 100 L<span class="info-tip" data-tip="Exact (input + output) tokens per 100 churned lines (floor 50) for tasks with native token telemetry.">?</span></span><strong id="kpi-avg-tokens">N/A</strong></div>
                    <div class="metric-row"><span>Total Net Churn</span><strong id="kpi-total-churn">-</strong></div>
                </div>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Specification Readiness by Context</h3>
                <span class="card-subtitle">Status: Yellow = Draft/Defined · Blue = Impl. Untested · Green = Impl. Tested</span>
            </div>
            <div id="overview-context-bars" class="context-bars-grid"></div>
        </div>

        <div class="charts-grid" style="margin-bottom: 16px;">
            <div class="chart-card">
                <div class="chart-title">
                    Weekly Harness vs. Non-Harness Share (%)
                    <span class="info-tip" data-tip="ISO-weekly 100% stacked ratio of HARNESS_OPTIMIZATION (bottom) vs. Product/Non-Harness tasks, overlaid with a 4-week trailing rolling average of Harness %.">?</span>
                </div>
                <div class="chart-wrapper"><canvas id="chart-overview-harness-ratio"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">
                    Weekly Task-Type Mix (%)
                    <span class="info-tip" data-tip="ISO-weekly 100% stacked breakdown across all 5 standardized task types: Harness, Feature, Bugfix, Refactoring, and General. Hover for exact weekly counts.">?</span>
                </div>
                <div class="chart-wrapper"><canvas id="chart-overview-task-mix"></canvas></div>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Recent Task Activity</h3>
                <a href="#tasks" id="link-all-tasks" style="font-size: 12.5px; font-weight: 600;">View complete task list &rarr;</a>
            </div>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Task ID</th>
                            <th>Date</th>
                            <th>Title</th>
                            <th>Category</th>
                            <th class="num">Tools</th>
                            <th class="num">Churn (+/-)</th>
                            <th class="num">R:W</th>
                        </tr>
                    </thead>
                    <tbody id="overview-recent-tbody"></tbody>
                </table>
            </div>
        </div>
    </section>
    """


def render_specs_tab() -> str:
    """Render the SpecDocs & E2E tab with context filters, drift/uncovered toggles, and sortable table.

    Returns:
        HTML markup string for the SpecDocs tab panel.
    """
    return """
    <section id="tab-specs" class="tab-panel">
        <div class="filter-bar">
            <div class="filter-group" id="spec-context-pills">
                <span>Context:</span>
                <button class="filter-pill-btn active" data-ctx="ALL">All</button>
                <button class="filter-pill-btn" data-ctx="DSN">DSN</button>
                <button class="filter-pill-btn" data-ctx="FW">FW</button>
                <button class="filter-pill-btn" data-ctx="GAME">GAME</button>
            </div>
            <label class="toggle-label"><input type="checkbox" id="spec-only-drift" /> Only Drift</label>
            <label class="toggle-label"><input type="checkbox" id="spec-only-uncovered" /> Uncovered E2E</label>
        </div>

        <div class="card" id="spec-docs-breakdown">
            <div class="card-header">
                <h3 class="card-title">SpecDocs Status &amp; Drift Breakdown</h3>
                <span class="card-subtitle">Status: Yellow = Draft/Defined · Blue = Impl. Untested · Green = Impl. Tested | E2E: Green = Covered · Blue = Implicit · Gray = Skipped · Amber = Partial/Uncovered</span>
            </div>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th class="sortable" data-spec-sort="name">Spec Document</th>
                            <th class="sortable num" data-spec-sort="total_f">Total F</th>
                            <th class="sortable num" data-spec-sort="drift_f">Drift F</th>
                            <th class="sortable" data-spec-sort="pct_f" style="width: 17%;">Status Distribution F</th>
                            <th class="sortable" data-spec-sort="e2e_f" style="width: 17%;">E2E Distribution F</th>
                            <th class="sortable num" data-spec-sort="total_c">Total C</th>
                            <th class="sortable num" data-spec-sort="drift_c">Drift C</th>
                            <th class="sortable" data-spec-sort="pct_c" style="width: 17%;">Status Distribution C</th>
                            <th class="sortable" data-spec-sort="e2e_c" style="width: 17%;">E2E Distribution C</th>
                        </tr>
                    </thead>
                    <tbody id="spec-docs-tbody"></tbody>
                </table>
            </div>
        </div>
    </section>
    """


def render_history_tab() -> str:
    """Render the Code & Efficiency History tab with scoped filters and 5 refined Chart.js diagrams.

    Returns:
        HTML markup string for the History tab panel.
    """
    return """
    <section id="tab-history" class="tab-panel">
        <div class="filter-bar">
            <div class="filter-group">
                <label for="history-category">Category:</label>
                <select id="history-category" class="control-select">
                    <option value="all">All Tasks</option>
                    <option value="framework">Framework &amp; Product</option>
                    <option value="harness">Harness Optimization</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="history-window">Window:</label>
                <select id="history-window" class="control-select">
                    <option value="all">All Recorded</option>
                    <option value="100">Last 100 Tasks</option>
                    <option value="50">Last 50 Tasks</option>
                    <option value="25">Last 25 Tasks</option>
                </select>
            </div>
            <span id="history-range-summary" class="kpi-subtext" style="margin-left: auto;">-</span>
        </div>

        <div class="charts-section-title">Codebase &amp; Delivery Evolution</div>
        <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-title">Chart 1: Codebase Growth &amp; Module Density<span class="info-tip" data-tip="Tracks total source &amp; test LOC (left) alongside average LOC per Python module (right) to spot monolithic bloat.">?</span></div>
                <div class="chart-caption">Left axis: Total LOC (Source, Tests, Docs, Tools) · Right axis: Module Density (Avg LOC / module)</div>
                <div class="chart-wrapper"><canvas id="chart-growth"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 3: Code Churn &amp; Precision<span class="info-tip" data-tip="Lines added (+) upward, lines deleted (-) downward, and net delta overlay per task.">?</span></div>
                <div class="chart-caption">Added lines upward (+), Deleted lines downward (-), Net lines overlay</div>
                <div class="chart-wrapper"><canvas id="chart-churn"></canvas></div>
            </div>
        </div>

        <div class="charts-section-title">Agent Effort &amp; Quality Guardrails</div>
        <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-title">Chart 2: Task Effort &amp; Tool Calls<span class="info-tip" data-tip="Stacked Preparation + Implementation tool calls per task. Sum equals total tool effort.">?</span></div>
                <div class="chart-caption">Stacked Preparation + Implementation tool calls per task</div>
                <div class="chart-wrapper"><canvas id="chart-effort"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 4: Quality &amp; Efficiency Guardrails (per 100 Churned Lines)<span class="info-tip" data-tip="Re-edited files and failed commands normalized per 100 gross churned lines (min denominator 50) for fair size comparison.">?</span></div>
                <div class="chart-caption">Normalized via incidents / max(added + deleted, 50) * 100</div>
                <div class="chart-wrapper"><canvas id="chart-guardrails"></canvas></div>
            </div>
        </div>

        <div class="charts-section-title">Inspection &amp; Orientation Efficiency</div>
        <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-title">Chart 5a: Read-to-Write Ratio<span class="info-tip" data-tip="Inspected lines divided by gross churned lines per task. Lower indicates tighter context targeting.">?</span></div>
                <div class="chart-caption">Lines inspected vs. lines churned per task (lower = less read overhead)</div>
                <div class="chart-wrapper"><canvas id="chart-rw-ratio"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 5b: Orientation Overhead<span class="info-tip" data-tip="Number of tool calls executed before the very first source/test edit in a task.">?</span></div>
                <div class="chart-caption">Tool calls executed before the first code edit</div>
                <div class="chart-wrapper"><canvas id="chart-orientation"></canvas></div>
            </div>
        </div>

        <div class="charts-section-title">Extended Telemetry: Active Duration, Tokens &amp; Full QA</div>
        <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-title">Chart 6: Active Duration &amp; Token Efficiency<span class="info-tip" data-tip="Stacked Prep + Impl active minutes (300s idle cap, shared-session deduped) vs. non-cached tokens per 100 churned lines.">?</span></div>
                <div class="chart-caption">Left axis: Active Minutes (Prep + Impl) · Right axis: Non-Cached Tokens / 100 Churn</div>
                <div class="chart-wrapper"><canvas id="chart-telemetry"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 7: Full QA Run Duration Trend<span class="info-tip" data-tip="Wall-clock duration of Full QA runs recorded in docs/engineering/reports/qa_runs.jsonl (green = pass, red = fail).">?</span></div>
                <div class="chart-caption">Full QA wall-clock seconds over time (pass/fail color-coded)</div>
                <div class="chart-wrapper"><canvas id="chart-qa-runs"></canvas></div>
            </div>
        </div>
    </section>
    """


def render_tasks_tab() -> str:
    """Render the All Tasks tab with search, filters, sortable headers, and pagination.

    Returns:
        HTML markup string for the Tasks tab panel.
    """
    return """
    <section id="tab-tasks" class="tab-panel">
        <div class="filter-bar">
            <input id="tasks-search" class="control-input" type="search" placeholder="Search Task ID or title..." />
            <div class="filter-group">
                <label for="tasks-status">Status:</label>
                <select id="tasks-status" class="control-select">
                    <option value="ALL">All Statuses</option>
                    <option value="COMPLETED">Completed</option>
                    <option value="ACTIVE">Active</option>
                    <option value="PLANNED">Planned</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="tasks-category">Category:</label>
                <select id="tasks-category" class="control-select">
                    <option value="all">All Categories</option>
                    <option value="framework">Framework</option>
                    <option value="harness">Harness</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="tasks-type">Type:</label>
                <select id="tasks-type" class="control-select">
                    <option value="ALL">All Types</option>
                </select>
            </div>
            <div class="filter-group" style="margin-left: auto;">
                <label for="tasks-page-size">Rows:</label>
                <select id="tasks-page-size" class="control-select">
                    <option value="25">25</option>
                    <option value="50" selected>50</option>
                    <option value="100">100</option>
                    <option value="ALL">All</option>
                </select>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h3 class="card-title">Complete Task Execution &amp; Backlog List</h3>
                <span id="tasks-count-label" class="card-subtitle">-</span>
            </div>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th class="sortable" data-task-sort="status">Status</th>
                            <th class="sortable" data-task-sort="task_id">Task ID</th>
                            <th class="sortable" data-task-sort="date">Date</th>
                            <th class="sortable" data-task-sort="title">Title</th>
                            <th class="sortable" data-task-sort="task_type">Type</th>
                            <th class="sortable num" data-task-sort="total_tools">Tools</th>
                            <th class="sortable num" data-task-sort="total_active_duration_s">Duration</th>
                            <th class="sortable num" data-task-sort="impl_tokens_per_100_churn">Tok/100L</th>
                            <th class="sortable num" data-task-sort="read_write_ratio">R:W</th>
                            <th class="sortable num" data-task-sort="lines_added">+Add</th>
                            <th class="sortable num" data-task-sort="lines_deleted">-Del</th>
                            <th class="sortable num" data-task-sort="net_lines">Net</th>
                            <th class="sortable num" data-task-sort="re_edits">Re-Edits</th>
                            <th class="sortable num" data-task-sort="failed_cmds">Fail Cmd</th>
                        </tr>
                    </thead>
                    <tbody id="tasks-tbody"></tbody>
                </table>
            </div>
            <div class="pagination-bar" id="tasks-pagination">
                <span id="tasks-page-info">-</span>
                <div style="display: flex; gap: 6px;">
                    <button id="tasks-prev-btn" class="page-btn">&larr; Prev</button>
                    <button id="tasks-next-btn" class="page-btn">Next &rarr;</button>
                </div>
            </div>
        </div>
    </section>
    """


def render_guide_tab() -> str:
    """Render the Metrics Guide tab documenting all KPIs, formulas, and chart interpretations.

    Returns:
        HTML markup string for the Metrics Guide tab panel.
    """
    return """
    <section id="tab-guide" class="tab-panel">
        <div class="guide-grid">
            <div class="card">
                <h3 class="card-title" style="margin-bottom: 10px;">Overview KPIs &amp; Codebase Metrics</h3>
                <table>
                    <thead><tr><th>Metric</th><th>Definition &amp; Interpretation</th></tr></thead>
                    <tbody>
                        <tr><td><strong>FW / DSN / Tests LOC</strong></td><td>Live Python line counts in <code>src/pacframework/</code>, <code>src/pacdesigner/</code>, and <code>tests/</code>.</td></tr>
                        <tr><td><strong>Tools / Docs Snapshot</strong></td><td>Live LOC of <code>tools/*.py</code> (excl. <code>__pycache__</code>) and <code>docs/*.md</code> (excl. generated <code>docs/engineering/reports/</code> &amp; <code>*.zip</code>).</td></tr>
                        <tr><td><strong>Module Density</strong></td><td><code>total_loc / module_count</code> (Avg LOC per Python file). Rising values signal modules approaching the 500 LOC decomposition guideline.</td></tr>
                        <tr><td><strong>Spec Drift (F / C)</strong></td><td>Count of Features/Constraints whose specification hash no longer matches linked test markers. Target: <strong>0</strong>.</td></tr>
                        <tr><td><strong>Lessons [ESCALATE]</strong></td><td>Active friction patterns in <code>docs/engineering/lessons_learned.md</code> that occurred &ge; 3 times and are candidates for permanent guidelines.</td></tr>
                        <tr><td><strong>Harness Share (4W vs All)</strong></td><td>Weighted <code>HARNESS_OPTIMIZATION</code> percentage across the latest 4 ISO weeks compared to all-time average (delta in percentage points). Lower recent share indicates a stabilizing harness and higher product velocity.</td></tr>
                        <tr><td><strong>Weekly Task-Mix Charts</strong></td><td>Two ISO-weekly (<code>YYYY-Www</code>) 100% stacked bar charts on Overview: binary Harness vs. Non-Harness share with a 4-week trailing rolling average line, and the 5-type breakdown (<code>Harness</code>, <code>Feature</code>, <code>Bugfix</code>, <code>Refactoring</code>, <code>General</code>).</td></tr>
                    </tbody>
                </table>
            </div>

            <div class="card">
                <h3 class="card-title" style="margin-bottom: 10px;">Agent Efficiency &amp; Chart Formulas</h3>
                <table>
                    <thead><tr><th>Metric / Chart</th><th>Formula &amp; Interpretation</th></tr></thead>
                    <tbody>
                        <tr><td><strong>AST / MCP Ratio</strong></td><td><code>ast_inspection_count / raw_view_calls</code>. Higher (e.g. &ge; 1.0x) means agents rely on targeted AST/MCP queries instead of dumping full files.</td></tr>
                        <tr><td><strong>Read:Write Ratio (5a)</strong></td><td><code>inspected_lines / (lines_added + lines_deleted)</code>. Lower values indicate less exploratory reading per line of code changed.</td></tr>
                        <tr><td><strong>Orientation Overhead (5b)</strong></td><td>Number of tool calls executed before the first source/test edit. Tracks how fast an agent locates its target.</td></tr>
                        <tr><td><strong>Guardrails / 100 Churn (4)</strong></td><td><code>incidents / max(added + deleted, 50) * 100</code> for Re-Edits and Failed Commands. Normalizes quality friction across small and large tasks.</td></tr>
                        <tr><td><strong>Task Effort (2)</strong></td><td>Stacked <strong>Prep Tools</strong> + <strong>Impl Tools</strong> per task. Sum equals total tool calls invoked across preparation and implementation logs.</td></tr>
                        <tr><td><strong>Code Churn (3)</strong></td><td>Added lines plotted upward (+), deleted lines downward (-), with net change overlay.</td></tr>
                        <tr><td><strong>Active Duration (6)</strong></td><td>Sum of inter-step timestamp deltas capped at <code>300s</code> (5 min), split into Prep and Impl with shared-session prefix deduplication.</td></tr>
                        <tr><td><strong>Non-Cached Tok / 100 L (6)</strong></td><td>Exact <code>(input_tokens + output_tokens) / max(added + deleted, 50) * 100</code> where native token fields exist (<code>N/A</code> for legacy V1 logs).</td></tr>
                        <tr><td><strong>Full QA Timing (7)</strong></td><td>Append-only wall-clock duration logged by <code>run_qa.py</code> (Full QA only) to <code>docs/engineering/reports/qa_runs.jsonl</code>.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </section>
    """
