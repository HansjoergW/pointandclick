---
id: TASK-267
title: Stage-Aware Governance Rules in ASE Compliance
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-267: Evaluate and unify lifecycle-stage governance checks (task_governance, spec_governance) as stage-aware rules within ase_compliance."
tags: [task, harness_optimization, ase_compliance, task_governance, spec_governance]
---

# TASK-267: Stage-Aware Governance Rules in ASE Compliance

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Task: [TASK-266-type-specific-task-workflows-and-compliance-gates.md](./TASK-266-type-specific-task-workflows-and-compliance-gates.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `0d60c7a0-cd83-46cd-a9c7-1e33503409eb`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-267-thoughts.md](../../../scratch/TASK-267-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-267-preparation-logs.zip](./TASK-267-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-267-logs.zip](./TASK-267-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-267-retro-logs.zip](./TASK-267-retro-logs.zip) (Optional)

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
Evaluate and unify lifecycle-stage governance checks (`tools/task_governance/` and `tools/spec_governance/`) into `ase_compliance` so that compliance rules can declare and be executed by development lifecycle stage (e.g., `draft`, `review/ready`, `qa`, `archive`) through one unified compliance engine and CLI.

### 2. Functional & Technical Acceptance Criteria
- [ ] [To be elaborated during task review]

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** Workflow Gap — unifying `tools/task_governance/` and `tools/spec_governance/` into stage-aware `ase_compliance` rules.
- **Affected Skills / Scripts / Rules:** `tools/ase_compliance/`, `tools/task_governance/`, `tools/spec_governance/`.

- **Data Model Changes:** [To be elaborated during task review]
- **Interface & API Changes:** [To be elaborated during task review]
- **Design Decisions & Patterns:** [To be elaborated during task review — consider stage tags/hooks on `ase_compliance` rules so `review-task`, `run_qa.py`, `finalize-task`, and `finalize-spec-session` invoke the same engine with `--stage <stage>`.]
- **Target Files & Work Packages:**
  - **WP1:** [To be elaborated during task review]
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | [To be populated during review] | - | - | - | - |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename]

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Compliance Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py]

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Modified skill, rule, or governance script verified via test or dry-run

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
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
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-267-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
