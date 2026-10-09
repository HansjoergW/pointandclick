---
id: TASK-175
title: audit-phase-distinction-for-orientation-metrics-and-recalculation
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Differentiate between preparation (PRD/REQ/Task Planning/Review) and implementation orientation calls in task efficiency audits, and recalculate metrics for major tasks."
tags: [task, harness_optimization, efficiency, audit, metrics, task-analysis, dashboard]
---

# TASK-175: Audit Phase Distinction for Orientation Metrics and Historic Recalculation

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [docs/engineering/guidelines/workflow/task_workflow_guideline.md](../../guidelines/workflow/task_workflow_guideline.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-TSK-001`, `LL-IMP-004`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0162b273-5448-4bc4-b62a-a23acf8f3dd8`
  - **Design & Thought Log:** [TASK-175-thoughts.md](../../../scratch/TASK-175-thoughts.md)
  - **Execution Logs Archive:** [TASK-175-logs.zip](./TASK-175-logs.zip)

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
Currently, the efficiency audit suite (`analyze_task_efficiency.py` / `log_parser.py`) calculates `orientation_tool_calls_before_first_edit` by counting all exploratory tool calls from the very first step of the session transcript until the first file write/replace call.
Furthermore, separate preparation log archives (`TASK-*-preparation-logs.zip`) are completely ignored by `table_manager.py`, while in single-session tasks where PRD authoring, requirements definition, task planning, and interactive review take place before coding (e.g. TASK-171), all preliminary exploratory and drafting calls are lumped into a single "orientation overhead" metric (yielding an artificially inflated count like 37 calls).

Across the repository history, tasks exist in three distinct conversation configurations:
1. **Split Planning:** Task creation in `*-preparation-logs.zip`; Task Review and Implementation in main `*-logs.zip`.
2. **Split Review/Implementation:** Task creation and Review in `*-preparation-logs.zip`; only Implementation in main `*-logs.zip`.
3. **All-in-One:** Entire lifecycle (creation, review, implementation, QA) in a single main `*-logs.zip`.

The goal of this task is to:
1. **Multi-Archive Ingestion:** Automatically detect and ingest companion preparation log archives (`*-preparation-logs.zip` including grouped archives like `TASK-115_117_118-preparation-logs.zip`) alongside the main execution archive to reflect full end-to-end task effort.
2. **Granular Phase & Orientation Metrics:** Clearly separate metrics into **Preparation** (creation, review, docs drafting) and **Implementation** (execution from "Go" until completion):
   - `prep_tool_calls` & `prep_user_turns`: Total tool calls and user turns during the preparation phase.
   - `impl_tool_calls` & `impl_user_turns`: Total tool calls and user turns during the implementation phase.
   - `prep_orientation_calls`: Exploratory tool calls during preparation prior to freezing the task.
   - `impl_orientation_calls`: Exploratory tool calls performed *after* the implementation phase commences (after "Go" / transition to `implement-task`) until the first source/test code modification (`src/`, `tests/`, `demo_game/`).
   - `has_separate_prep_log`: Boolean indicator whether a distinct preparation log archive was ingested.
3. **Robust Phase Boundary Detection:** Accurately detect the transition from Preparation to Implementation in both split and all-in-one transcripts via deterministic cues:
   - Skill triggers (`/implement-task` or viewing `implement-task/SKILL.md`).
   - User command cues approving implementation (e.g. "go", "start implementation", "implementiere", "los").
   - Task status transitions (editing status to `IN_PROGRESS` or moving to `docs/engineering/tasks/active/`).
   - First edit to source or test files (`src/**`, `tests/**`, `demo_game/**`). Edits to markdown under `docs/` do not terminate implementation orientation.
4. **Dashboard & Formatters Integration:**
   - Update `table_manager.py` and `task_efficiency_table.md` to display the segmented breakdown (`Prep Calls | Impl Orient | Impl Calls`).
   - Update `generate_efficiency_dashboard.py` summary cards (e.g. "Avg Implementation Orientation", "Avg Preparation Calls") and stacked bar/timeline visualisations.
   - Update `retrospective_formatter.py` and CLI output formatters.
5. **Historical Recalculation:** Re-run the analysis across all archived tasks (`--sync-table --force` and `--dashboard`) to produce clean, realistic, comparable orientation and preparation numbers across the entire project history.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Multi-Archive Awareness):** `TranscriptAnalyzer` / `table_manager.py` detects companion preparation archives (`TASK-{id}-preparation-logs.zip` and multi-task archives like `TASK-115_117_118-preparation-logs.zip`) and chains/merges their transcript metrics seamlessly.
- [x] **AC2 (Data Model Extension):** `TaskEfficiencyReport` in `models.py` includes:
  - `prep_tool_calls: int = 0`
  - `impl_tool_calls: int = 0`
  - `prep_user_turns: int = 0`
  - `impl_user_turns: int = 0`
  - `prep_orientation_calls: int = 0`
  - `impl_orientation_calls: int = 0`
  - `prep_failed_commands_count: int = 0`
  - `impl_failed_commands_count: int = 0`
  - `prep_failed_edits_count: int = 0`
  - `impl_failed_edits_count: int = 0`
  - `has_separate_prep_log: bool = False`
  - Maintains `orientation_tool_calls_before_first_edit`, `failed_commands_count`, and `failed_edits_count` as cumulative totals.
