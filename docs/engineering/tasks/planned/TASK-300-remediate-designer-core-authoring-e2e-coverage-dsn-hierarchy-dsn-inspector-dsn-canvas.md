---
id: TASK-300
title: Remediate Designer Core Authoring E2E Coverage (DSN-HIERARCHY, DSN-INSPECTOR, DSN-CANVAS)
type: task
status: planned
task_type: GENERAL
description: "Task TASK-300: Remediate Designer Core Authoring E2E Coverage (DSN-HIERARCHY, DSN-INSPECTOR, DSN-CANVAS)."
tags: [task, general]
---

# TASK-300: Remediate Designer Core Authoring E2E Coverage (DSN-HIERARCHY, DSN-INSPECTOR, DSN-CANVAS)

## metadata
- **Status:** PLANNED
- **Task Type:** GENERAL
- **References:** 
  - Prerequisite Task: [TASK-299](./TASK-299-enforce-e2e-fidelity-compliance-harden-shared-drivers-and-remediate-dsn-command-undo-and-dsn-shell.md)
  - Target Specifications: [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md)
  - Coverage SSOT: [dsn/e2e_coverage.yaml](../../../product/usecases/dsn/e2e_coverage.yaml)
  - Active Guidelines: [tests.md](../../guidelines/tests.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md), [designer.md](../../guidelines/designer.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `080bd158-bef1-40b9-9542-89e8b7b4a868`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-300-thoughts.md](../../../scratch/TASK-300-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-300-preparation-logs.zip](./TASK-300-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-300-logs.zip](./TASK-300-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-300-retro-logs.zip](./TASK-300-retro-logs.zip) (Optional)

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
Close the E2E fidelity gap across the three core Scene Designer authoring specifications — `DSN-HIERARCHY` (currently 5/28 genuinely verified), `DSN-INSPECTOR` (11/43), and `DSN-CANVAS` (18/100) — replacing private handler bypasses, standalone widget instantiations, and vacuous `assert not img.isNull()` assertions with genuine UI-driven PySide6 interactions and meaningful state/projection assertions.

### 2. Functional & Technical Acceptance Criteria
- [ ] **`DSN-HIERARCHY` (28/28):** All hierarchy creation, deletion, parallax layer, visibility column, selection isolation, and Undo/Redo constraints are driven via live `QMenu` actions, real tree clicks, and Inspector edits with concrete tree title/count/visibility assertions.
- [ ] **`DSN-INSPECTOR` (43/43):** All component attach/detach (`+ Add Component` / Remove), Patrol/Ellipse movement forms, Drawbox spinners, Hotspot polygon detail, Environment/Player/Entrances editors, `:obstacle`/`:audio` scroll-focus, and Inspector Browse -> Scoped Picker flows are driven via live Qt controls.
- [ ] **`DSN-CANVAS` (100/100):** Replace `assert not img.isNull()` rubber-stamps in `UC-DSN-013` with real projection/element/rendering assertions; add genuine mouse drags for hotspot body/resize handles, ellipse altitude/`radius_y`/anchor handles, walk-to pin Shift+multi-select/drag/nudge, and zoom-invariant handle hit-testing.
- [ ] All affected E2E test files are removed from the `TASK-299` E2E fidelity compliance allowlist, and `poetry run python run_qa.py` passes.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
To be elaborated and frozen during task review (review-task), including exact Module Size Pre-Flight Check LOC counts and file splitting for large canvas/inspector suites.
-->
- **Data Model Changes:** None (tests only, unless genuine UI-wiring defects are uncovered per `LL-IMP-028`).
- **Interface & API Changes:** None planned.
- **Design Decisions & Patterns:** Split large E2E suites where needed to stay within `CDE-TST-011` (<500 LOC green zone); use hardened `DesignerAppDriver` helpers from `TASK-299`.
- **Declarative Overrides & Behavior Suppression:** N/A.
- **Target Files & Work Packages:**
  - [ ] **WP1: Remediate `DSN-HIERARCHY` E2E Coverage**
    - Tests: `tests/functional/e2e/pacdesigner/test_e2e_hierarchy_lifecycle_and_parallax.py`, `tests/functional/e2e/pacdesigner/test_e2e_pane_and_hierarchy_visibility.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP2: Remediate `DSN-INSPECTOR` E2E Coverage**
    - Tests: `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py`, `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`, `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP3: Remediate `DSN-CANVAS` E2E Coverage**
    - Tests: `tests/functional/e2e/pacdesigner/test_e2e_canvas_viewport_and_guides.py`, `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py`, `tests/functional/e2e/pacdesigner/test_e2e_editor_pane_manipulation.py`, `tests/functional/e2e/pacdesigner/test_e2e_movement_editing.py`
    - Gate: Targeted E2E pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: Compliance Allowlist Burn-Down & Full Quality Gate**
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-300-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

