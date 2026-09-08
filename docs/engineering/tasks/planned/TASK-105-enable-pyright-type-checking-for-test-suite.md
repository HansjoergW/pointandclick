---
id: TASK-105
title: Enable Pyright Type Checking for Test Suite and Clean Test Type Annotations
type: task
status: ready_to_implement
task_type: REFACTORING
description: Configure Pyright to check the entire test suite (tests/ and demo_game/tests/) alongside src/, introduce CDE-TST-009 guideline, add explicit type guards and mock signatures, and integrate test type checking into run_qa.py.
tags: [task, pyright, typechecking, tests, quality-gate, refactoring]
conversation_id: "2b3dc8a8-5903-48cd-87b1-d360430ece5c"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-105: Enable Pyright Type Checking for Test Suite and Clean Test Type Annotations

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `2b3dc8a8-5903-48cd-87b1-d360430ece5c`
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
Extend Pyright static type analysis in the QA pipeline to cover the entire test suite (`tests/` and `demo_game/tests/`). Introduce an engineering guideline rule (`CDE-TST-009`) mandating test assertion type-narrowing and typed test doubles. Furthermore, standardize `run_qa.py` to consistently execute all `demo_game` quality checks (Ruff format/lint, Pyright, and Pytest) isolated within `demo_game/` using its dedicated virtual environment (`demo_game/.venv` or `poetry run` in `cwd="demo_game"`), verifying true standalone decoupling.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Guideline Addition (`CDE-TST-009`):**
  - Define `CDE-TST-009: Test Suite Type Safety & Assertion Narrowing` in `docs/engineering/guidelines/code/test_structure_guideline.md`.
  - Mandate explicit type guards (`assert target is not None`) before accessing optional attributes in test assertions.
  - Mandate typed test doubles/fakes rather than dynamic untyped monkeypatching that masks type regressions.
  - Add compliance test in `tests/compliance/` if applicable or verify via automated Pyright check.
- [ ] **Pyright Configuration & Environment Decoupling:**
  - Configure Root `pyproject.toml` for `pacframework` tests (`tests/`).
  - Configure `demo_game/pyproject.toml` so `demo_game` runs Pyright cleanly within its own project context (`demo_game/tests/`).
- [ ] **Test Suite Type Hygiene:**
  - Fix all existing type checking errors reported by `pyright tests/`:
    - Add explicit type assertions (`assert scene is not None`, `assert hotspot.walk_to_point is not None`) before accessing optional attributes in tests.
    - Fix test helper imports in `tests/helpers/pixel_assert.py` and `tests/resources/generator.py`.
    - Ensure test mock objects and monkeypatches provide typed attributes matching expected protocols.
  - Ensure all tests under `demo_game/tests/` pass `pyright` with 0 errors in the `demo_game` context.
- [ ] **QA Pipeline Integration & Standalone Consistency (`run_qa.py`):**
  - Enhance `run_check` in `run_qa.py` to accept an optional `cwd: str = "."` and appropriate interpreter/executable resolution.
  - Update `Pyright Type Check (Framework)` to verify `src/` and `tests/`.
  - Migrate **all** `demo_game` checks to run strictly in `cwd="demo_game"` using the `demo_game` environment:
    - `Ruff Format Check (Demo Game)` (`cwd="demo_game"`)
    - `Ruff Lint Check (Demo Game)` (`cwd="demo_game"`)
    - `Pyright Type Check (Demo Game)` (`cwd="demo_game"`)
    - `Pytest Functional (Demo Game)` (`cwd="demo_game"`)
    - `Pytest Compliance (Demo Game)` (`cwd="demo_game"`)
  - Ensure all QA checks pass with 0 Pyright errors across the entire codebase.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Type Guarding Pattern:** Tests asserting on optional attributes must use explicit `assert obj is not None` type-narrowing statements instead of raw ignores or `cast()`.
- **Test Double Typing:** Test fakes (such as `MockUIElement`, dummy controllers) must implement the full protocol/interface without missing abstract attributes.
- **Demo Game QA Isolation Architecture:**
  - In `run_qa.py`, helper function `get_demo_game_python() -> str` resolves `demo_game/.venv/Scripts/python.exe` (Windows) or `demo_game/.venv/bin/python` (Unix), falling back to `poetry run python` in `demo_game/`.
  - All Demo Game checks execute with `cwd="demo_game"` and the resolved demo game environment, preventing dependency leaks from the root workspace.
- **QA Gate Verification Commands in `run_qa.py`:**
  - Framework:
    - `[root_python, "-m", "ruff", "format", "--check", "src/", "tests/"]` (cwd: `.`)
    - `[root_python, "-m", "ruff", "check", "src/", "tests/"]` (cwd: `.`)
    - `[root_python, "-m", "pyright", "src/", "tests/"]` (cwd: `.`)
    - `[root_python, "-m", "pytest", "tests/functional/", ...]` (cwd: `.`)
    - `[root_python, "-m", "pytest", "tests/compliance/", ...]` (cwd: `.`)
  - Demo Game:
    - `[demo_python, "-m", "ruff", "format", "--check", "src/", "tests/"]` (cwd: `demo_game`)
    - `[demo_python, "-m", "ruff", "check", "src/", "tests/"]` (cwd: `demo_game`)
    - `[demo_python, "-m", "pyright", "src/", "tests/"]` (cwd: `demo_game`)
    - `[demo_python, "-m", "pytest", "tests/test_main.py", ...]` (cwd: `demo_game`)
    - `[demo_python, "-m", "pytest", "tests/compliance/", ...]` (cwd: `demo_game`)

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

