---
id: TASK-283
title: Add E2E Test Distribution to Task Efficiency Dashboard
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-283: Add E2E Test Distribution to Task Efficiency Dashboard."
tags: [task, harness_optimization]
---

# TASK-283: Add E2E Test Distribution to Task Efficiency Dashboard

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - E2E Coverage Engine: [tools/ase_compliance/governance/spec/e2e_coverage.py](../../../../tools/ase_compliance/governance/spec/e2e_coverage.py)
  - Dashboard Builder & Templates: [tools/task_efficiency/dashboard/builder.py](../../../../tools/task_efficiency/dashboard/builder.py), [tools/task_efficiency/dashboard/templates.py](../../../../tools/task_efficiency/dashboard/templates.py)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `code.md`, `tests.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `edfc8047-d38f-4463-b445-3cf5bfee36aa`
  - **Implementation Conversation ID:** `edfc8047-d38f-4463-b445-3cf5bfee36aa`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-283-thoughts.md](../../../scratch/TASK-283-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-283-preparation-logs.zip](./TASK-283-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-283-logs.zip](./TASK-283-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-283-retro-logs.zip](./TASK-283-retro-logs.zip) (Optional)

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
Extend the Task Efficiency Dashboard's "SpecDocs Status & Drift Breakdown" table to display E2E Test Distribution (`E2E Distribution F` and `E2E Distribution C`) alongside the existing Status Distribution bars. Aggregate per-document direct (`covered`) and indirect (`implicit`) E2E coverage—as well as `partial`, `skipped`, and `uncovered` counts—dynamically across all specification contexts (`dsn`, `fw`, `game`) that define a `docs/product/usecases/<context>/e2e_coverage.yaml` manifest via `compute_e2e_coverage()`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Multi-Context E2E Coverage Aggregation:** `_compute_spec_stats()` in `tools/task_efficiency/dashboard/builder.py` automatically discovers every context in `ALLOWED_DOMAINS` (`dsn`, `fw`, `game`) that has a `docs/product/usecases/<context>/e2e_coverage.yaml` manifest, runs `compute_e2e_coverage()`, and attaches per-document E2E coverage counts (`covered`, `implicit`, `partial`, `skipped`, `uncovered`) for both Features (`F`) and Constraints (`C`).
- [x] **E2E Distribution Columns in Breakdown Table:** The "SpecDocs Status & Drift Breakdown" table in `tools/task_efficiency/dashboard/templates.py` renders `E2E Distribution F` alongside `Status Distribution F` and `E2E Distribution C` alongside `Status Distribution C`, displaying 4 distinct stacked segments: `Covered` (Green), `Implicit` (Blue/Teal), `Skipped` (Muted Gray), and `Partial/Uncovered` (Amber/Yellow), with a clear legend in the card header.
- [x] **Graceful Placeholder for Contexts Without Manifest:** Spec documents in contexts without an `e2e_coverage.yaml` (e.g., `fw`, `game` initially) render a muted `"No E2E manifest"` placeholder instead of misleading `0%` / `Uncovered` bars.
- [x] **KPI Subtext Summary:** The top `Spec Features` and `Spec Constraints` KPI cards include E2E `Covered` and `Implicit` totals in their subtext.
- [x] **Headless Unit Verification & Regenerated Dashboard:** Unit tests in `tests/tools/task_efficiency/test_dashboard_spec_stats.py` verify multi-context E2E stats aggregation, missing-manifest fallback, and HTML rendering, and `docs/engineering/reports/task_efficiency_dashboard.html` is regenerated cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Target Friction / Governance Scope
- **Source / Trigger:** User request to surface Spec-to-E2E coverage (`e2e_coverage.yaml` SSOT) directly in the Task Efficiency Dashboard alongside SpecDocs Status Distribution.
- **Affected Skills / Scripts / Rules:** `tools/task_efficiency/dashboard/builder.py`, `tools/task_efficiency/dashboard/templates.py`, `tests/tools/task_efficiency/test_dashboard_spec_stats.py`, `docs/engineering/reports/task_efficiency_dashboard.html`.

- **Data Model Changes:** Extend `spec_stats` payload in `_compute_spec_stats()` (`tools/task_efficiency/dashboard/builder.py`):
  - `features` & `constraints` top-level dicts gain `"e2e_covered": int` and `"e2e_implicit": int`.
  - Each `documents` entry gains `"e2e_features": dict[str, int] | None` (`covered`, `implicit`, `skipped`, `partial_uncovered`) and `"e2e_constraints": dict[str, int] | None` (`covered`, `implicit`, `skipped`, `uncovered`); `None` when the document's context has no `e2e_coverage.yaml`.
- **Interface & API Changes:**
  - Extend `_compute_spec_stats(*, specs_root: Path = SPECS_ROOT, usecases_root: Path = Path("docs/product/usecases")) -> dict[str, Any]` with keyword-only `usecases_root` parameter (defaulting to `Path("docs/product/usecases")`) for isolated `tmp_path` unit testing.
  - Reuse `compute_e2e_coverage(context=domain, specs_dir=specs_root, usecases_dir=usecases_root, tests_dir=...)` from `tools/ase_compliance/governance/spec/e2e_coverage.py`.
- **Design Decisions & Patterns:**
  - Single-pass context aggregation: compute `E2ECoverageReport` once per domain that has `e2e_coverage.yaml` and index `report.summaries` by `summary.spec_doc` (`O(1)` lookup per spec document).
  - Pure CSS stacked bar segments (`renderE2EBar(e2e)`) mirroring `renderSpecBar(item)` in `templates.py`, with dedicated CSS classes for `e2e-covered` (green), `e2e-implicit` (blue/teal), `e2e-skipped` (muted gray), and `e2e-uncovered` (amber/yellow), plus `.e2e-none` muted badge for `"No E2E manifest"`.
- **Declarative Overrides & Behavior Suppression:** Not applicable (read-only reporting pipeline).
- **Target Files & Work Packages:**
  - [x] **WP1: Dashboard E2E Stats Aggregation & HTML Template Rendering**
    - Source: `tools/task_efficiency/dashboard/builder.py`, `tools/task_efficiency/dashboard/templates.py`
    - Tests: `tests/tools/task_efficiency/test_dashboard_spec_stats.py`
    - Gate: `poetry run pytest tests/tools/task_efficiency/test_dashboard_spec_stats.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Regenerate Dashboard Report & Full QA Gate**
    - Artifact: `docs/engineering/reports/task_efficiency_dashboard.html` (via `poetry run python -m tools.task_efficiency.dashboard`)
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_efficiency/dashboard/builder.py` | Source | 206 | +35 | Keep (stays ~241 LOC, green zone) |
  | `tools/task_efficiency/dashboard/templates.py` | Source | 542 | +45 | Keep (advisory zone ~587 LOC; HTML/JS/CSS template stays cohesive and well below 800 LOC ceiling) |
  | `tests/tools/task_efficiency/test_dashboard_spec_stats.py` | Test | 77 | +70 | Keep (stays ~147 LOC, green zone) |
- **ADR Reference:** None (extends existing dashboard reporting without introducing new architectural patterns).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Task Efficiency Dashboard**
  - [MODIFY] [builder.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/builder.py)
  - [MODIFY] [templates.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/templates.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_dashboard_spec_stats.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_dashboard_spec_stats.py)

### 3. Execution Log / Notes
- **WP1:** Implemented `_collect_e2e_summaries()` and `usecases_root`/`e2e_tests_root` parameters in `_compute_spec_stats()`, added `E2E Distribution F`/`C` columns and `renderE2EBar()` in `templates.py`, and verified with 3/3 passing tests in `test_dashboard_spec_stats.py` + passing `run_qa.py --preflight`.
- **WP2:** Regenerated `docs/engineering/reports/task_efficiency_dashboard.html` via `poetry run python -m tools.task_efficiency.dashboard`.
- **Independent Subagent Audit (`research` / `ca9f7186-6622-4613-b5c8-d08483a2cbb0`):** `AUDIT VERDICT: PASS` — verified multi-context E2E aggregation, missing-manifest placeholder, 4-segment bars, KPI subtexts, keyword-only signatures, Pyright (0 errors), and targeted pytest (3/3 passed).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/task_efficiency/test_dashboard_spec_stats.py -v` -> 3 passed
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` -> All 14 checks passed

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (78.58s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.35s)
  [PASS]  Ruff Lint Check (Framework) (0.38s)
  [PASS]  Pyright Type Check (Framework) (45.45s)
  [PASS]  ASE Static Compliance Check (39.73s)
  [PASS]  Pytest Functional (Framework) (65.92s)
  [PASS]  Pytest E2E (Scene Designer) (9.95s)
  [PASS]  Pytest Tools (38.59s)
  [PASS]  Pytest Repository Scripts (21.40s)
  [PASS]  Pytest Agent Skills (54.23s)
  [PASS]  Ruff Format Check (Demo Game) (0.28s)
  [PASS]  Ruff Lint Check (Demo Game) (0.30s)
  [PASS]  Pyright Type Check (Demo Game) (9.03s)
  [PASS]  Pytest Functional (Demo Game) (20.42s)
  [PASS]  Pytest Compliance (Demo Game) (15.75s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 70 agent steps
- **Phases (Tools & Turns):** Prep: 44 tools (6 user turns) | Impl: 68 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 22 calls (before first code edit) | Prep Orient: 44 calls
- **Total Tool Invocations:** 112
- **Top Tools:** `read_file`: 31 (27.7%), `edit_file`: 31 (27.7%), `run_command`: 26 (23.2%), `update_focus`: 13 (11.6%), `update_steps`: 6 (5.4%)
- **Code Churn:** +395 / -218 lines (Net: +177, Total: 613 across 5 files)
- **Read-to-Write Ratio:** 3.70 | **AST-to-View Ratio:** 0.03 | **Targeted Inspection Ratio:** 0.06

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `templates.py` (5 views): `c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/templates.py`
  - `e2e_coverage.py` (4 views): `c:/ieu/projects/pointAndClick/tools/ase_compliance/governance/spec/e2e_coverage.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'templates.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'e2e_coverage.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (22 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Verify exact dataclass attribute names (e.g., `E2ECoverageReport.summary_by_spec`) and synthetic spec fixture requirements (`| Hash |` column) before writing integration glue or tests; audited `lessons_learned.md` with no new recurring friction patterns.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-283-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

