---
id: TASK-260
title: Add Spec Document Statistics to Task Efficiency Dashboard
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-260: Display Spec Document statistics (Spec Docs count, Features count, Constraints count, and status/tested breakdowns) at the top of the Task Efficiency Dashboard."
tags: [task, harness_optimization, dashboard, spec_governance]
---

# TASK-260: Add Spec Document Statistics to Task Efficiency Dashboard

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3bcabd68-0911-4746-a5ce-661f127063bb`
  - **Implementation Conversation ID:** `3bcabd68-0911-4746-a5ce-661f127063bb`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-260-thoughts.md](../../../scratch/TASK-260-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-260-preparation-logs.zip](./TASK-260-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-260-logs.zip](./TASK-260-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-260-retro-logs.zip](./TASK-260-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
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
Add a Spec Document statistics summary section at the top of the Task Efficiency Dashboard (`tools/task_efficiency/dashboard/` -> `docs/engineering/reports/task_efficiency_dashboard.html`), displaying:
- Total number of Spec Docs
- Total number of Features
- Total number of Constraints
- Features breakdown by status/verification: Draft/Planned (or Defined), Implemented, Tested
- Constraints breakdown by status/verification: Draft/Planned (or Defined), Implemented, Tested

### 2. Functional & Technical Acceptance Criteria
- [ ] `tools/task_efficiency/dashboard/builder.py` computes Spec Document statistics live from `docs/product/specs/` via `tools.spec_governance.parser.collect_specs()`.
- [ ] The generated `docs/engineering/reports/task_efficiency_dashboard.html` displays a **"Specification Coverage"** KPI row at the top, above the existing Task Efficiency KPI cards, with:
  - **Spec Docs**: total count of spec documents.
  - **Features**: total count + inline breakdown pills for `Draft/Planned` (`DRAFT`, `PLANNED`, `DEFINED`), `Implemented` (`IMPLEMENTED`), and `Tested` (`Tested: true`, counted independently).
  - **Constraints**: total count + inline breakdown pills for `Draft/Planned` (`DRAFT`, `PLANNED`, `DEFINED`), `Implemented` (`IMPLEMENTED`), and `Tested` (`Tested: true`, counted independently).
- [x] Unit tests verify the spec statistics aggregation and dashboard HTML rendering.
- [x] `poetry run python run_qa.py` passes with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (computed live from `collect_specs()`).
- **Interface & API Changes:** Add `_compute_spec_stats()` helper in `tools/task_efficiency/dashboard/builder.py` and inject `SPEC_STATS_JSON` / rendered HTML KPI row into `tools/task_efficiency/dashboard/templates.py`.
- **Design Decisions & Patterns:**
  - Reuse `tools.spec_governance.parser.collect_specs()` as the single source of truth for parsing spec documents, features, and constraints.
  - `Draft/Planned` groups `DRAFT`, `PLANNED`, and `DEFINED` statuses; `Implemented` counts `IMPLEMENTED`; `Tested` independently counts items with `tested=True`.
- **Target Files & Work Packages:**
  - **WP1: Spec Stats Aggregation & Dashboard Template**
    - Source: `tools/task_efficiency/dashboard/builder.py`, `tools/task_efficiency/dashboard/templates.py`
    - Tests: `tests/functional/unit/tools/task_efficiency/dashboard/test_spec_stats.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Dashboard Regeneration & Full QA Gate**
    - Regenerate `docs/engineering/reports/task_efficiency_dashboard.html`
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_efficiency/dashboard/builder.py` | Source | 103 | +35 | Keep (Green Zone) |
  | `tools/task_efficiency/dashboard/templates.py` | Source | 423 | +40 | Keep (Green Zone) |
  | `tests/functional/unit/tools/task_efficiency/dashboard/test_spec_stats.py` | Test | 0 (New) | +80 | Keep (Green Zone) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Task Efficiency Dashboard**
  - [MODIFY] [builder.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/builder.py) — Added `_compute_spec_stats()` and included `spec_stats` in `json_payload`.
  - [MODIFY] [templates.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/dashboard/templates.py) — Added Specification Coverage KPI row (`kpi-spec-docs`, `kpi-spec-features`, `kpi-spec-constraints`) above the existing KPI grid.
  - [REGENERATE] [task_efficiency_dashboard.html](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_dashboard.html)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_spec_stats.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/tools/task_efficiency/dashboard/test_spec_stats.py) — 2 unit tests verifying spec stats aggregation and HTML KPI rendering.

### 3. Execution Log / Notes
- None

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/tools/task_efficiency/dashboard/test_spec_stats.py -v` -> 2 passed
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` -> All 14 checks passed (152.43s)

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 12 user turns / 51 agent steps
- **Phases (Tools & Turns):** Prep: 27 tools (7 user turns) | Impl: 50 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 27 calls
- **Total Tool Invocations:** 77
- **Top Tools:** `run_command`: 36 (46.8%), `edit_file`: 19 (24.7%), `read_file`: 16 (20.8%), `call_mcp_tool`: 4 (5.2%), `write_file`: 2 (2.6%)
- **Code Churn:** +247 / -67 lines (Net: +180, Total: 314 across 5 files)
- **Read-to-Write Ratio:** 3.70 | **AST-to-View Ratio:** 0.25 | **Targeted Inspection Ratio:** 0.31

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (16 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-260-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
