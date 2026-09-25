---
id: TASK-130
title: Enforce Bi-Directional Unit Test Mirroring Across Source Tree
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Enforce bi-directional unit test mirroring and complete missing dedicated unit test modules across pacframework core and presentation packages.
tags: [task, compliance, testing, unit-tests, mirrored-structure, test-coverage]
conversation_id: "35fc1a0d-7d1b-4cb2-9b24-a7dee886bb4e"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-130: Enforce Bi-Directional Unit Test Mirroring Across Source Tree

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `35fc1a0d-7d1b-4cb2-9b24-a7dee886bb4e`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-130-logs.zip](./TASK-130-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish strict bi-directional unit test mirroring in the codebase compliance rules: every non-entrypoint Python source module under `src/pacframework/` must have a corresponding dedicated unit test file under `tests/functional/unit/` (e.g. `src/.../foo.py` -> `tests/functional/unit/.../test_foo.py`). Audit the codebase, update test structure guidelines, implement the automated compliance check, and add missing dedicated unit tests (including `test_astar.py` and `test_visibility_graph.py`).

### 2. Functional & Technical Acceptance Criteria
- [ ] Compliance rule `CDE-TST-001` in `docs/engineering/guidelines/code/test_structure_guideline.md` is updated to require bi-directional mirroring (every source module has a unit test, and every unit test mirrors a source module).
- [ ] Automated compliance check in `tests/compliance/code/test_test_structure.py` validates that all source modules under `src/` have a corresponding unit test module (with clearly defined exemptions, e.g. `__init__.py` or root CLI entrypoints if covered elsewhere).
- [ ] Dedicated unit tests are created for all newly decomposed or unmirrored modules (specifically `test_astar.py` and `test_visibility_graph.py`).
- [ ] Test index is synchronized and passes all verification gates (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Compliance Rule Evolution:**
  - Update `CDE-TST-001` checklist with a new check ID (e.g. `CDE-TST-001-C-02: Verify every source module in src/ has a matching test_<module>.py under tests/functional/unit/`).
- **Target Files & Work Packages:**
  - **WP1: Guideline & Compliance Check Update**
    - Update `docs/engineering/guidelines/code/test_structure_guideline.md`.
    - Implement `test_source_modules_have_mirrored_unit_tests()` in `tests/compliance/code/test_test_structure.py`.
  - **WP2: Navigation Unit Tests**
    - Implement `tests/functional/unit/pacframework/core/navigation/test_astar.py`.
    - Implement `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py`.
  - **WP3: Full Source Tree Gap Audit & Implementation**
    - Audit any other unmirrored source modules across `src/pacframework/` and add matching unit tests.
  - **WP4: QA Gate & Index Synchronization**
    - Run index synchronizers (`update_code_index.py`, `update_test_index.py`).
    - Run `poetry run python run_qa.py` to ensure 100% compliance.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Documentation & Guidelines**
  - [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md`

#### Test Code Changes
- [ ] **Unit & Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_test_structure.py`
  - [NEW] `tests/functional/unit/pacframework/core/navigation/test_astar.py`
  - [NEW] `tests/functional/unit/pacframework/core/navigation/test_visibility_graph.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/`
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_test_structure.py`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Bi-directional mirroring verified across all source modules.

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-130-logs.zip`.
- [ ] Update metadata and archive task file.
