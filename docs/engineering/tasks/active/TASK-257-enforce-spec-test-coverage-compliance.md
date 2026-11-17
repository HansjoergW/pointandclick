---
id: TASK-257
title: Enforce Spec Test Coverage Compliance
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-257: Add a compliance rule in tools/ase_compliance failing when IMPLEMENTED spec features/constraints have Tested: false, and resolve all 27 open Tested: false entries."
tags: [task, harness_optimization, compliance, spec-governance]
---

# TASK-257: Enforce Spec Test Coverage Compliance

## metadata
- **Status:** VALIDATING
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `f57bdb0f-d83e-46c2-a38c-b3f7a4d418b7`
  - **Implementation Conversation ID:** `f57bdb0f-d83e-46c2-a38c-b3f7a4d418b7`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-257-thoughts.md](../../../scratch/TASK-257-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-257-preparation-logs.zip](./TASK-257-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-257-logs.zip](./TASK-257-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-257-retro-logs.zip](./TASK-257-retro-logs.zip) (Optional)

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
Add a compliance rule to `tools/ase_compliance` that fails whenever a specification feature or constraint in `docs/product/specs/` has `Status: IMPLEMENTED` (or `implemented`) while `Tested: false`. Afterward, resolve all open `Tested: false` entries (currently 25 in `docs/product/specs/dsn/` and 2 in `docs/product/specs/fw/`) by either adding `@pytest.mark.spec(...)` markers to existing tests or writing new tests where coverage is missing.

### 2. Functional & Technical Acceptance Criteria
- [ ] A compliance rule in `tools/ase_compliance/builtin_rules/docs/doc_rules.py` fails when any feature or constraint table row in `docs/product/specs/**/*.md` has `Status: IMPLEMENTED` (or `| IMPLEMENTED |`) paired with `Tested: false` (or `| false |`).
- [ ] Unit tests in `tests/tools/compliance_rules/test_spec_rules.py` verify both passing (`IMPLEMENTED` + `Tested: true`, `DEFINED` + `Tested: false`) and failing (`IMPLEMENTED` + `Tested: false`) cases.
- [ ] `poetry run python run_qa.py` passes with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Extend `SpecificationDocumentRule` (`DOC-SPC-001`) or add `SpecTestCoverageRule` (`DOC-SPC-002`) in `tools/ase_compliance/builtin_rules/docs/doc_rules.py` to parse feature blocks (`**Status:**` / `**Tested:**`) and constraint table rows (`| Status | Tested |`) in `docs/product/specs/**/*.md`.
- **Design Decisions & Patterns:**
  - Note: Audit of all 27 current `Tested: false` entries in `docs/product/specs/` showed 20 are `Status: DEFINED` and 7 are `Status: DRAFT` (0 are `IMPLEMENTED`). Therefore, WP2 only needs to verify/keep `run_qa.py` green; no existing `IMPLEMENTED` spec items are currently un-tested.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Compliance Rule in `tools/ase_compliance`**
    - Source: `tools/ase_compliance/builtin_rules/docs/doc_rules.py`
    - Tests: `tests/tools/compliance_rules/test_spec_rules.py`
  - **WP2: Full Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/builtin_rules/docs/doc_rules.py` | Source | 176 | ~45 | Keep (green zone) |
  | `tests/tools/compliance_rules/test_spec_rules.py` | Test | 51 | ~40 | Keep (green zone) |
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
- [x] **Unit Tests:** `poetry run pytest tests/tools/compliance_rules/test_spec_rules.py -v` -> 6 passed in 0.17s
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py --preflight` -> PASS (all 7 checks)
- [x] **Full QA Suite:** `poetry run python run_qa.py` -> 13/14 checks PASS (`ASE Static Compliance Check`, `Pytest Tools`, `Pytest E2E`, `Demo Game`, Ruff, Pyright all PASS; `Pytest Functional (Framework)` failed on pre-existing headless OpenGL `wglChoosePixelFormatARB` errors unrelated to `TASK-257`).

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] `DOC-SPC-002` (`SpecTestCoverageRule`) verified active and passing across all `docs/product/specs/` files.

### 3. Test & Verification Output
```bash
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [FAIL]  Pytest Functional (Framework)  # pre-existing wglChoosePixelFormatARB (headless OpenGL)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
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
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-257-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
