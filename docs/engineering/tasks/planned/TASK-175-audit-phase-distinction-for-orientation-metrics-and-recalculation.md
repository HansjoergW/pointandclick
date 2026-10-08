---
id: TASK-175
title: audit-phase-distinction-for-orientation-metrics-and-recalculation
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Differentiate between preparation (PRD/REQ/Task Planning/Review) and implementation orientation calls in task efficiency audits, and recalculate metrics for major tasks."
tags: [task, harness_optimization, efficiency, audit, metrics, task-analysis, dashboard]
---

# TASK-175: Audit Phase Distinction for Orientation Metrics and Historic Recalculation

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [docs/engineering/guidelines/workflow/task_workflow_guideline.md](../../guidelines/workflow/task_workflow_guideline.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-TSK-001`, `LL-IMP-004`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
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
Currently, the efficiency audit script (`analyze_task_efficiency.py` / `log_parser.py`) calculates `orientation_tool_calls_before_first_edit` by counting all exploratory tool calls from the very first step of the session transcript until the first file write/replace call.
In end-to-end sessions where PRD creation, Requirements authoring, Task specification, and interactive Review take place in the same session before coding begins (e.g. TASK-171), all research and doc writing calls are lumped together as "orientation overhead" (yielding an artificially inflated count like 37 calls).

The goal of this task is to:
1. **Differentiate Phases in Audit Metrics:** Split or refine the orientation metric into:
   - `preparation_tool_calls`: Tool calls during PRD/REQ/Task creation, review, and scoping (prior to implementation start).
   - `implementation_orientation_calls`: Exploratory tool calls performed *after* the implementation phase commences (e.g., transition to `implement-task` or after the task document is marked `READY_TO_IMPLEMENT` / `IN_PROGRESS`) until the first source/test code modification.
2. **Phase Boundary Detection:** Detect phase transitions using transcript cues (e.g. skill triggers such as `implement-task`, user commands approving implementation, or git branch creation/task state updates).
3. **Recalculate Historic Tasks:** Re-run the analysis for all major archived tasks (`--sync-table --force` and dashboard generation) to produce clean, realistic, comparable orientation numbers across all completed tasks.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Data Model Extension):** `TaskEfficiencyReport` in `models.py` distinguishes between `preparation_tool_calls` (planning/scoping) and `implementation_orientation_calls` (orientation before first source/test edit).
- [ ] **AC2 (Transcript Phase Boundary Detection):** `TranscriptAnalyzer` in `log_parser.py` parses transcript steps and detects when the task shifts from preparation/review into implementation:
  - Detection triggers: invocation of `implement-task`, user prompting to begin implementation, editing the task status to `IN_PROGRESS`, or the first source edit under `src/` / `tests/`.
  - Distinguishes document creation (`docs/product/`, `docs/engineering/tasks/`) during preparation from source implementation (`src/`, `tests/`).
- [ ] **AC3 (Table & Formatter Synchronization):**
  - `table_manager.py` renders the refined orientation breakdown (`Prep: X | Impl: Y`).
  - `retrospective_formatter.py` and `formatters.py` reflect the segmented metrics.
- [ ] **AC4 (Dashboard Visual Update):** `generate_efficiency_dashboard.py` displays the segmented orientation metrics in the dashboard charts and tables without regressions.
- [ ] **AC5 (Historical Recalculation):** Execute audit synchronization across all archived tasks (`--sync-table --force` and `--dashboard`) so all archived tasks in `task_efficiency_index.json` and `task_efficiency_table.md` are accurately updated.
- [ ] **AC6 (Verification & Guidelines):** Unit and regression tests pass; `poetry run python run_qa.py` passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Data Model & Parser Phase Detection**
    - Source:
      - `.agents/skills/analyze-task-efficiency/scripts/models.py`
      - `.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
    - Tests: `tests/functional/tools/test_log_parser_phase_detection.py` (or existing efficiency test files)
    - Design:
      - Add `preparation_tool_calls: int = 0` and `implementation_orientation_calls: int = 0` to `TaskEfficiencyReport`.
      - In `TranscriptAnalyzer`, track the current session phase: `PLANNING` vs `IMPLEMENTATION`.
      - Detect first source/test edit (`is_source_or_test_file(path)`): edits to `docs/` during planning do not end implementation orientation. Implementation orientation counts exploratory calls between implementation phase start and first source/test edit.
  - **WP2: Report Formatters, Table Manager & Dashboard**
    - Source:
      - `.agents/skills/analyze-task-efficiency/scripts/formatters.py`
      - `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py`
      - `.agents/skills/analyze-task-efficiency/scripts/table_manager.py`
      - `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`
    - Tests: `tests/functional/tools/test_efficiency_formatters.py`
  - **WP3: Full Recalculation & Quality Gate**
    - Run: `poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table --force`
    - Run: `poetry run python .agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: analyze-task-efficiency models & parser**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/models.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
- [ ] **Component: analyze-task-efficiency formatters & dashboard**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/formatters.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/table_manager.py`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/generate_efficiency_dashboard.py`

#### Test Code Changes
- [ ] **Unit & Functional Tests**
  - [NEW/MODIFY] `tests/functional/tools/test_log_parser_phases.py`

### 3. Execution Log / Notes
*(To be populated during task execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets framework threshold (>90%).

### 3. Test & Verification Output
```bash
# Output from run_qa.py will be placed here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-175-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] Commit completed task markdown file and zipped logs.
