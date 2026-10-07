---
id: TASK-166
title: SQLite Database Backend for Task Efficiency Index and Analytical Querying
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: Implement a fast, relational SQLite storage backend for task efficiency metrics, enabling sub-millisecond analytical queries and eliminating the 600KB+ JSON monolith.
tags: [task, sqlite, efficiency-index, analytics, harness-optimization, database]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-166: SQLite Database Backend for Task Efficiency Index and Analytical Querying

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-166-logs.zip](./TASK-166-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The task efficiency reporting system currently stores all metrics, tool breakdowns, and file inspection records across 160+ tasks in a single JSON file (`docs/engineering/reports/task_efficiency_index.json`). At over 640 KB and 18,000+ lines, this monolithic JSON structure is inefficient to query, consumes heavy memory when running analyses, and suffers from git merge conflicts.

The goal of this task is to introduce an indexed SQLite backend (`.agents/skills/analyze-task-efficiency/scripts/db_manager.py` writing to `build/task_efficiency.db` or `.cache/task_efficiency.db`) using Python's standard library `sqlite3`. The database will store relational tables (`tasks`, `tool_frequencies`, `file_inspections`, `codebase_sizes`), provide instant analytical queries (hotspot detection, tool distribution by task type, regressions), and seamlessly export the human-readable Markdown summary table (`task_efficiency_table.md`) without requiring the bloated JSON index.

### 2. Functional & Technical Acceptance Criteria
- [ ] Relational schema implemented using Python's standard `sqlite3`:
  - `tasks`: metadata, step counts, turn counts, ratios (read/write, effort/churn), orientation tool calls.
  - `tool_usage`: task_id, tool_name, call_count.
  - `file_inspections`: task_id, file_path, inspection_count.
  - `codebase_snapshots`: task_id, source_lines, test_lines, total_lines.
- [ ] Sub-millisecond indexed queries: Primary keys and indices on `task_id`, `task_type`, `file_path`, and `tool_name`.
- [ ] Incremental ingestion: Only parses new/modified `TASK-*-logs.zip` archives, updating SQLite records transactionally.
- [ ] CLI query commands added to `analyze_task_efficiency.py`:
  - E.g., `--query-hotspots` (top inspected files across tasks), `--query-tools` (aggregate tool usage by task type), `--summary`.
- [ ] Automatic sync and export of `docs/engineering/reports/task_efficiency_table.md` directly from SQLite.
- [ ] Database file path configured in non-tracked cache (`build/task_efficiency.db` or `.cache/`), with automatic bootstrap/rebuild capability from `docs/engineering/tasks/archive/`.
- [ ] All new code strictly conforms to $\le 400$ LOC (`CDE-PYT-018` / `CDE-TST-011`) and passes `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Database Engine & Schema:**
  - File: `.agents/skills/analyze-task-efficiency/scripts/db_manager.py` (or `tests/scripts/db_manager.py`).
  - Standard library `sqlite3` (no third-party ORM dependencies).
  - Pragmas: `PRAGMA journal_mode = WAL;`, `PRAGMA foreign_keys = ON;`.
- **Integration with Existing Pipeline:**
  - `TableManager` in `table_manager.py` delegates storage to `EfficiencyDatabase`.
  - Deprecate or replace `task_efficiency_index.json` in favor of fast SQLite querying, keeping `task_efficiency_table.md` as the committed markdown artifact.
  - `generate_efficiency_dashboard.py` reads data directly from the SQLite database.
- **Target Files & Symbol Contracts:**
  - *Module Size Pre-Flight Check:*
    - `table_manager.py`: Currently 362 LOC. Must decompose database logic into `db_manager.py` (~150 LOC) to avoid exceeding 400 LOC.
    - `db_manager.py` (NEW): ~180 LOC.
    - `test_db_manager.py` (NEW): ~120 LOC.
  - **WP1: SQLite Database Engine & Schema**
    - File: `.agents/skills/analyze-task-efficiency/scripts/db_manager.py`
    - Creates tables, indices, connection factory, and transaction contexts.
  - **WP2: Ingestion & Incremental Sync**
    - Update `table_manager.py` to ingest `TaskEfficiencyReport` models into SQLite.
    - Ensure idempotent upsert based on task_id.
  - **WP3: Analytical Query Interface & Markdown Export**
    - Implement analytical queries (hotspot aggregation, tool breakdown, ratio averages).
    - Render `task_efficiency_table.md` from SQL queries.
  - **WP4: Unit Tests & QA Gate**
    - Add tests in `tests/skills/test_analyze_task_efficiency_db.py`.
    - Run `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Script & Database Changes
- [ ] **Component: Task Efficiency Database Backend**
  - [NEW] `.agents/skills/analyze-task-efficiency/scripts/db_manager.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/table_manager.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`

#### Test Code Changes
- [ ] **Unit Tests**
  - [NEW] `tests/skills/test_analyze_task_efficiency_db.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/skills/test_analyze_task_efficiency_db.py`
- [ ] **Sync Verification:** `poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table`
- [ ] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All new files remain strictly $\le 400$ LOC.
- [ ] Zero third-party database dependencies introduced (pure `sqlite3`).

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-166-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
