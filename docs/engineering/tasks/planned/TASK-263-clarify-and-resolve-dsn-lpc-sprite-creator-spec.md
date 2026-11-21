---
id: TASK-263
title: Clarify and Resolve DSN-LPC-SPRITE-CREATOR Spec
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-263: Audit, clarify, and resolve all 5 DRAFT features in DSN-LPC-SPRITE-CREATOR.md against existing src/pacdesigner/sprite_creator/ implementation and tests."
tags: [task, feature_implementation, pacdesigner, lpc_sprite_creator, specs]
---

# TASK-263: Clarify and Resolve DSN-LPC-SPRITE-CREATOR Spec

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs: [DSN-LPC-SPRITE-CREATOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d948c3da-0c06-4337-a8f5-964bcfa9f09f`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-263-thoughts.md](../../../scratch/TASK-263-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-263-preparation-logs.zip](./TASK-263-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-263-logs.zip](./TASK-263-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-263-retro-logs.zip](./TASK-263-retro-logs.zip) (Optional)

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
Audit, clarify, and resolve all 5 `DRAFT` features in `DSN-LPC-SPRITE-CREATOR.md` against the existing `src/pacdesigner/sprite_creator/` implementation and test suite, implementing any missing functionality/tests and promoting verified items to `IMPLEMENTED` / `Tested: true`.

#### Open `DRAFT` Features in `DSN-LPC-SPRITE-CREATOR.md`
- `F-DSN-LPC-SPRITE-CREATOR-001` — PacDesigner Entry Points & Definition Loading (`Status: DRAFT`, `Tested: false`)
- `F-DSN-LPC-SPRITE-CREATOR-002` — 4-Column Layer, Sub-Layer & Asset Selection UI (`Status: DRAFT`, `Tested: false`)
- `F-DSN-LPC-SPRITE-CREATOR-003` — Body-Type & Animation-Mode Filtering (`Status: DRAFT`, `Tested: false`)
- `F-DSN-LPC-SPRITE-CREATOR-004` — Live Animation Preview (`Status: DRAFT`, `Tested: false`)
- `F-DSN-LPC-SPRITE-CREATOR-005` — Spritesheet & Manifest Export (`Status: DRAFT`, `Tested: false`)

### 2. Functional & Technical Acceptance Criteria
- [ ] Criterion 1: All 5 `DRAFT` features and their constraints in `DSN-LPC-SPRITE-CREATOR.md` are audited against `src/pacdesigner/sprite_creator/` and `tests/`.
- [ ] Criterion 2: Any missing implementation or test coverage is completed, and obsolete/unneeded constraints are clarified or removed.
- [ ] Criterion 3: `DSN-LPC-SPRITE-CREATOR.md` and its verified features/constraints are promoted to `ACTIVE` / `IMPLEMENTED` / `Tested: true`.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Data Model Changes:** [TBD during elaboration]
- **Interface & API Changes:** [TBD during elaboration]
- **Design Decisions & Patterns:** [TBD during elaboration]
- **Declarative Overrides & Behavior Suppression:** None
- **Target Files & Work Packages:**
  - [TBD during elaboration]
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | [TBD] | Source | ... | ... | Keep / Split |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-263-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
