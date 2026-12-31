---
id: LOCAL-SPEC-DASHBOARD
context_id: TOOL-DASH
title: "Project Health & Task Efficiency Dashboard"
type: local_spec
status: IMPLEMENTED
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
> - **Phase 2 (`IMPLEMENTED`):** Extended Telemetry (`F-TOOL-DASH-006`) — Implemented and verified in `TASK-296`.

### F-TOOL-DASH-001: Tabbed Navigation, Inline Help & Modular Single-File Output
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The dashboard organizes content into a compact persistent top header and five primary tabs (`Overview`, `SpecDocs`, `History`, `Tasks`, `Metrics Guide`) with inline `?` hover tooltips while remaining a single self-contained HTML report generated from modular Python submodules.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-001-C-001` | Top-level navigation MUST use five tabs (`Overview`, `SpecDocs`, `History`, `Tasks`, `Metrics Guide`) instead of stacked full-page sections or top-level accordions. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-002` | Active tab state MUST synchronize with the URL hash (`#overview`, `#specs`, `#history`, `#tasks`, `#guide`) so page reloads and links preserve the selected tab. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-003` | The persistent top header MUST display the dashboard title, generation timestamp, and compact health status pills (`Drift: 0` in green or `> 0` in red; active task ID or `Active: None` in neutral styling). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-004` | Generator code under `tools/task_efficiency/dashboard/` MUST be decomposed into focused submodules (each <= 500 LOC) while outputting a single self-contained HTML file. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-001-C-005` | Key KPIs and all History chart titles MUST provide inline `?` hover tooltips (`data-tip`) explaining each metric, complemented by the dedicated `Metrics Guide` (`#guide`) reference tab documenting all KPIs, formulas, and interpretations. | `IMPLEMENTED` | `true` |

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
| `F-TOOL-DASH-002-C-004` | KPI Cluster 4 (Agent Efficiency) MUST display Avg Tool Calls/Task, Avg Read:Write Ratio, and AST/MCP Ratio (formatted as `x` ratio `ast_calls / view_calls`) with a **last-10-tasks vs. overall** trend delta (falling back to `N/A` when `< 2` tasks exist). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-005` | The Overview tab MUST include side-by-side Spec Readiness progress bars per context (`DSN`, `FW`, `GAME`) and a recent-tasks strip (latest 5-10 tasks) linking to the `Tasks` tab. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-006` | KPI Cluster 3 (Delivery & Backlog) MUST display **Harness Share (Last 4 Weeks vs. Overall)** computed over ISO weeks (`YYYY-Www`) from completed task `date` / `commit_timestamp` values (falling back to `N/A` when no dated tasks exist), with an inline `?` tooltip and corresponding `Metrics Guide` documentation. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-002-C-007` | The Overview tab MUST render two side-by-side ISO-weekly 100% stacked bar charts (`Weekly Harness vs. Non-Harness Share` with a 4-week rolling average Harness % line, and `Weekly Task-Type Mix` across `HARNESS_OPTIMIZATION`, `FEATURE_IMPLEMENTATION`, `BUG_FIX`, `REFACTORING`, and `GENERAL`) pre-aggregated in Python (`tools/task_efficiency/dashboard/weekly_mix.py`) with exact counts and percentages in hover tooltips and inline `?` help tooltips. | `IMPLEMENTED` | `true` |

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
| `F-TOOL-DASH-003-C-004` | Status and E2E distribution progress bars MUST display compact inline percentage labels (`%`) alongside the visual segments. | `IMPLEMENTED` | `true` |

---

### F-TOOL-DASH-004: Code & Efficiency History Charts Tab
- **Status:** IMPLEMENTED
- **Phase:** Phase 1
- **Tested:** true

The `History` tab hosts six time-series charts arranged in a strict 3x2 responsive grid with scoped history filters, normalized guardrail metrics, diverging churn bars, separate single-axis inspection charts, and clean date-based X-axes.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-004-C-001` | Chart 1 (Codebase Growth & Module Density) MUST plot codebase LOC on the left Y-axis alongside **Module Density** (`total_loc / module_count`, average LOC per Python module) on the right Y-axis, rendering `null` gaps cleanly for historical rows lacking `codebase_size` data. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-002` | Chart 2 (Task Effort & Tool Calls) MUST display stacked **Prep Tools** + **Impl Tools** bars across the filtered task range so bar width stays readable at 250+ tasks. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-003` | Chart 3 (Code Churn & Precision) MUST plot `Lines Deleted` downward as negative values below the zero baseline, with `Lines Added` upward as positive values. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-004-C-004` | Chart 4 (Quality & Efficiency Guardrails) MUST normalize guardrail incidents (Re-Edits, Failed Commands) per 100 gross churned lines via `(incidents / max(lines_added + lines_deleted, 50)) * 100` so tasks of different sizes remain comparable without zero-churn spikes. | `IMPLEMENTED` | `true` |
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

### F-TOOL-DASH-006: Extended Project & Task Telemetry *(Phase 2 — Implemented)*
- **Status:** IMPLEMENTED
- **Phase:** Phase 2
- **Tested:** true

Telemetry extensions covering historical repository footprint (`docs/`, `tools/`), shared-session-aware phase duration and exact token efficiency, and persistent Full QA run execution timing.

#### Constraints
| Constraint ID | Description | Status | Tested |
| :--- | :--- | :--- | :--- |
| `F-TOOL-DASH-006-C-001` | Historical `docs/` (`.md` excluding `docs/engineering/reports/` and `*.zip`) and `tools/` (`.py` excluding `__pycache__`) LOC trends MUST be backfilled via `git log` per archived task commit/date and plotted alongside codebase growth in History Chart 1 (rendering `null` gaps cleanly where unavailable). | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-006-C-002` | Active duration MUST be derived from transcript `created_at` timestamps by capping inter-step gaps `> 300s` (5 min) at `300s`, split into Preparation (`prep_active_duration_s`, `null` if no prep archive) and Implementation (`impl_active_duration_s`). When `TASK-*-preparation-logs.zip` is a shared-session prefix of `TASK-*-logs.zip` (matched on leading `(step_index, created_at, type)` entries), `impl_active_duration_s` MUST be computed exclusively over the non-overlapping implementation tail. Surfaced in Overview KPI Cluster 4, History charts, and the Tasks table. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-006-C-003` | Exact native token counts (`input_tokens`, `output_tokens`, `cache_read_tokens`) MUST be extracted from `PLANNER_RESPONSE` transcript entries where present (storing `null` / displaying `N/A` for legacy transcripts lacking token fields — no character-based estimation). Metrics MUST split Preparation vs. Implementation using the same deterministic shared-session prefix deduplication as `C-002`, track non-cached tokens (`input_tokens + output_tokens`) as the primary metric normalized per 100 churned lines via `(non_cached_tokens / max(lines_added + lines_deleted, 50)) * 100` (both impl-only and total), and track `cache_read_tokens` separately. Surfaced in Overview KPI Cluster 4, History charts, and the Tasks table. | `IMPLEMENTED` | `true` |
| `F-TOOL-DASH-006-C-004` | Full QA runs executed via `run_qa.py` (excluding `--preflight` and `--check-only`) MUST append one JSONL record `{timestamp, duration_s, passed, test_count, git_branch, git_sha}` to `docs/engineering/reports/qa_runs.jsonl` (fail-safe so I/O errors never fail QA) and surface latest Full QA timing in Overview KPI Cluster 1 plus a Full QA duration trend in the History tab. | `IMPLEMENTED` | `true` |

---

## References
- Generator & Collectors: `tools/task_efficiency/dashboard/builder.py`, `tools/task_efficiency/dashboard/project_stats.py`
- Modular Templates: `tools/task_efficiency/dashboard/templates.py`, `styles.py`, `sections.py`, `scripts.py`, `chart_scripts.py`
- Data Models & DB: `tools/task_efficiency/models.py`, `tools/task_efficiency/db.py`
- Rendered Output: `docs/engineering/reports/task_efficiency_dashboard.html`
