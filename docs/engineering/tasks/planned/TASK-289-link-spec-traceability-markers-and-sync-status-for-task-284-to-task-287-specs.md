---
id: TASK-289
title: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs
type: task
status: planned
task_type: GENERAL
description: "Task TASK-289: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs."
tags: [task, general]
---

# TASK-289: Link Spec Traceability Markers and Sync Status for TASK-284 to TASK-287 Specs

## metadata
- **Status:** PLANNED
- **Task Type:** GENERAL
- **References:** 
  - Related Archived Tasks: [TASK-284](../archive/TASK-284-specify-framework-core-runtime-rendering-and-navigation.md), [TASK-285](../archive/TASK-285-specify-framework-gameplay-narrative-and-ui.md), [TASK-286](../archive/TASK-286-specify-framework-platform-services-and-cli.md), [TASK-287](../archive/TASK-287-specify-demo-game-framework-feature-showcase.md)
  - Specification Catalogs: [docs/product/specs/fw/README.md](../../../product/specs/fw/README.md), [docs/product/specs/game/README.md](../../../product/specs/game/README.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`spec.md`, `tests.md`, `code.md`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `48c44076-3f83-4a4b-a808-0eabce5079ba`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-289-thoughts.md](../../../scratch/TASK-289-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-289-preparation-logs.zip](./TASK-289-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-289-logs.zip](./TASK-289-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-289-retro-logs.zip](./TASK-289-retro-logs.zip) (Optional)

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
Link all 13 Framework (`fw/`) and Demo Game (`game/`) context specifications authored in `TASK-284` through `TASK-287` to their actual implementations and automated tests:
1. **Verify & Link Existing Tests:** Audit every Feature (`F-*`) and Constraint (`F-*-C-*`) across:
   - Batch 1 (`TASK-284`): `FW-ENGINE-BOOTSTRAP.md`, `FW-SCENE-RENDERING.md`, `FW-VIEWPORT-CAMERA.md`, `FW-NAVIGATION-MOVEMENT.md`
   - Batch 2 (`TASK-285`): `FW-INTERACTION-INVENTORY.md`, `FW-NARRATIVE-CUTSCENES.md`, `FW-UI-HUD.md`
   - Batch 3 (`TASK-286`): `FW-AUDIO.md`, `FW-SAVEGAME.md`, `FW-I18N.md`, `FW-CLI.md`
   - Demo Game (`TASK-287`): `GAME-WORLD-SHOWCASE.md`, `GAME-PLAYFLOW-SHOWCASE.md`
2. **Add Pytest Traceability Markers:** Decorate the verifying tests under `tests/` and `demo_game/tests/` with `@pytest.mark.feature("F-...", hash="...")` and `@pytest.mark.constraint("F-...-C-...", hash="...")` matching each specification item's exact 5-character SHA-256 hash. Where any genuine test coverage gap is uncovered, add focused regression tests (or note any unimplemented/untested constraint explicitly).
3. **Sync Spec Statuses & Overviews:** Transition verified Features and Constraints from `Status: DEFINED` / `Tested: false` to `Status: IMPLEMENTED` / `Tested: true`, regenerate `docs/product/specs/**/README.md` via `overview.py`, and verify `DOC-SPC-002` reports `0` drift alongside a full passing `run_qa.py`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Criterion 1 (e.g., "The CLI command `payment refund <id>` exists")
- [ ] Criterion 2 (e.g., "Invalid input raises a PaymentValidationError")
*Note: Focus purely on observable behavior and requirements, not on implementation details.*

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Data Model Changes:** [Entities, Database Schema changes, new tables/fields]
- **Interface & API Changes:** [CLI commands, class interfaces, public method signatures]
- **Design Decisions & Patterns:** [e.g., "Using Strategy Pattern for Gateway integration", "Adding new service to DI container"]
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-289-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