- [x] **AC3 (Transcript Phase Boundary Detection):** `TranscriptAnalyzer` in `log_parser.py` accurately detects when a session moves from preparation/review into implementation:
  - Detection triggers: invocation of `implement-task`, user prompting to begin implementation, editing the task status to `IN_PROGRESS`, or the first source/test edit under `src/` / `tests/` / `demo_game/`.
  - Distinguishes document creation (`docs/product/`, `docs/engineering/tasks/`) during preparation from source implementation.
  - Correctly handles all 3 configuration cases (split planning, split review+impl, all-in-one).
- [x] **AC4 (Table & Formatter Synchronization):**
  - `table_manager.py` renders the refined orientation breakdown (`Prep: X | Impl: Y`) and distinguishes split-log tasks.
  - `retrospective_formatter.py` and `formatters.py` reflect the segmented metrics.
- [x] **AC5 (Dashboard Visual Update):** `generate_efficiency_dashboard.py` displays:
  - Summary KPI cards for Average Preparation Calls and Average Implementation Orientation.
  - Visual charts showing the Preparation vs. Implementation split across tasks.
  - Updated detailed task table with prep and implementation orientation columns.
- [x] **AC6 (Historical Recalculation):** Execute audit synchronization across all archived tasks (`--sync-table --force` and `--dashboard`) so all archived tasks in `task_efficiency_index.json`, `task_efficiency_table.md`, and the HTML dashboard are accurately updated.
- [x] **AC7 (Verification & Quality Gate):** Unit and regression tests pass; `poetry run python run_qa.py` passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Multi-Archive Ingestion, Data Model & Phase Detection**
    - Source:
      - `.agents/skills/analyze-task-efficiency/scripts/models.py`
      - `.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
    - Tests: `tests/skills/test_analyze_task_efficiency_phases.py`
    - Design:
      - In `models.py`, add `prep_tool_calls`, `impl_tool_calls`, `prep_user_turns`, `impl_user_turns`, `prep_orientation_calls`, `impl_orientation_calls`, `prep_failed_commands_count`, `impl_failed_commands_count`, `prep_failed_edits_count`, `impl_failed_edits_count`, `has_separate_prep_log`.
      - In `log_parser.py`:
        - Support passing optional `preparation_archive_path: Path | None`.
        - Add stateful phase tracking (`SessionPhase.PREPARATION` vs `SessionPhase.IMPLEMENTATION`).
        - Helper `is_source_or_test_file(path: str) -> bool` checking if path touches `src/`, `tests/`, or `demo_game/`.
        - Transition detection checking tool calls for `implement-task`, user message patterns, task file status edits, or first source file edit.
        - Segment failed commands and failed edits by current phase.
  - **WP2: Report Formatters, Table Manager & Dashboard**
    - Source:
      - `.agents/skills/analyze-task-efficiency/scripts/formatters.py`
      - `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py`
      - `.agents/skills/analyze-task-efficiency/scripts/table_manager.py`
      - `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`
    - Tests: `tests/skills/test_analyze_task_efficiency_formatters.py`
    - Design:
      - In `table_manager.py`, auto-resolve companion `*-preparation-logs.zip` (handling both exact task ID matches like `TASK-143-preparation-logs.zip` and compound matches like `TASK-115_117_118-preparation-logs.zip`).
      - Render columns in markdown table: `Prep Calls | Impl Orient | Impl Calls`.
      - In `generate_efficiency_dashboard.py`, compute and render separate prep vs. impl charts and updated metric cards.
  - **WP3: Full Recalculation & Quality Gate**
    - Run: `poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table --force`
    - Run: `poetry run python .agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: analyze-task-efficiency models & parser**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/models.py` (added phase fields for tools, user turns, orientation, failed commands, failed edits, and separate prep log flag)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/log_parser.py` (added companion preparation archive support, phase tracking, transition detection, and split failure counts)
