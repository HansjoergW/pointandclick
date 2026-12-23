---
id: TASK-288
title: Make Worktree Setup and Efficiency DB Safe for Parallel Agent Sessions
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-288: Make Worktree Setup and Efficiency DB Safe for Parallel Agent Sessions."
tags: [task, harness_optimization]
---

# TASK-288: Make Worktree Setup and Efficiency DB Safe for Parallel Agent Sessions

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Related Archived Task: [TASK-286](../archive/TASK-286-specify-framework-platform-services-and-cli.md)
  - Efficiency DB & Table Manager: [tools/task_efficiency/table.py](../../../../tools/task_efficiency/table.py), [tools/task_efficiency/db.py](../../../../tools/task_efficiency/db.py)
  - Finalization Script: [finalize_task.py](../../../../.agents/skills/finalize-task/scripts/finalize_task.py)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`code.md`, `tests.md`, `harness/`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `48c44076-3f83-4a4b-a808-0eabce5079ba`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-288-thoughts.md](../../../scratch/TASK-288-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-288-preparation-logs.zip](./TASK-288-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-288-logs.zip](./TASK-288-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-288-retro-logs.zip](./TASK-288-retro-logs.zip) (Optional)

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
Make git worktree bootstrapping, QA execution, and task finalization fast, deterministic, and concurrency-safe when running parallel agent sessions across multiple git worktrees:
1. **Worktree-Safe Efficiency Metrics & Disposable SQLite Cache (`tools/task_efficiency/`):** Decouple analytical persistence from `build/task_efficiency.db` by storing committed, merge-conflict-free per-task JSON metric snapshots under `docs/engineering/reports/task_efficiency/TASK-XXX.json` (one-time export from existing SQLite data, then written incrementally on task finalization or `--force`). Downgrade worktree-local `build/task_efficiency.db` to a pure, disposable SQLite query cache that hydrates in bulk (single transaction) from `docs/engineering/reports/task_efficiency/*.json` in ~0.2–1.5s, eliminating both the 10+ minute full historical `sync_all()` git backfill in fresh worktrees and cross-worktree SQLite WAL contention/corruption.
2. **Worktree Virtualenv Setup on Windows:** Solve `poetry install` Windows `MAX_PATH` failures (on `pyside6-essentials` inside long worktree paths) and `pyrightconfig.json` `.venv` resolution for both root `.venv` and `demo_game/.venv` cleanly (e.g., automated directory-junction bootstrap or short-path shared venv).
3. **Worktree-Aware `finalize_task.py`:** Detect git worktree contexts automatically so finalization handles `--no-merge` cleanly (avoiding `git checkout main` failures when `main` is checked out in the primary worktree) and remains safe under parallel worktree finalizations.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Per-Task Metric Snapshots (`docs/engineering/reports/task_efficiency/TASK-XXX.json`):** Each analyzed task persists a deterministic, git-tracked JSON snapshot containing all 4 relational entities (`task`, `tool_usage`, `file_inspections`, `codebase_snapshot`).
- [ ] **One-Time Migration Export:** All existing tasks in `build/task_efficiency.db` are exported cleanly to `docs/engineering/reports/task_efficiency/TASK-XXX.json` without re-parsing historical archives.
- [ ] **Fast Disposable SQLite Hydration:** When `build/task_efficiency.db` is missing or behind in a fresh worktree/clone, `TableManager` / `EfficiencyDatabase` hydrates missing tasks from `docs/engineering/reports/task_efficiency/*.json` inside a single SQLite transaction without running `TranscriptAnalyzer` or historical `git` LOC commands; archive parsing only executes for tasks lacking a snapshot or when `--force` is explicitly passed.
- [ ] **Zero Parallel Worktree Contention:** Each worktree uses its own local `build/task_efficiency.db` and writes only its own `TASK-XXX.json` snapshot, guaranteeing zero SQLite WAL locking conflicts and zero JSON merge conflicts across parallel worktrees.
- [ ] *(TBD during review)* Worktree virtualenv setup on Windows (root `.venv` + `demo_game/.venv` `MAX_PATH` and Pyright resolution).
- [ ] *(TBD during review)* Worktree-aware `finalize_task.py` handling (`--no-merge` / primary worktree `main` checkout protection).

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** Parallel git worktree friction observed during `TASK-286` (full historical `TableManager.sync_all()` backfill in fresh worktree, SQLite WAL copy corruption, Windows `MAX_PATH` `poetry install` failure on `pyside6-essentials`, and `finalize_task.py` worktree `main` checkout conflict).
- **Affected Skills / Scripts / Rules:** `tools/task_efficiency/db.py`, `tools/task_efficiency/table.py`, `.agents/skills/finalize-task/scripts/finalize_task.py`, `.agents/skills/init-session/SKILL.md`, and worktree bootstrap scripts/tooling.

