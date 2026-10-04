---
id: TASK-105
title: Enable Pyright Type Checking for Test Suite and Clean Test Type Annotations
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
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
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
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
- [x] **Guideline Addition (`CDE-TST-009`):**
  - Define `CDE-TST-009: Test Suite Type Safety & Assertion Narrowing` in `docs/engineering/guidelines/code/test_structure_guideline.md`.
  - Mandate explicit type guards (`assert target is not None`) before accessing optional attributes in test assertions.
  - Mandate typed test doubles/fakes rather than dynamic untyped monkeypatching that masks type regressions.
  - Verified via automated Pyright check in QA pipeline.
- [x] **Pyright Configuration & Environment Decoupling:**
  - Configure Root `pyrightconfig.json` for `pacframework` tests (`tests/`).
  - Configure `demo_game/pyproject.toml` and create `demo_game/pyrightconfig.json` so `demo_game` runs Pyright cleanly within its own project context (`demo_game/tests/`).
- [x] **Test Suite Type Hygiene:**
  - Fixed all type checking errors in `tests/`:
    - Added explicit type assertions (`assert scene is not None`, `assert door_hs.polygon is not None`, etc.) in `tests/functional/integration/game/views/test_gameplay_loop.py`.
    - Added type assertions in `tests/functional/integration/pacframework/core/scene/test_scene_transition_flow.py`.
    - Added type assertion in `tests/functional/unit/pacframework/core/scene/test_models.py`.
    - Added type guards in `tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py`.
  - Verified that `demo_game/tests/` passes `pyright` with 0 errors in the `demo_game` context.
- [x] **QA Pipeline Integration & Standalone Consistency (`run_qa.py`):**
  - Enhanced `run_check` in `run_qa.py` to accept `cwd: str = "."`.
  - Added `get_demo_game_python()` to resolve the dedicated `demo_game/.venv` interpreter.
  - Updated `Pyright Type Check (Framework)` to verify `src/` and `tests/`.
  - Migrated all `demo_game` checks to run strictly in `cwd="demo_game"` using the `demo_game` environment:
    - `Ruff Format Check (Demo Game)` (`cwd="demo_game"`)
    - `Ruff Lint Check (Demo Game)` (`cwd="demo_game"`)
    - `Pyright Type Check (Demo Game)` (`cwd="demo_game"`)
    - `Pytest Functional (Demo Game)` (`cwd="demo_game"`)
    - `Pytest Compliance (Demo Game)` (`cwd="demo_game"`)
  - All 10 QA checks pass with 0 Pyright errors across both projects.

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

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Documentation
- [x] [test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md): Added rule `CDE-TST-009: Test Suite Type Safety & Assertion Narrowing`.

#### Configuration
- [x] [demo_game/pyproject.toml](file:///c:/ieu/projects/pointAndClick/demo_game/pyproject.toml): Added `[tool.pyright]` configuration with `extraPaths = ["src"]` and `standard` mode.
- [x] [demo_game/pyrightconfig.json](file:///c:/ieu/projects/pointAndClick/demo_game/pyrightconfig.json): Created standalone Pyright config for `demo_game` isolating paths to its own `src` and `tests`.

#### QA Orchestration
- [x] [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py):
  - Added `get_demo_game_python()` to dynamically locate `demo_game/.venv`.
  - Added `cwd` parameter to `run_check()`.
  - Updated auto-formatting to format framework in root and demo game in `demo_game/`.
  - Added `Pyright Type Check (Framework)` covering `src/` and `tests/`.
  - Added `Pyright Type Check (Demo Game)` in `cwd="demo_game"`.
  - Migrated all Demo Game checks to run with `cwd="demo_game"` using the demo game virtual environment.

#### Test Type Safety
- [x] [tests/functional/integration/game/views/test_gameplay_loop.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/game/views/test_gameplay_loop.py): Added `assert scene is not None` and `assert poly is not None` type guards across test functions.
- [x] [tests/functional/integration/pacframework/core/scene/test_scene_transition_flow.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/core/scene/test_scene_transition_flow.py): Added `assert scene.player.entrances is not None` and `assert sm.current_scene is not None`.
- [x] [tests/functional/unit/pacframework/core/scene/test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_models.py): Added `assert scene.player.start_point is not None`.
- [x] [tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py): Added `assert hit_hs is not None`, `assert talk_hs is not None`, and `assert resolved_walk is not None`.

---

## III. QA (Validation & Quality Gate)

- [x] Full QA Suite executed via `poetry run python run_qa.py`:
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-105-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.


