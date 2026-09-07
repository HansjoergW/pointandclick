---
id: TASK-105
title: Enable Pyright Type Checking for Test Suite and Clean Test Type Annotations
type: task
status: planned
task_type: REFACTORING
description: Configure Pyright to check the entire test suite (tests/ and demo_game/tests/) alongside src/, add explicit type guards and mock signatures, and integrate test type checking into run_qa.py.
tags: [task, pyright, typechecking, tests, quality-gate, refactoring]
conversation_id: "d1fb8ef5-9be3-400c-82c5-17735d92dbda"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-105: Enable Pyright Type Checking for Test Suite and Clean Test Type Annotations

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `d1fb8ef5-9be3-400c-82c5-17735d92dbda`
  - **Design & Thought Log:** [TASK-105-thoughts.md](../../../scratch/TASK-105-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-105-logs.zip](./TASK-105-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Extend Pyright static type analysis in the QA pipeline to cover the entire test suite (`tests/` and `demo_game/tests/`). Fix all existing Pyright type violations in tests (optional member access without type guards, test helper import resolutions, mock return types) and update `run_qa.py` to check both framework source and tests under `standard` type checking mode.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Pyright Configuration:**
  - Configure `pyproject.toml` (and `demo_game/pyproject.toml` if applicable) so Pyright correctly resolves project roots and test paths without import resolution errors.
- [ ] **Test Suite Type Hygiene:**
  - Fix all 36+ type checking errors currently reported by `pyright tests/`:
    - Add explicit type assertions (`assert scene is not None`, `assert hotspot.walk_to_point is not None`) before accessing optional attributes in tests.
    - Fix test helper imports in `tests/helpers/pixel_assert.py` and `tests/resources/generator.py`.
    - Ensure test mock objects and monkeypatches provide typed attributes matching expected protocols.
- [ ] **QA Pipeline Integration:**
  - Update `run_qa.py` to run `pyright src/ tests/` (or whole workspace) as part of the `Pyright Type Check (Framework)`.
  - Ensure `poetry run pyright` passes with 0 errors across the entire codebase.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Type Guarding Pattern:** Tests asserting on optional attributes must use explicit `assert obj is not None` type-narrowing statements instead of raw ignores or `cast()`.
- **QA Gate Verification:** `run_qa.py` must enforce zero Pyright errors across `src/` and `tests/`.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-105-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
