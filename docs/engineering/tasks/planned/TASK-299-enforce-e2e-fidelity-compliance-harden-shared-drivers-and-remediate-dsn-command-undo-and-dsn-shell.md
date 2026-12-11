---
id: TASK-299
title: Enforce E2E Fidelity Compliance, Harden Shared Drivers, and Remediate DSN-COMMAND-UNDO and DSN-SHELL
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-299: Enforce E2E Fidelity Compliance, Harden Shared Drivers, and Remediate DSN-COMMAND-UNDO and DSN-SHELL."
tags: [task, harness_optimization]
---

# TASK-299: Enforce E2E Fidelity Compliance, Harden Shared Drivers, and Remediate DSN-COMMAND-UNDO and DSN-SHELL

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Target Specifications: [DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md), [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
  - Coverage SSOT: [dsn/e2e_coverage.yaml](../../../product/usecases/dsn/e2e_coverage.yaml), [fw/e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)
  - Predecessor Reference: [TASK-297](../archive/TASK-297-tighten-cutscene-editor-spec-and-complete-ui-driven-e2e-coverage-uc-dsn-015.md)
  - Active Guidelines: [tests.md](../../guidelines/tests.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md), [designer.md](../../guidelines/designer.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `080bd158-bef1-40b9-9542-89e8b7b4a868`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-299-thoughts.md](../../../scratch/TASK-299-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-299-preparation-logs.zip](./TASK-299-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-299-logs.zip](./TASK-299-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-299-retro-logs.zip](./TASK-299-retro-logs.zip) (Optional)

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
Eliminate systemic E2E test bypasses uncovered by the cross-project E2E fidelity audit (only ~28% of 337 claimed constraints are genuinely verified end-to-end) by establishing automated E2E fidelity compliance checks, hardening the shared Designer and Framework E2E test drivers, and remediating `DSN-COMMAND-UNDO` (0/8 verified) and `DSN-SHELL` (7/12 verified) as the proof-of-concept.

### 2. Functional & Technical Acceptance Criteria
- [ ] E2E fidelity anti-bypass rules are codified in `docs/engineering/guidelines/tests.md` and `.agents/skills/implement-e2e-test/SKILL.md`.
- [ ] Automated AST compliance checks in `tests/compliance/` detect forbidden bypasses in `tests/functional/e2e/` (`ctx.push_command`, `undo_stack.undo/redo`, private `._*` calls on production objects, direct `eventFilter()`, direct `story.choose_choice_index()`), backed by a temporary per-file allowlist burned down by `TASK-300`, `TASK-301`, and `TASK-302`.
- [ ] Shared E2E drivers in `tests/functional/e2e/pacdesigner/support/` (`shell_driver.py`, `hierarchy_driver.py`, `canvas_driver.py`, `inspector_driver.py`, `preview_driver.py`) and `tests/functional/e2e/pacframework/support/` (`ui_driver.py`, `gameplay_driver.py`, `platform_driver.py`, `bootstrap_driver.py`) drive live Qt widgets/events and real runtime loops instead of bypassing them.
- [ ] `DSN-COMMAND-UNDO` (8/8) and `DSN-SHELL` (12/12) pass full UI-driven E2E verification (live toolbar/menu `QAction`s, `qtbot.keyClick` / `QApplication.sendEvent` undo forwarding, real mouse drags, full menu/pane/toolbar zone assertions).
- [ ] Full `poetry run python run_qa.py` passes with zero regressions.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
To be elaborated and frozen during task review (review-task).
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** Cross-project E2E fidelity audit (`LL-IMP-028` systemic recurrence across 19 specs).
- **Affected Skills / Scripts / Rules:** `docs/engineering/guidelines/tests.md`, `.agents/skills/implement-e2e-test/SKILL.md`, `tests/compliance/`, `tests/functional/e2e/pacdesigner/support/`, `tests/functional/e2e/pacframework/support/`.

- **Data Model Changes:** None.
- **Interface & API Changes:** Refactor E2E driver helper signatures/implementations to use UI/runtime triggers (details to be frozen during review).
- **Design Decisions & Patterns:** Temporary compliance allowlist enables immediate strict enforcement on new/remediated E2E suites while `TASK-300`..`TASK-302` burn down legacy violations.
- **Declarative Overrides & Behavior Suppression:** N/A (test harness & compliance only).
- **Target Files & Work Packages:**
  - [ ] **WP1: E2E Fidelity Guideline Rules & AST Compliance Check (with Allowlist)**
    - Source: `docs/engineering/guidelines/tests.md`, `.agents/skills/implement-e2e-test/SKILL.md`
    - Tests: `tests/compliance/` (new E2E fidelity AST compliance rule)
    - Gate: Targeted compliance pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Harden Shared Designer & Framework E2E Drivers**
    - Tests: `tests/functional/e2e/pacdesigner/support/*.py`, `tests/functional/e2e/pacframework/support/*.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Remediate `DSN-COMMAND-UNDO` & `DSN-SHELL` UI-Driven E2E Suites**
    - Tests: `tests/functional/e2e/pacdesigner/test_e2e_command_undo_and_forwarding.py`, `tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py`, `tests/functional/e2e/pacdesigner/test_e2e_shell_menus_and_toolbar.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: Compliance & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` -> final atomic commit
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-299-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

