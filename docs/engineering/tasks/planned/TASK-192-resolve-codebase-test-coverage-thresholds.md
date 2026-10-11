---
id: TASK-192
title: resolve-codebase-test-coverage-thresholds
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-192: Resolve codebase test coverage thresholds and subpackage coverage scoping between pacframework and pacdesigner."
tags: [task, harness_optimization, test_coverage, compliance, pytest]
---

# TASK-192: Resolve Codebase Test Coverage Thresholds

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md), [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `bcc676d9-87f5-40d8-af0a-a03d682ad20d`
  - **Design & Thought Log:** [TASK-192-thoughts.md](../../../scratch/TASK-192-thoughts.md)
  - **Execution Logs Archive:** [TASK-192-logs.zip](./TASK-192-logs.zip)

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

### 1. Goal
Currently, the monolithic QA runner measures test coverage via `pytest --cov=src` across all packages in `src/`. When `pacdesigner` (~3,000 LOC of PySide6 GUI code) was introduced into `src/`, overall statement coverage fell to ~66.7%, causing compliance check `CDE-TST-005` in `test_coverage_compliance.py` to fail. The goal of this task is to define the coverage scoping architecture across subpackages (e.g. separating `pacframework` core coverage from `pacdesigner` UI coverage, configuring appropriate exclusions, or adding functional tests) so that the codebase deterministically satisfies quality gate coverage requirements.

### 2. Functional & Technical Acceptance Criteria
- [ ] Criterion 1: Define explicit coverage policies and thresholds for distinct packages under `src/` (`pacframework` vs. `pacdesigner`).
- [ ] Criterion 2: Ensure `run_qa.py` and `test_coverage_compliance.py` enforce the agreed-upon coverage rules without false-positive failures.
- [ ] Criterion 3: All compliance checks, including `CDE-TST-005`, pass cleanly during full QA verification (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Coverage configuration in `pyproject.toml`, `run_qa.py`, or `test_coverage_compliance.py`.
- **Design Decisions & Patterns:** To be detailed during the task review phase with user alignment (e.g., package-specific coverage reporting, separating framework coverage from UI designer coverage, or targeted test harness expansion).
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - *WP1: Coverage Analysis & Architecture Scoping Definition*
    - Target: `pyproject.toml`, `tests/compliance/test_coverage_compliance.py`
  - *WP2: Tooling & QA Pipeline Alignment*
    - Target: `src/tools/runqa/...`, `run_qa.py`
  - *WP3: Verification & Quality Gate*
    - Gate: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tests/compliance/test_coverage_compliance.py` | Test | ~100 | +20 | Keep |
  | `pyproject.toml` | Config | ~250 | +10 | Keep |
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Test Coverage Configuration**
  - [MODIFY] `pyproject.toml`

#### Test Code Changes (New & Modified Tests)
- [ ] **Compliance Tests**
  - [MODIFY] `tests/compliance/test_coverage_compliance.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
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

### 1. Quantitative Metrics
- **Turns & Steps:**
- **Tool Distribution:**
- **Code Churn:**

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:**
- **Inspection Loops:**

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-192-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
