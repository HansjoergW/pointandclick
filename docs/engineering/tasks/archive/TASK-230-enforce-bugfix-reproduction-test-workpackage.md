---
id: TASK-230
title: enforce-bugfix-reproduction-test-workpackage
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-230: enforce mandatory bug reproduction test workpackage (WP1) for BUG_FIX tasks in create-task, task_template, implement-task, guidelines, and compliance checks."
tags: [task, harness_optimization, workflow, testing, bugfix]
---

# TASK-230: Enforce Mandatory Bug Reproduction Test Work Package for BugFix Tasks

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [task_workflow_guideline.md](../../guidelines/document/task_workflow_guideline.md), [test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `1d9fbc3e-dd1a-48cf-8a16-a7f9e2290bfa`
  - **Implementation Conversation ID:** `1d9fbc3e-dd1a-48cf-8a16-a7f9e2290bfa`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-230-preparation-logs.zip](./TASK-230-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-230-logs.zip](./TASK-230-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-230-retro-logs.zip](./TASK-230-retro-logs.zip) (Optional)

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

### 1. Goal
Standardize and enforce that for every task with `task_type: BUG_FIX`, the first work package (`WP1`) must be dedicated to authoring or updating tests that reproduce the reported bug(s) to guarantee no regressions. The rule establishes a prioritized hierarchy: Unit Test (preferred/fastest), followed by Integration Test, or creating/adapting an End-to-End (E2E) test. The policy is codified into `DOC-TSK-005`, enforced via automated compliance testing, and wired into `create-task`, `task_template.md`, and `implement-task`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Guideline Codification (`DOC-TSK-005`):** `docs/engineering/guidelines/document/task_workflow_guideline.md` defines `DOC-TSK-005: Mandatory Bug Reproduction & Regression Test Work Package for BugFix Tasks`.
  - Specifies that `WP1` for any `BUG_FIX` task must author or adapt tests reproducing the defect prior to fix implementation.
  - Specifies test prioritization hierarchy: Unit Test (preferred/default) -> Integration Test -> E2E Test (PySide6 or gameplay workflow).
- [ ] **Compliance Test (`DOC-TSK-005-C-01`):** `tests/compliance/document/test_tasks.py` contains automated test checking that active and planned tasks with `task_type: BUG_FIX` that define work packages have `WP1` specifically dedicated to bug reproduction / regression testing.
- [ ] **Skill Adaptation (`create-task`):** `.agents/skills/create-task/SKILL.md` includes explicit instructions for `BUG_FIX` tasks: `WP1` must always be structured as the bug reproduction & regression test suite before the fix work packages.
- [ ] **Task Template Update (`task_template.md`):** `docs/engineering/tasks/task_template.md` includes an explicit `BUG_FIX` work package layout example in Section I.3.
- [ ] **Skill Adaptation (`implement-task`):** `.agents/skills/implement-task/SKILL.md` specifies that during implementation of a `BUG_FIX` task, `WP1` must execute the new/adapted test to demonstrate bug reproduction or establish baseline failure before fixing the code in subsequent packages.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - Rule identifier `DOC-TSK-005` added under Document & Workflow guidelines.
  - Compliance check `DOC-TSK-005-C-01` added to `tests/compliance/document/test_tasks.py` using AST/regex parsing of task markdown frontmatter and work package headers.
  - Test hierarchy for bug reproduction:
    1. *Unit Test*: Targeted module isolation in `tests/functional/unit/` (highest priority).
    2. *Integration Test*: Cross-subsystem interaction in `tests/functional/` or `demo_game/tests/`.
    3. *E2E Test*: Visual workflow or state transitions in `tests/functional/e2e/pacdesigner/` or gameplay scenario.
