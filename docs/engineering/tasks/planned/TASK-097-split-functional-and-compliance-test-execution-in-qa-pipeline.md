---
id: TASK-097
title: Split Functional and Compliance Test Execution in QA Pipeline and Convert Coverage Check to Compliance Test
type: task
status: ready_to_implement
task_type: REFACTORING
description: Separate functional test execution (with coverage calculation) and compliance test execution, converting the coverage threshold evaluation into a formal compliance test and streamlining run_qa.py into a pure test runner.
tags: [task, qa, compliance, functional-tests, coverage, pipeline]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-097: Split Functional and Compliance Test Execution in QA Pipeline and Convert Coverage Check to Compliance Test

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
  - **Design & Thought Log:** [TASK-097-thoughts.md](../../../scratch/TASK-097-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-097-logs.zip](./TASK-097-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple functional test execution from compliance test execution across both the framework and demo game. Functional tests execute first and generate the code coverage report (`coverage.json`). Next, compliance tests execute, including a new dedicated compliance test that verifies code coverage thresholds against `coverage.json`. This turns `run_qa.py` into a lightweight orchestrator that sequences tool checks without hosting bespoke evaluation logic.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Coverage Compliance Test:**
  - Implement `tests/compliance/code/test_coverage_compliance.py` decorated with `@pytest.mark.compliance("CDE-TST-005-C-01")`.
  - The test loads `coverage.json` and asserts:
    - Overall coverage exceeds 90.0%.
    - Every non-empty module in `src/` reaches at least 80.0% statement coverage.
- [ ] **Decoupled Test Execution in `run_qa.py`:**
  - Framework QA executes:
    1. Ruff Format Check (`ruff format --check src/ tests/`)
    2. Ruff Lint Check (`ruff check src/ tests/`)
    3. Pyright Type Check (`pyright src/`)
    4. Pytest Functional (`pytest tests/functional/ -v --tb=short`)
    5. Pytest Compliance (`pytest tests/compliance/ -v --tb=short`)
  - Demo Game QA executes:
    1. Ruff Format Check (`ruff format --check demo_game/src/ demo_game/tests/`)
    2. Ruff Lint Check (`ruff check demo_game/src/ demo_game/tests/`)
    3. Pytest Functional (`pytest demo_game/tests/test_main.py -v --tb=short` or functional test targets)
    4. Pytest Compliance (`pytest demo_game/tests/compliance/ -v --tb=short`)
  - Remove custom `check_coverage_thresholds` parsing logic from `run_qa.py`.
- [ ] **Guideline & Documentation Synchronization:**
  - Update `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-005-C-01`) reference to point to `tests/compliance/code/test_coverage_compliance.py::test_coverage_thresholds`.
  - Update `ASE_FRAMEWORK_BEST_PRACTICES.md` to document the best practice of splitting functional and compliance test execution and turning coverage checks into compliance tests.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Pytest Configuration (`pyproject.toml`):**
  - Ensure functional tests run with `--cov=src --cov-report=term-missing --cov-report=json:coverage.json`.
  - Compliance tests run after functional tests without overwriting or skipping coverage data needed for verification.
- **QA Runner Architecture:**
  - `run_qa.py` acts purely as an execution pipeline manager, aggregating subprocess return codes and outputting a clean summary table with the Agent Hand-Off Directive.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **QA Runner & Scripts**
  - [MODIFY] [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py)
- [ ] **Guidelines & Best Practices**
  - [MODIFY] [ASE_FRAMEWORK_BEST_PRACTICES.md](file:///c:/ieu/projects/pointAndClick/ASE_FRAMEWORK_BEST_PRACTICES.md)
  - [MODIFY] [docs/engineering/guidelines/code/test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md)

#### Test Code Changes
- [ ] **Compliance Tests**
  - [NEW] [test_coverage_compliance.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_coverage_compliance.py)

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Full QA Suite:** `poetry run python run_qa.py`
- [ ] **Functional Tests Only:** `poetry run pytest tests/functional/`
- [ ] **Compliance Tests Only:** `poetry run pytest tests/compliance/`

### 2. Compliance Check
- [ ] Layer boundaries and test structure guidelines respected.
- [ ] Test coverage meets threshold requirements (>90% total, >=80% per module).

### 3. Test & Verification Output
```bash
# Output from successful run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-097-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
