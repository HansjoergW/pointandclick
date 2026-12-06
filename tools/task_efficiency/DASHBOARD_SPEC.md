---
id: LOCAL-SPEC-DASHBOARD
context_id: TOOL-DASH
title: "Project Health & Task Efficiency Dashboard"
type: local_spec
status: DRAFT
description: "Local tool specification for the Project Health & Task Efficiency HTML dashboard under tools/task_efficiency/. Not an official product specification."
last_updated: 2026-12-06
tags: [local-spec, tooling, dashboard, task-efficiency]
---

# LOCAL-SPEC-DASHBOARD: Project Health & Task Efficiency Dashboard

> **Note:** This is a local working specification for internal engineering tooling under `tools/task_efficiency/`. It intentionally follows the project's spec template structure (Features & Constraints) without being registered as an official product specification under `docs/product/specs/`.

## Context

### Scope & Boundaries
- **In Scope:** Data aggregation (`tools/task_efficiency/dashboard/builder.py`), modular HTML/CSS/JS rendering (`tools/task_efficiency/dashboard/`), KPI calculation, Chart.js visualizations, interactive filtering/sorting, and self-contained HTML output (`docs/engineering/reports/task_efficiency_dashboard.html`).
- **Out of Scope:** Core game framework (`src/pacframework/`), Scene Designer (`src/pacdesigner/`), official product specifications (`docs/product/specs/`), and external web servers (dashboard must remain a standalone offline-capable HTML file).

### Narrative Story
> **As a** project maintainer,
> **I want** a structured, tabbed Project Health & Task Efficiency dashboard with concise executive KPIs at the top and focused drill-down views,
> **So that** I can assess overall codebase, specification, backlog, and agent-efficiency health at a glance without scrolling through a cluttered single page.

---

## Features

> **Phasing Legend:**
> - **Phase 1 (`IMPLEMENTED`):** Dashboard Overhaul (`F-TOOL-DASH-001` – `F-TOOL-DASH-005`) — Implemented and verified in `TASK-295`.
> - **Phase 2 (`DRAFT`):** Extended Telemetry (`F-TOOL-DASH-006`) — Planned follow-up requiring parser/DB/QA-runner extensions.