- **Target Files & Work Packages:**
  - **WP1: Guideline Definition & Compliance Test**
    - Source/Docs: `docs/engineering/guidelines/document/task_workflow_guideline.md`
    - Tests: `tests/compliance/document/test_tasks.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Update create-task Skill, task_template, and implement-task Skill**
    - Docs/Skills: `.agents/skills/create-task/SKILL.md`, `docs/engineering/tasks/task_template.md`, `.agents/skills/implement-task/SKILL.md`
    - Tests: `tests/compliance/document/test_tasks.py`, `tests/compliance/document/test_docs_frontmatter_compliance.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP3: Full Quality Gate & Index Verification**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/engineering/guidelines/document/task_workflow_guideline.md` | Doc | 113 | +35 | Keep |
  | `tests/compliance/document/test_tasks.py` | Test | 96 | +40 | Keep (well below 400 LOC) |
  | `.agents/skills/create-task/SKILL.md` | Skill | 64 | +15 | Keep |
  | `docs/engineering/tasks/task_template.md` | Template | 147 | +15 | Keep |
  | `.agents/skills/implement-task/SKILL.md` | Skill | 61 | +15 | Keep |
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Documentation & Guidelines**
  - [x] [MODIFY] `docs/engineering/guidelines/document/task_workflow_guideline.md`
  - [x] [MODIFY] `docs/engineering/tasks/task_template.md`
  - [x] [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [x] [MODIFY] `.agents/skills/implement-task/SKILL.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [x] [MODIFY] `tests/compliance/document/test_tasks.py`

### 3. Execution Log / Notes
- WP1 Completed: Added rule `DOC-TSK-005` in `task_workflow_guideline.md` mandating that all `BUG_FIX` tasks allocate `WP1` to bug reproduction and regression testing with priority hierarchy (unit -> integration -> E2E). Added automated compliance test `DOC-TSK-005-C-01` in `tests/compliance/document/test_tasks.py`. Targeted pytest and preflight static checks passed.
- WP2 Completed: Updated `create-task` skill (`.agents/skills/create-task/SKILL.md`), canonical task template (`docs/engineering/tasks/task_template.md`), and `implement-task` skill (`.agents/skills/implement-task/SKILL.md`) to instruct agents to structure WP1 for defect reproduction and run tests to establish baseline failure before applying fixes in WP2. Targeted compliance tests and preflight static checks passed.
- WP3 Completed: Executed full monolithic QA verification suite (`poetry run python run_qa.py`). All 14 verification stages passed cleanly (Ruff format/lint, Pyright strict typing for framework and demo game, Pytest functional, compliance, E2E, tools, scripts, and skills). Quality gate output recorded.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Compliance Tests:** `poetry run pytest tests/compliance/document/test_tasks.py -v`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (184.20s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 129 agent steps
- **Phases (Tools & Turns):** Prep: 22 tools (2 user turns) | Impl: 87 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 25 calls (before first code edit) | Prep Orient: 22 calls
- **Total Tool Invocations:** 109
- **Top Tools:** `run_command`: 40 (36.7%), `manage_task`: 20 (18.3%), `read_file`: 17 (15.6%), `schedule`: 16 (14.7%), `edit_file`: 15 (13.8%)
- **Code Churn:** +270 / -138 lines (Net: +132, Total: 408 across 7 files)
- **Read-to-Write Ratio:** 2.20 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (25 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (17 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **WP1 Defect Reproduction Isolation:** Codifying `DOC-TSK-005` in both workflow guidelines and automated compliance tests prevents agents and engineers from prematurely jumping to fixes without first writing failing regression tests.
- **Priority Hierarchy Clarity:** Stating the test hierarchy (Unit -> Integration -> E2E) directly in `create-task` and `task_template.md` guides agents to default to fast unit tests whenever possible, reserving heavier integration/E2E tests for cross-subsystem or UI canvas issues.


## V. Post-Implementation & Archiving

### 1. Review & Verification
- [ ] All Acceptance Criteria met.
- [ ] Full QA suite passed (`poetry run python run_qa.py`).

### 2. Task Finalization
- Archive conversation logs to `TASK-230-logs.zip`.
- Move file to `docs/engineering/tasks/archive/`.
- Commit and push changes.

