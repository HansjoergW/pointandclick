---
id: TASK-340
title: Add Weekly Harness vs Non-Harness Task Mix Charts to Overview Dashboard
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-340: Add Weekly Harness vs Non-Harness Task Mix Charts to Overview Dashboard."
tags: [task, harness_optimization]
---

# TASK-340: Add Weekly Harness vs Non-Harness Task Mix Charts to Overview Dashboard

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Local Specification: [DASHBOARD_SPEC.md](../../../../tools/task_efficiency/DASHBOARD_SPEC.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `26d8d675-94e2-4bd0-9279-9f09f03e3450`
  - **Implementation Conversation ID:** `26d8d675-94e2-4bd0-9279-9f09f03e3450`
  - **Retrospective Conversation ID:** `26d8d675-94e2-4bd0-9279-9f09f03e3450`
  - **Design & Thought Log:** [TASK-340-thoughts.md](../../../scratch/TASK-340-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-340-preparation-logs.zip](./TASK-340-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-340-logs.zip](./TASK-340-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-340-retro-logs.zip](./TASK-340-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Extend the `Overview` tab of the Project Health & Task Efficiency Dashboard (`tools/task_efficiency/dashboard/`) to visualize how development focus shifts over time from harness work toward product delivery (`FEATURE_IMPLEMENTATION`, `BUG_FIX`, `REFACTORING`, `GENERAL`). Add two side-by-side ISO-weekly 100% stacked bar charts on the `Overview` tab — (1) **Weekly Harness vs. Non-Harness Share** overlaid with a **4-week rolling average Harness % trendline**, and (2) **Weekly Task-Type Mix** showing all 5 standardized `task_type` categories (`Harness`, `Feature`, `Bugfix`, `Refactoring`, `General`) — alongside a **Harness Share (Last 4 Weeks vs. Overall)** KPI in Overview Cluster 3 (*Delivery & Backlog*), inline `?` tooltips, `Metrics Guide` documentation, and updated `DASHBOARD_SPEC.md` constraints.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Deterministic ISO-Weekly Aggregation in Python):** `compute_weekly_task_mix(tasks=...)` in `tools/task_efficiency/dashboard/weekly_mix.py` groups completed tasks with valid `YYYY-MM-DD` dates by chronological ISO week (`YYYY-Www`, e.g. `2026-W52`), computing per-week total count, counts and percentage shares (`0.0–100.0`, rounded to 1 decimal) for `HARNESS_OPTIMIZATION`, `FEATURE_IMPLEMENTATION`, `BUG_FIX`, `REFACTORING`, and `GENERAL`, binary `harness_pct` / `non_harness_pct`, and a 4-week trailing rolling average (`harness_rolling_4w_pct`, averaging up to the last 4 available weeks). Tasks lacking a valid date are excluded cleanly without crashing; empty input returns an empty `weeks: []` structure with `null` summary metrics.
- [x] **AC-2 (Last-4-Weeks vs. Overall Harness Share Summary & Overview KPI):** `compute_weekly_task_mix(...)` computes `overall_harness_pct`, `last_4w_harness_pct` (weighted across all tasks in the latest 4 ISO weeks), and `delta_pp` (`last_4w_harness_pct - overall_harness_pct` in percentage points). Overview KPI Cluster 3 (*Delivery & Backlog*) renders a `Harness Share (4W vs All)` row (`#kpi-harness-share`) displaying both values with color-coded direction (green when declining/stable, amber when rising) and `N/A` when no dated tasks exist.
- [x] **AC-3 (Two Side-by-Side Weekly 100% Stacked Bar Charts on `Overview`):** The `Overview` tab renders a 2-column `.charts-grid` section (between *Specification Readiness by Context* and *Recent Task Activity*) containing:
  1. **`#chart-overview-harness-ratio` ("Weekly Harness vs. Non-Harness Share (%)"):** 100% stacked bar (`Harness` anchored at the 0% baseline, `Non-Harness` stacked above) + **4-week rolling average Harness %** line overlay (`y` scale `0..100%`), with hover tooltips showing ISO week, total task count `n`, exact counts, percentages, and 4W rolling average.
  2. **`#chart-overview-task-mix` ("Weekly Task-Type Mix (%)"):** 100% stacked bar across all 5 standardized types (`Harness`, `Feature`, `Bugfix`, `Refactoring`, `General`), with `Harness` at the 0% baseline and hover tooltips showing ISO week, total task count `n`, and exact count + percentage per type.
- [x] **AC-4 (Chart Lifecycle Isolation, Inline Help & Metrics Guide):** Overview charts are managed in an isolated `overviewCharts` map so switching to/from `#history` never destroys or blanks Overview charts, and returning to `#overview` resizes them cleanly. Both chart headers and the new Cluster 3 KPI include inline `?` hover tooltips (`data-tip`), and the `Metrics Guide` (`#guide`) tab documents the weekly aggregation, 4-week rolling average, and `Harness Share (4W vs All)` KPI (`F-TOOL-DASH-001-C-005`).
- [x] **AC-5 (Submodule Size Cap, Spec Sync & Regenerated Dashboard):** Every Python module under `tools/task_efficiency/dashboard/` remains strictly `<= 500` LOC (`F-TOOL-DASH-001-C-004`, verified by `test_dashboard_submodules_respect_500_loc_ceiling`), `tools/task_efficiency/DASHBOARD_SPEC.md` (`F-TOOL-DASH-002-C-006`, `F-TOOL-DASH-002-C-007`) is synced to `IMPLEMENTED` / `true`, and `docs/engineering/reports/task_efficiency_dashboard.html` is regenerated cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Target Friction / Governance Scope
- **Source / Trigger:** Workflow & harness maturity visibility gap — maintainers need to verify at a glance on the `Overview` tab that investment in `HARNESS_OPTIMIZATION` declines over time while product delivery (`FEATURE_IMPLEMENTATION`, `BUG_FIX`, `REFACTORING`, `GENERAL`) grows as a share of weekly completed tasks.
- **Affected Skills / Scripts / Rules:** `tools/task_efficiency/dashboard/` (builder, new `weekly_mix.py`, HTML sections, Chart.js scripts, client bootstrap script), `tools/task_efficiency/DASHBOARD_SPEC.md`, `tests/tools/task_efficiency/`. No `src/pacframework/` or `src/pacdesigner/` modules are touched.

- **Data Model Changes:** None (SQLite `EfficiencyDatabase` schema and `docs/engineering/reports/task_efficiency_index.json` remain unchanged; all 310+ completed tasks already carry `commit_timestamp` / `date` and `task_type`).
- **Interface & API Changes:**
  - **New Module `tools/task_efficiency/dashboard/weekly_mix.py`:**
    - `TASK_TYPE_ORDER: tuple[str, ...] = ("HARNESS_OPTIMIZATION", "FEATURE_IMPLEMENTATION", "BUG_FIX", "REFACTORING", "GENERAL")`
    - `def compute_weekly_task_mix(*, tasks: list[dict[str, Any]], rolling_window: int = 4) -> dict[str, Any]:`
      - Returns JSON-serializable payload:
        ```python
        {
            "summary": {
                "total_dated_tasks": int,
                "overall_harness_count": int,
                "overall_non_harness_count": int,
                "overall_harness_pct": float | None,
                "last_4w_weeks": list[str],
                "last_4w_total": int,
                "last_4w_harness_count": int,
                "last_4w_harness_pct": float | None,
                "delta_pp": float | None,
            },
            "weeks": [
                {
                    "week": "2026-W52",
                    "total": 24,
                    "harness_count": 6,
                    "non_harness_count": 18,
                    "harness_pct": 25.0,
                    "non_harness_pct": 75.0,
                    "harness_rolling_4w_pct": 28.5,
                    "counts": {"HARNESS_OPTIMIZATION": 6, "FEATURE_IMPLEMENTATION": 11, "BUG_FIX": 4, "REFACTORING": 0, "GENERAL": 3},
                    "pcts": {"HARNESS_OPTIMIZATION": 25.0, "FEATURE_IMPLEMENTATION": 45.8, "BUG_FIX": 16.7, "REFACTORING": 0.0, "GENERAL": 12.5},
                }
            ],
        }
        ```
    - Unknown or unrecognized `task_type` strings are mapped into `"GENERAL"` so percentages always sum cleanly to ~100%.
  - **Payload Addition in `tools/task_efficiency/dashboard/builder.py` (`generate_dashboard_html`):**
    - Adds `"weekly_task_mix": compute_weekly_task_mix(tasks=tasks_records)` to the embedded `RAW_DATA` JSON payload.
  - **Client JS Additions in `tools/task_efficiency/dashboard/chart_scripts.py` & `scripts.py`:**
    - `renderOverviewTaskMixCharts()` in `chart_scripts.py` renders `#chart-overview-harness-ratio` and `#chart-overview-task-mix` into a dedicated `overviewCharts` object (isolated from History's `charts` object).
    - `renderHeaderAndOverview()` in `scripts.py` populates `#kpi-harness-share` and invokes `renderOverviewTaskMixCharts()`.
    - `setActiveTab(tabName)` resizes `overviewCharts` when `target === "overview"`.
- **Design Decisions & Patterns:**
  - **Python-side Pure Aggregation (`weekly_mix.py`):** Computing ISO weeks (`date.fromisoformat(d).isocalendar()`), percentages, and 4-week rolling averages in pure Python guarantees deterministic unit testing, avoids JS timezone/ISO-week pitfalls, and keeps `scripts.py` and `chart_scripts.py` comfortably below the 500 LOC submodule cap (`F-TOOL-DASH-001-C-004`).
  - **Baseline Anchoring:** Both 100% stacked bar charts place `Harness` (`HARNESS_OPTIMIZATION`) as the bottom series (anchored at `0%`) in warm amber (`rgba(245, 158, 11, 0.85)`) so its shrinking band is visually effortless to track without mental subtraction.
  - **Isolated Chart Registries:** Separating `overviewCharts` from History `charts` prevents `renderHistoryCharts()`'s cleanup loop from destroying Overview Chart.js instances.
  - **Zero New CSS Required:** Reuses existing `.charts-grid`, `.chart-card`, `.chart-title`, `.chart-box`, and `.info-tip` classes from `styles.py`.
- **Declarative Overrides & Behavior Suppression:** N/A (internal reporting tool; no engine runtime behaviors modified).
- **Target Files & Work Packages:**
  - [x] **WP1: Weekly Task-Mix Aggregation Engine & Payload Integration**
    - Source: `tools/task_efficiency/dashboard/weekly_mix.py` (new), `tools/task_efficiency/dashboard/builder.py`
    - Tests: `tests/tools/task_efficiency/test_dashboard_weekly_mix.py` (new)
    - Gate: `poetry run pytest tests/tools/task_efficiency/test_dashboard_weekly_mix.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Overview Tab UI, Dual Weekly Charts, Metrics Guide & Dashboard Regeneration**
    - Source: `tools/task_efficiency/dashboard/sections.py`, `tools/task_efficiency/dashboard/chart_scripts.py`, `tools/task_efficiency/dashboard/scripts.py`, `tools/task_efficiency/DASHBOARD_SPEC.md`, `docs/engineering/reports/task_efficiency_dashboard.html` (regenerated)
    - Tests: `tests/tools/task_efficiency/test_dashboard_rendering.py`
    - Gate: `poetry run pytest tests/tools/task_efficiency/` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Current LOC | Est. Added LOC | Projected LOC | Status (`<=500` Green / `500-800` Advisory / `>800` Fail) |
  | :--- | :---: | :---: | :---: | :--- |
  | `tools/task_efficiency/dashboard/weekly_mix.py` (new) | 0 | ~115 | ~115 | Green (`<= 500` & `F-TOOL-DASH-001-C-004`) |
  | `tools/task_efficiency/dashboard/builder.py` | 316 | ~8 | ~324 | Green (`<= 500`) |
  | `tools/task_efficiency/dashboard/sections.py` | 389 | ~38 | ~427 | Green (`<= 500`) |
  | `tools/task_efficiency/dashboard/chart_scripts.py` | 217 | ~125 | ~342 | Green (`<= 500`) |
  | `tools/task_efficiency/dashboard/scripts.py` | 410 | ~22 | ~432 | Green (`<= 500`) |
  | `tests/tools/task_efficiency/test_dashboard_weekly_mix.py` (new) | 0 | ~140 | ~140 | Green (`<= 500`) |
  | `tests/tools/task_efficiency/test_dashboard_rendering.py` | 206 | ~55 | ~261 | Green (`<= 500`) |
- **ADR Reference:** N/A (self-contained local reporting extension under `tools/task_efficiency/dashboard/`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Dashboard Weekly Task-Mix Aggregation (`tools/task_efficiency/dashboard/`)**
  - [NEW] [weekly_mix.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/weekly_mix.py) — Added `TASK_TYPE_ORDER` and `compute_weekly_task_mix(*, tasks, rolling_window=4)` for deterministic ISO-weekly aggregation, 5-type shares, 4W rolling Harness % average, and recent-vs-overall delta.
  - [MODIFY] [builder.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/builder.py) — Wired `compute_weekly_task_mix(tasks=tasks_records)` into `RAW_DATA["weekly_task_mix"]`.
  - [MODIFY] [sections.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/sections.py) — Added `#kpi-harness-share` in Cluster 3, side-by-side `.charts-grid` weekly chart canvases on `Overview`, inline `?` tooltips, and `Metrics Guide` rows.
  - [MODIFY] [chart_scripts.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/chart_scripts.py) — Added `renderOverviewTaskMixCharts()` rendering 100% stacked Harness vs. Non-Harness (+ 4W rolling avg line) and 5-type weekly mix charts into isolated `overviewCharts`.
  - [MODIFY] [scripts.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/scripts.py) — Added `overviewCharts` registry, `#kpi-harness-share` rendering, and Overview tab chart resize lifecycle.
  - [MODIFY] [DASHBOARD_SPEC.md](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/DASHBOARD_SPEC.md) — Synced `F-TOOL-DASH-002-C-006` and `F-TOOL-DASH-002-C-007` to `IMPLEMENTED` / `true`.
  - [MODIFY] [task_efficiency_dashboard.html](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_dashboard.html) — Regenerated standalone dashboard HTML with live weekly task mix data.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_dashboard_weekly_mix.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_dashboard_weekly_mix.py) — Verified empty/undated safety, ISO-week grouping, unknown type fallback, 4W rolling average, weighted 4W delta, and `generate_dashboard_html` payload embedding.
  - [MODIFY] [test_dashboard_rendering.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_dashboard_rendering.py) — Added `test_overview_weekly_task_mix_charts_kpi_and_guide` verifying Overview canvases, KPI, isolated `overviewCharts`, rolling average, all 5 types, and `Metrics Guide` documentation.

### 3. Execution Log / Notes
- **WP1:** Implemented `weekly_mix.py`, integrated `weekly_task_mix` into `builder.py`, and added 3 unit tests in `test_dashboard_weekly_mix.py` (all passing, Ruff/Pyright/ASE preflight clean).
- **WP2:** Implemented Overview dual weekly 100% stacked bar charts (`overviewCharts` isolated from History `charts`), Cluster 3 Harness Share KPI, `Metrics Guide` docs, spec sync, regenerated `task_efficiency_dashboard.html`, and extended `test_dashboard_rendering.py`.
- **WP3 (Independent Audit & Full QA Gate):** Independent read-only `research` subagent audit caught an unstyled `.chart-box` wrapper in `sections.py` (replaced with `.chart-wrapper`, strengthened `test_dashboard_rendering.py`, updated `DASHBOARD_SPEC.md` `last_updated`, regenerated HTML & `test_index.json`, committed `0590e601`). Full `poetry run python run_qa.py` passed 15/15 checks in 107.33s.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/task_efficiency/ -q` (72 passed) & full test suite via `run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (15/15 checks PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (107.33s elapsed)
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.34s)
  [PASS]  Pyright Type Check (Framework) (47.59s)
  [PASS]  ASE Static Compliance Check (50.65s)
  [PASS]  Pytest Functional (Framework) (62.45s)
  [PASS]  Pytest E2E (Scene Designer) (22.81s)
  [PASS]  Pytest E2E (Framework) (18.89s)
  [PASS]  Pytest Tools (52.78s)
  [PASS]  Pytest Repository Scripts (17.54s)
  [PASS]  Pytest Agent Skills (53.36s)
  [PASS]  Ruff Format Check (Demo Game) (0.25s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (7.44s)
  [PASS]  Pytest Functional (Demo Game) (19.39s)
  [PASS]  Pytest Compliance (Demo Game) (16.77s)
  All checks passed!
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 60 agent steps
- **Phases (Tools & Turns):** Prep: 52 tools (4 user turns) | Impl: 56 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 0 calls (before first code edit) | Prep Orient: 52 calls
- **Total Tool Invocations:** 108
- **Top Tools:** `read_file`: 34 (31.5%), `run_command`: 23 (21.3%), `edit_file`: 20 (18.5%), `update_focus`: 13 (12.0%), `call_mcp_tool`: 8 (7.4%)
- **Code Churn:** +712 / -164 lines (Net: +548, Total: 876 across 10 files)
- **Read-to-Write Ratio:** 2.40 | **AST-to-View Ratio:** 0.24 | **Targeted Inspection Ratio:** 0.26

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Independent read-only audit (`HRN-TSK-001`) caught an unstyled `.chart-box` class in `sections.py` (should be `.chart-wrapper` per `styles.py`) prior to Full QA; verifying exact CSS class names in `styles.py` before adding HTML containers prevents Chart.js height-sizing defects. No new recurring friction pattern to add to `lessons_learned.md` (audited for `TASK-340`).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-340-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