- [x] **Component: analyze-task-efficiency formatters & dashboard**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/formatters.py` (formatted phase breakdown, orientation, and split failure metrics)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py` (formatted retrospective phase breakdown)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/table_manager.py` (companion archive resolution, updated table headers and row formatting)
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py` (added KPI cards for prep calls and impl orientation, updated Chart 5, and updated table headers)

#### Test Code Changes
- [x] **Unit & Functional Tests (Modularized <= 400 LOC)**
  - [NEW] `tests/skills/test_analyze_task_efficiency_phases.py`
  - [NEW] `tests/skills/test_analyze_task_efficiency_formatters.py`
  - [MODIFY] `tests/skills/test_table_manager.py`

### 3. Execution Log / Notes
- **WP1:** Implemented phase-aware data models, companion preparation archive ingestion in `TranscriptAnalyzer`, phase transition detection, and phase-segmented failed tool counters (`failed_commands` and `failed_edits`). Committed in `ead2c2c`.
- **WP2:** Implemented companion archive resolution in `TableManager`, phase breakdown rendering in single task and retrospective formatters, KPI cards and stacked charts in the HTML dashboard, and table columns (`Tools (Prep/Impl)` and `Impl Orient`). Committed in `95b1623`.
- **WP3:** Recalculated entire task history across 142 tasks using `analyze_task_efficiency.py --sync-table --force`, regenerated `task_efficiency_dashboard.html`, synchronized `test_index.json`, and ran the full QA suite.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets framework threshold (>90%).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (105.38s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 12 user turns / 459 agent steps
- **Phases (Tools & Turns):** Prep: 12 tools (2 user turns) | Impl: 415 tools (10 user turns)
- **Orientation Overhead:** Impl Orient: 97 calls (before first code edit) | Prep Orient: 12 calls
- **Total Tool Invocations:** 427
- **Top Tools:** `run_command`: 216 (50.6%), `view_file`: 123 (28.8%), `replace_file_content`: 41 (9.6%), `schedule`: 31 (7.3%), `manage_task`: 9 (2.1%)
- **Code Churn:** +1005 / -700 lines (Net: +305, Total: 1705 across 11 files)
- **Read-to-Write Ratio:** 3.30 | **AST-to-View Ratio:** 0.13 | **Targeted Inspection Ratio:** 0.13

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `log_parser.py` (23 views): `c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
  - `generate_efficiency_dashboard.py` (20 views): `c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`
  - `table_manager.py` (17 views): `c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/table_manager.py`
  - `test_analyze_task_efficiency_formatters.py` (9 views): `c:/ieu/projects/pointAndClick/tests/skills/test_analyze_task_efficiency_formatters.py`
  - `task_efficiency_dashboard.html` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_dashboard.html`
  - `TASK-175-audit-phase-distinction-for-orientation-metrics-and-recalculation.md` (7 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-175-audit-phase-distinction-for-orientation-metrics-and-recalculation.md`
  - `test_analyze_task_efficiency_phases.py` (6 views): `c:/ieu/projects/pointAndClick/tests/skills/test_analyze_task_efficiency_phases.py`
  - `formatters.py` (5 views): `c:/ieu/projects/pointAndClick/.agents/skills/analyze-task-efficiency/scripts/formatters.py`
  - `test_analyze_task_efficiency.py` (4 views): `c:/ieu/projects/pointAndClick/tests/skills/test_analyze_task_efficiency.py`
  - `test_table_manager.py` (4 views): `c:/ieu/projects/pointAndClick/tests/skills/test_table_manager.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (23x on 'log_parser.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (20x on 'generate_efficiency_dashboard.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (17x on 'table_manager.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'test_analyze_task_efficiency_formatters.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'task_efficiency_dashboard.html'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'TASK-175-audit-phase-distinction-for-orientation-metrics-and-recalculation.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'test_analyze_task_efficiency_phases.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'formatters.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_analyze_task_efficiency.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_table_manager.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (97 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (33 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (123 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Precision Phase Transition Cues:** Regex patterns detecting lifecycle or phase boundaries in conversation transcripts must be scoped strictly to structured `USER_INPUT` prompts or explicit mutating tool calls (`write_to_file`/`replace_file_content` targeting task documents or source code). Never match phase-trigger keywords against raw tool execution output (such as `view_file` responses), as reading onboarding skill guidelines or READMEs will inevitably cause premature transition false positives.


## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-175-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] Commit completed task markdown file and zipped logs.
