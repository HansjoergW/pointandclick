---
name: create-task
description: Use this skill when you need to initialize a new task in the doc/engineering/tasks/planned/ directory. This skill ensures the task follows the standardized task_template.md with Section I (WHAT), Section II (HOW), and Section III (QA) plus log archiving metadata. Use this skill whenever a user mentions "create a task", "plan a task", or "start a work item".
---

# Create Task Skill

This skill automates the creation of tasks inside `doc/engineering/tasks/planned/` to ensure task-driven development compliance.

## Naming Convention
Task files must be named using the schema: `TASK-[ID]-[slug].md`, where `[ID]` is a sequential 3-digit number (e.g. `002`), and `[slug]` is a lowercase, hyphenated description (e.g. `refund-command`).

## Pre-Execution: Determine Next Task ID
Before creating the file, scan both `doc/engineering/tasks/planned/` and `doc/engineering/tasks/archive/` for existing `TASK-*` files. Determine the highest existing ID and increment by one.

## Fields to Populate on Creation
When creating a new task from the template below, fill in the following fields immediately (all task text, descriptions, and criteria must be written strictly in **English**):
- **Language Directive:** The planning dialogue with the user and the task content must be in **English**, regardless of whether the user prompts in German or English.
- **Status:** Set to `PLANNED`.
- **Task Type:** Set to the correct type based on the Work Item (`DOC-TSK-002`):
  - `FEATURE_IMPLEMENTATION`: New user-facing gameplay features, narrative systems, or engine capabilities.
  - `REFACTORING`: Structural enhancement of engine architecture and domain logic (EventBus, Coordinators, Submodules).
  - `BUG_FIX`: Correcting unintended defects or regressions.
  - `HARNESS_OPTIMIZATION`: Developer tooling, agent skills, prompt constitutions (`AGENTS.md`), compact QA tooling, or code/test/doc compliance rules designed for agent efficiency and anti-hallucination (even when broad `src/` sweeps are involved).
- **Requirement / Bug Report Reference:** Link to the relevant source document if available.
- **Active Guidelines:** Link to `doc/engineering/guidelines/` (must always be populated).
- **Conversation ID:** Insert the current session's Conversation ID.
- **Goal (Section I.1):** Fill in the goal based on the user's input or the Work Item.
- **Scope Evaluation & Work Packages (Section I.3 WP Heuristic):**
  - Evaluate the breadth of the planned task: If touching multiple architectural layers (e.g. `core` + `presentation` + `cli`) or creating/modifying more than 2–3 modules, structure Section I.3 with sequential Work Packages (`WP1`, `WP2`, `WP3`, ...).
  - Explicitly enumerate concrete target file paths for both source files and test files under each WP (e.g. `WP1: ... - Source: ... - Tests: ...`), consulting `docs/product/architecture/code_index.json` and `test_index.json`.
- **Mandatory Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  - Before finalizing Section I.3, check the existing line count of every file planned to be modified.
  - Hard compliance ceilings: 400 lines for source files under `src/` (`CDE-PYT-018`) and 400 lines for test files under `tests/` (`CDE-TST-011`).
  - **Proactive Decomposition Rule:** If any target module already reaches $\ge 200$ LOC, or the planned functionality introduces significant new logic/UI likely to push the file beyond $250$–$300$ LOC, the author **must** decompose the solution upfront into dedicated submodules (e.g., builders, sub-renderers, handlers, coordinators) across separate files within the Work Packages rather than expanding the existing module.
- **Consult Task Creation Lessons Learned:**
  - Check `docs/engineering/lessons_learned.md` Section 1 (*Task Creation & Scoping*, e.g. `LL-TSK-001`) to ensure common planning omissions are avoided.

Leave all other sections (HOW, QA, Archiving) as template placeholders.

## Task Template

````markdown
---
id: TASK-[ID]
title: [Title]
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION | BUG_FIX | REFACTORING | HARNESS_OPTIMIZATION
description: [Brief 1-2 sentence description of the task goal and purpose]
tags: [task, [slug-keywords]]
conversation_id: "[Insert Current Conversation ID here]"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-[ID]: [Title]

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION | BUG_FIX | REFACTORING | HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [Link to doc/product/requirements/...] (Optional, e.g., empty for pure refactorings)
  - Bug Report: [Link to bug description / issue] (Optional)
  - ADR (Architecture Decision Record): [Link to doc/engineering/adr/...] (Optional)
  - Active Guidelines: [Link to doc/engineering/guidelines/...] (Always linked, applies implicitly)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `[Insert Current Conversation ID here]`
  - **Design & Thought Log:** [TASK-[ID]-thoughts.md](../../../scratch/TASK-[ID]-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-[ID]-logs.zip](./TASK-[ID]-logs.zip) (Created during archiving)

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
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
[Brief description of the goal in 2-3 sentences. What is the problem, what is the solution?]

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
- **Interface & API Changes:** [CLI commands, class interfaces, public method signatures extracted via `code_index.json` or `inspect_ast.py`]
- **Design Decisions & Patterns:** [e.g., "Using Strategy Pattern for Gateway integration", "Adding new service to DI container"]
- **Target Files & Symbol Contracts (from `code_index.json` & `test_index.json`):**
  - *Module Size Pre-Flight Check:* Verify line counts of existing target files. Hard limits: 400 lines for source (`CDE-PYT-018`) and test (`CDE-TST-011`) modules. If any target file is $\ge 200$ LOC or likely to exceed $250$–$300$ LOC, decompose into submodules upfront!
  - *Symbol & Test Mapping:* Concrete class names, functions, target files, and test suites must be pre-mapped using `code_index.json`, `test_index.json`, or `inspect_ast.py` to prevent exploratory full-file reads during implementation.
  - *WP Heuristic:* If touching multiple architectural layers or >2 modules, decompose into sequential Work Packages:
    - **WP1: [Subsystem / Component Name]**
      - Source: `src/pacframework/...` (Symbols: `ClassA`, `function_b`)
      - Tests: `tests/functional/unit/...` (Suites mapped via `test_index.json`)
    - **WP2: [Integration / Facade / View]**
      - Source: `src/pacframework/...`
      - Tests: `tests/functional/...`
    - **WP3: [Compliance & Quality Gate]**
      - Verification: `poetry run python run_qa.py`
- **ADR Reference:** [Link to ADR if a complex/wide-reaching architecture change is introduced]

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.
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
- [ ] **Unit Tests:** [Description & Command] -> `pytest tests/unit/test_xyz.py`
- [ ] **Integration Tests:** [Description & Command] -> `pytest tests/integration/test_xyz.py`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (e.g., no direct DB access from the Interface Layer).
- [ ] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder to `TASK-[ID]-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
````
