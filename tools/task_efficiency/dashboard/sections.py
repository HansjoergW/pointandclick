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
                    <div class="metric-row"><span>Tools / Docs Snapshot</span><strong id="kpi-tools-docs">-</strong></div>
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
                    <div class="metric-row"><span>Spec Drift (F / C)</span><strong id="kpi-spec-drift">-</strong></div>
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
                </div>
            </div>

            <div class="cluster-card">
                <div class="cluster-heading">4. Agent Efficiency (Last 10 vs. Overall)</div>
                <div id="kpi-avg-tools" class="kpi-primary">-</div>
                <div id="kpi-avg-tools-delta" class="kpi-subtext">Avg tool calls / task</div>
                <div class="metric-list">
                    <div class="metric-row"><span>Avg Read:Write Ratio</span><strong id="kpi-avg-rw">-</strong></div>
                    <div class="metric-row"><span>AST / MCP Ratio</span><strong id="kpi-avg-ast">-</strong></div>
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
                <div class="chart-title">Chart 1: Codebase Growth &amp; Module Density</div>
                <div class="chart-caption">Left axis: Total LOC (Source &amp; Tests) · Right axis: Module Density (Avg LOC / module)</div>
                <div class="chart-wrapper"><canvas id="chart-growth"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 3: Code Churn &amp; Precision</div>
                <div class="chart-caption">Added lines upward (+), Deleted lines downward (-), Net lines overlay</div>
                <div class="chart-wrapper"><canvas id="chart-churn"></canvas></div>
            </div>
        </div>

        <div class="charts-section-title">Agent Efficiency &amp; Quality Guardrails</div>
        <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-title">Chart 2: Task Effort &amp; Tool Calls</div>
                <div class="chart-caption">Total, Preparation, and Implementation tool calls per task</div>
                <div class="chart-wrapper"><canvas id="chart-effort"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 4: Quality &amp; Efficiency Guardrails (per 100 Churned Lines)</div>
                <div class="chart-caption">Normalized via incidents / max(added + deleted, 50) * 100</div>
                <div class="chart-wrapper"><canvas id="chart-guardrails"></canvas></div>
            </div>
            <div class="chart-card">
                <div class="chart-title">Chart 5: Read-to-Write Ratio &amp; Orientation Overhead</div>
                <div class="chart-caption">Independent dual Y-axes: Left = Read:Write Ratio · Right = Orientation Calls</div>
                <div class="chart-wrapper"><canvas id="chart-ratio"></canvas></div>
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
                            <th class="sortable num" data-task-sort="read_write_ratio">R:W</th>
                            <th class="sortable num" data-task-sort="lines_added">+Add</th>
                            <th class="sortable num" data-task-sort="lines_deleted">-Del</th>
                            <th class="sortable num" data-task-sort="net_lines">Net</th>
                            <th class="sortable num" data-task-sort="re_edits">Re-Edits</th>
                            <th class="sortable num" data-task-sort="failed_cmds">Fail Cmd</th>
                            <th class="sortable num" data-task-sort="failed_edits">Fail Edit</th>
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
