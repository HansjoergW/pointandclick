---
id: TASK-079
title: Enforce Zero Positional Arguments and Keyword-Only Invocation Compliance
type: task
status: completed
task_type: HARNESS_OPTIMIZATION
description: "Enforce strict keyword-only parameter definitions (`max-positional-args = 0`) across all framework functions and methods in `src/` to prevent parameter order hallucinations by LLMs. In addition, intro."
tags: [task, refactoring, enforce, zero, positional, args]
conversation_id: 510efd61-0ea8-49c2-bdb2-95e3c62452a1
---

# TASK-079: Enforce Zero Positional Arguments and Keyword-Only Invocation Compliance

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `510efd61-0ea8-49c2-bdb2-95e3c62452a1`
  - **Design & Thought Log:** [TASK-079-thoughts.md](../../../scratch/TASK-079-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-079-logs.zip](./TASK-079-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Enforce strict keyword-only parameter definitions (`max-positional-args = 0`) across all framework functions and methods in `src/` to prevent parameter order hallucinations by LLMs. In addition, introduce an AST-based compliance checker under `tests/compliance/code/` that validates call sites across the codebase to ensure invocations use explicit keyword arguments (with defined exceptions for Python builtins, dunder methods, standard container primitives, and third-party APIs). Update `docs/engineering/guidelines/code/python_coding_guideline.md` (rules `CDE-PYT-006` and `CDE-PYT-007`) accordingly.

### 2. Functional & Technical Acceptance Criteria
- [x] `pyproject.toml` is configured with `max-positional-args = 0` in `[tool.ruff.lint.pylint]` (so all parameters in definitions, except `self`/`cls`, must follow a `*` keyword-only separator).
- [x] All functions and methods in `src/pacframework/` and `demo_game/` are updated so their parameters are strictly keyword-only (`def func(*, arg1: T, ...)` and `def method(self, *, arg1: T, ...)`), with explicit exemptions for dunder methods (`__getitem__`, `__setitem__`, `__eq__`, etc.) where Python requires positional binding.
- [x] Rule `CDE-PYT-007` (Named and Keyword-Only Arguments) in `docs/engineering/guidelines/code/python_coding_guideline.md` is updated to mandate `max-positional-args = 0` and keyword-only call sites.
- [x] A dedicated compliance test (`tests/compliance/code/test_keyword_only_calls.py`) is implemented using AST analysis (`PositionalCallChecker`) to verify that all non-exempt function and method calls provide arguments via keyword names.
- [x] The AST compliance test includes a well-defined, maintainable whitelist of allowed positional builtins (`len`, `isinstance`, `getattr`, `range`, `enumerate`, `zip`, `print`, etc.) and standard single-argument collection operations (`.append()`, `.get()`, `.pop()`, etc.).
- [x] The complete verification suite (`poetry run python run_qa.py`) passes cleanly with 0 lint errors and >= 90% total test coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Ruff Lint Configuration:**
  - `[tool.ruff.lint.pylint]` -> `max-positional-args = 0`
- **Definition Conventions:**
  - Regular functions: `def my_func(*, param_a: str, param_b: int) -> None:`
  - Methods: `def my_method(self, *, param_a: str, param_b: int) -> None:`
  - Classmethods: `def my_classmethod(cls, *, param_a: str) -> Self:`
  - Dunder methods requiring positional args (e.g. `__contains__(self, item)`, `__getitem__(self, key)`) are exempt.
- **AST Compliance Checker Specification (`PositionalCallChecker`):**
  - Traverses `ast.Call` nodes in target source directories.
  - Inspects `node.args` vs `node.keywords`.
  - Flags calls where `len(node.args) > 0`, unless:
    - `func_name` is in `ALLOWED_BUILTINS` (`len`, `str`, `int`, `float`, `bool`, `list`, `dict`, `set`, `isinstance`, `issubclass`, `getattr`, `setattr`, `hasattr`, `print`, `range`, `enumerate`, `zip`, `min`, `max`, `sum`, `any`, `all`, `type`, `repr`, `iter`, `next`, `id`, `hash`).
    - The call is a standard single-argument or idiomatic method whitelist (e.g. `.append()`, `.extend()`, `.get()`, `.pop()`, `.format()`, `.join()`, `.split()`, `logger.debug/info/warning/error/exception`, `Path(...)`, `super().__init__()`).
- **Guideline Updates:**
  - Update `CDE-PYT-006` and `CDE-PYT-007` in `docs/engineering/guidelines/code/python_coding_guideline.md`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Guidelines & Tooling**
  - [MODIFY] `pyproject.toml` (Configured `max-positional-args = 0` and per-file-ignores for property setters / validators)
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md` (Updated `CDE-PYT-006` & `CDE-PYT-007`)
- [x] **Component: Framework Core, Presentation & Rendering**
  - [MODIFY] `src/pacframework/core/components/*.py`
  - [MODIFY] `src/pacframework/core/engine/*.py`
  - [MODIFY] `src/pacframework/core/i18n/*.py`
  - [MODIFY] `src/pacframework/core/inventory/*.py`
  - [MODIFY] `src/pacframework/core/json/*.py`
  - [MODIFY] `src/pacframework/core/narrative/*.py`
  - [MODIFY] `src/pacframework/core/navigation/*.py`
  - [MODIFY] `src/pacframework/core/scene/*.py`
  - [MODIFY] `src/pacframework/presentation/*.py`
  - [MODIFY] `src/pacframework/presentation/ui/*.py`
  - [MODIFY] `src/pacframework/presentation/views/*.py`
  - [MODIFY] `src/pacframework/rendering/*.py`
  - [MODIFY] `src/pacframework/rendering/animation/*.py`
  - [MODIFY] `src/pacframework/rendering/drawables/*.py`
  - [MODIFY] `src/pacframework/testing/*.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance & Functional Tests**
  - [NEW] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/code/test_code_complexity.py`
  - [MODIFY] `tests/functional/unit/**/*.py`
  - [MODIFY] `tests/functional/integration/**/*.py`
  - [MODIFY] `tests/functional/presentation/*.py`
  - [MODIFY] `tests/functional/rendering/*.py`

### 3. Execution Log / Notes
- Converted 45+ modules in `src/pacframework/` to start parameter lists directly with `*`.
- Created AST-based `PositionalCallChecker` in `tests/compliance/code/test_keyword_only_calls.py`.
- Updated all call sites in tests to supply keyword arguments.
- Verified Ruff `PLR0917` (0 errors), Pyright standard type check (0 errors), Pytest (223 passed tests across framework and demo game), and 92.65% test coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/` (PASSED)
- [x] **Pyright Type Check:** `poetry run python -m pyright src/` (PASSED - 0 errors)
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v` (PASSED - 218 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (PASSED - All checks passed!)

### 2. Compliance Check
- [x] All functions/methods follow `max-positional-args = 0`.
- [x] AST compliance test verifies keyword-only invocations.
- [x] Code coverage remains >= 90% total (92.65%) and >= 80% per module.

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure - QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%): 92.65%
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-079-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Move the task markdown file and zipped logs to `docs/engineering/tasks/archive/`.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