### F-TOOL-DASH-001: Tabbed Navigation & Modular Single-File Output
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The dashboard organizes content into a compact persistent top header and four primary tabs (`Overview`, `SpecDocs`, `History`, `Tasks`) while remaining a single self-contained HTML report generated from modular Python submodules.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-001-C-001` | Top-level navigation MUST use tabs (`Overview`, `SpecDocs`, `History`, `Tasks`) instead of stacked full-page sections or top-level accordions. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-002` | Active tab state MUST synchronize with the URL hash (`#overview`, `#specs`, `#history`, `#tasks`) so page reloads and links preserve the selected tab. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-003` | The persistent top header MUST display the dashboard title, generation timestamp, and compact health status pills (`Drift: 0` in green or `> 0` in red; active task ID or `Active: None` in neutral styling). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-004` | Generator code under `tools/task_efficiency/dashboard/` MUST be decomposed into focused submodules (each <= 500 LOC) while outputting a single self-contained HTML file. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-002: Project Overview & Executive KPIs
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The `Overview` tab presents an at-a-glance summary of project health across four logical KPI clusters, context-level specification progress bars, and a compact recent-activity strip.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-002-C-001` | KPI Cluster 1 (Codebase & Tests) MUST display current LOC breakdown (Framework, Designer, Tests, Tools, Docs snapshot), module count, and test counts (Unit, Compliance, E2E). `Tools` counts `.py` files under `tools/` (excluding `__pycache__`); `Docs` counts `.md` files under `docs/` (excluding generated files under `docs/engineering/reports/` and `*.zip` archives). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-002` | KPI Cluster 2 (Specs & E2E Readiness) MUST display total SpecDocs, % Features `IMPLEMENTED_TESTED`, % E2E Covered, and a highlighted Drift alert count. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-003` | KPI Cluster 3 (Delivery & Backlog) MUST display completed task count, active task count/ID, planned task count, and escalated Lessons Learned (`[ESCALATE]`) count. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-004` | KPI Cluster 4 (Agent Efficiency) MUST display Avg Tool Calls/Task, Avg Read:Write Ratio, and AST/MCP adoption rate with a **last-10-tasks vs. overall** trend delta (falling back to `N/A` when `< 2` tasks exist). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-005` | The Overview tab MUST include side-by-side Spec Readiness progress bars per context (`DSN`, `FW`, `GAME`) and a recent-tasks strip (latest 5-10 tasks) linking to the `Tasks` tab. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-003: SpecDocs & E2E Breakdown Tab
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The `SpecDocs` tab provides the detailed specification status, hash-drift, and E2E coverage breakdown table with local context and health filters.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-003-C-001` | The tab MUST provide context filter pills (`All`, `DSN`, `FW`, `GAME`) and quick-filter toggles (`Only Drift`, `Uncovered E2E`). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-003-C-002` | Table columns (Spec Document, Total F/C, Drift F/C, Status %, E2E %) MUST support client-side sorting. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-003-C-003` | Global task-history filters (time window, task category) MUST NOT clutter or affect the static SpecDocs tab. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-004: Code & Efficiency History Charts Tab
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The `History` tab hosts the five time-series charts with scoped history filters, normalized guardrail metrics, diverging churn bars, dual-axis scaling where appropriate, and clean date-based X-axes.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-004-C-001` | Chart 1 (Codebase Growth & Module Density) MUST plot codebase LOC on the left Y-axis alongside **Module Density** (`total_loc / module_count`, average LOC per Python module) on the right Y-axis, rendering `null` gaps cleanly for historical rows lacking `codebase_size` data. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-002` | Chart 2 (Task Effort & Tool Calls) MUST display task effort and tool call volume across the filtered task range. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-003` | Chart 3 (Code Churn & Precision) MUST plot `Lines Deleted` downward as negative values below the zero baseline, with `Lines Added` upward as positive values. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-004` | Chart 4 (Quality & Efficiency Guardrails) MUST normalize guardrail incidents (Re-Edits, Failed Commands, Failed Edits) per 100 gross churned lines via `(incidents / max(lines_added + lines_deleted, 50)) * 100` so tasks of different sizes remain comparable without zero-churn spikes. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-005` | Read-to-Write Ratio (Chart 5a) and Orientation Overhead (Chart 5b) MUST be rendered as two dedicated single-axis charts side-by-side on Row 3 of a strict 2-column responsive grid (3 rows x 2 charts on desktop) so neither curve is flattened or cramped. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-006` | All history charts MUST use a task-ordered category X-axis (one point per task so same-day tasks never stack) with sparse `YYYY-MM-DD` tick labels (`autoSkip: true`, `maxTicksLimit: 12`, fallback `TASK-XXX` if date missing) and hover tooltips displaying `TASK-XXX`, title, date, and exact metrics. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-007` | Task category (`All`, `Framework`, `Harness`) and range/window filters MUST be scoped to the `History` (and `Tasks`) views. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-005: Complete Interactive Task List Tab
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The `Tasks` tab displays the complete history of all recorded tasks without artificial truncation, augmented with client-side search, filtering, sorting, and pagination.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-005-C-001` | The task table MUST include all tasks from the efficiency database (removing the legacy 50-task slice limit). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-005-C-002` | Users MUST be able to search by Task ID or title, filter by category and `task_type`, and sort by any numeric or identifier column. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-005-C-003` | The table MUST support client-side pagination with selectable page sizes (`25`, `50`, `100`, `All`) to balance responsiveness with full-list inspection. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-005-C-004` | Active and Planned tasks from `docs/engineering/tasks/active/` and `planned/` MUST be included with a filterable `Status` control (`All`, `Completed`, `Active`, `Planned`), displaying `—` in numeric metric columns and sorting `—` to the bottom on numeric sorts. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-006: Extended Project & Task Telemetry *(Phase 2 — Planned)*
- **Status:** DRAFT
- **Phase:** Phase 2
- **Tested:** false

Planned telemetry extensions covering historical repository footprint (`docs/`, `tools/`), phase-aware task duration and token efficiency, and Full QA run execution timing.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-006-C-001` | Historical `docs/` and `tools/` size trends MAY be backfilled via `git log` for plotting alongside codebase growth in Chart 1 (live snapshot is already covered in `F-TOOL-DASH-002-C-001`). | `DRAFT` | `false` |
| `F-TOOL-DASH-006-C-002` | Active implementation duration MUST be derived from transcript timestamps using an idle-gap cap (e.g., capping inter-step gaps > 5 min) AND separated into **Preparation** (`prep_active_duration_s`) vs. **Implementation** (`impl_active_duration_s`) so user breaks and prep sessions do not distort execution time. | `DRAFT` | `false` |
| `F-TOOL-DASH-006-C-003` | Estimated token usage MUST be split by phase (**Preparation** vs. **Implementation**, leveraging `TASK-*-preparation-logs.zip` vs. `TASK-*-logs.zip`) and normalized as **Estimated Tokens per 100 changed lines (churn)** (both impl-only and total) for fair cross-task comparison, clearly labeled as `~k tokens (est.)`. | `DRAFT` | `false` |
| `F-TOOL-DASH-006-C-004` | Full QA run duration MUST be recorded by `run_qa.py` into a lightweight append-only log (e.g., JSONL with timestamp, duration, pass/fail, test count) and surfaced as a trend/KPI in the dashboard, optionally supplemented by transcript parsing for older tasks. | `DRAFT` | `false` |
| `F-TOOL-DASH-006-C-005` | *(Optional / Low Priority)* Workpackage count MAY be parsed from task Section I/II (`WP-\d+`) where present, displaying `N/A` for legacy tasks without workpackages. | `DRAFT` | `false` |

---

## References
- Current Generator: `tools/task_efficiency/dashboard/builder.py`
- Current Template: `tools/task_efficiency/dashboard/templates.py`
- Data Models & DB: `tools/task_efficiency/models.py`, `tools/task_efficiency/db.py`
- Rendered Output: `docs/engineering/reports/task_efficiency_dashboard.html`