- **Data Model Changes:**
  - New committed per-task JSON snapshot artifact under `docs/engineering/reports/task_efficiency/TASK-XXX.json` capturing the full relational payload (`task` fields, `tool_usage`, `file_inspections`, `codebase_snapshot`) for each archived task.
  - `build/task_efficiency.db` remains gitignored with the exact same 4-table SQLite schema (`tasks`, `tool_usage`, `file_inspections`, `codebase_snapshots`) serving purely as a disposable local query/aggregation cache.
- **Interface & API Changes:** [TBD during review: snapshot serializer module, bulk-hydrate API on `EfficiencyDatabase`, CLI export/hydrate flags, worktree bootstrap & `finalize_task.py` worktree detection]
- **Design Decisions & Patterns:**
  - **Per-Task JSON Snapshots + Disposable SQLite Cache (Decided):** Avoids the monolithic `task_efficiency_index.json` merge-conflict/query issues solved in `TASK-166` by keeping SQLite for all indexed analytical queries (`--query-hotspots`, `--query-tools`, dashboard, markdown table) while moving durable per-task persistence to independent, git-tracked `docs/engineering/reports/task_efficiency/TASK-XXX.json` files.
  - **Directory Placement (Decided):** Placed under `docs/engineering/reports/task_efficiency/` alongside `task_efficiency_table.md` and `task_efficiency_dashboard.html` so `docs/engineering/tasks/archive/` remains focused solely on task markdown documents and raw conversation log zips.
  - **Single-Transaction Bulk Hydration (Decided):** Hydrating `build/task_efficiency.db` from `docs/engineering/reports/task_efficiency/*.json` wraps all inserts in a single SQLite transaction to avoid per-file commit overhead.
- **Declarative Overrides & Behavior Suppression:** [If suppressing/altering standard engine behaviors (e.g. audio, cutscenes, scene transitions), explicitly specify declarative override mechanisms (e.g. config flags, coordinator options) upfront instead of relying on runtime monkey-patching or event mutation]
- **Target Files & Work Packages:**
  - *WP Heuristic:* If touching multiple architectural layers or >2 modules, decompose into sequential Work Packages (`DOC-TSK-003`):
    - *BUG_FIX Rule (DOC-TSK-005):* For tasks where `task_type: BUG_FIX`, **WP1 must be dedicated to authoring/updating tests that reproduce the reported bug(s)** (Unit test preferred, followed by Integration or E2E).
    - [ ] **WP1: [Subsystem / Component Name / Bug Reproduction & Regression Tests]**
      - Source: `src/pacframework/...` (or None for bug reproduction WP1)
      - Tests: `tests/functional/unit/...` (unit test preferred, or integration / E2E)
      - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
    - [ ] **WP2: [Integration / Facade / View / Bug Fix Implementation]**
      - Source: `src/pacframework/...`
      - Tests: `tests/functional/...`
      - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
    - **WP3: [Compliance & Full Quality Gate]**
      - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  <!--
  Mandatory line count check for all targeted source AND test files.
  Tiered thresholds: <= 500 lines (green zone), 500-800 lines (advisory zone), > 800 lines (hard ceiling).
  Proactive decomposition: If any target file is >= 500 LOC or new additions will push it > 600-700 LOC,
  evaluate cohesion and decompose into dedicated submodules or split test scenario files upfront.
  -->
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/...` | Source | ... | ... | Keep / Split |
  | `tests/...` | Test | ... | ... | Keep / Split |
- **ADR Reference:** [Link to ADR if a complex/wide-reaching architecture change is introduced]

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** [Description & Command] -> `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Modified skill, rule, or governance script verified via test or dry-run
- [ ] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- None

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-288-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

