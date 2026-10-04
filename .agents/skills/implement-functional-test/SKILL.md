---
name: implement-functional-test
description: Use this skill to implement or modify Pytest functional tests under tests/functional/ following bi-directional mirroring (CDE-TST-001), 400 LOC ceiling, fixture reuse, and traceability markers.
---

# Implement Functional Test Skill

This skill guides the implementation of high-quality, maintainable, and compliant functional tests inside `tests/functional/`.

## 1. Directory Structure & Bi-Directional Mirroring (`CDE-TST-001`)

Unit tests must strictly mirror the package and file layout of `src/pacframework/` and `demo_game/src/game/`:
- **Framework Unit Tests:**
  `tests/functional/unit/pacframework/<subsystem>/test_<module>.py`
  (e.g. `src/pacframework/presentation/rendering/parallax_scenery_renderer.py` $\leftrightarrow$ `tests/functional/unit/pacframework/presentation/rendering/test_parallax_scenery_renderer.py`).
- **Demo Game Unit Tests:**
  `tests/functional/unit/demo_game/<subsystem>/test_<module>.py`.
- **Integration Tests:** `tests/functional/integration/test_it_*.py` (subsystem orchestration, scene loading, event flow).
- **E2E / CLI Tests:** `tests/functional/e2e/test_e2e_*.py` (full CLI schema exports or end-to-end game loop execution).

Every new or refactored source module under `src/pacframework/` must have an exact 1:1 mirrored unit test file.

## 2. Mandatory Test Guardrails & Failure Prevention

### A. Test Module Size Limits (`CDE-TST-011`)
- Test files must remain $\le 400$ LOC.
- Before adding tests to an existing test file, check its line count. If it exceeds 250–300 lines, decompose the test suite into focused sub-test modules (e.g. `test_<module>_rendering.py`, `test_<module>_events.py`) or extract shared synthetic test fixtures.

### B. Canonical Fixture Helpers & Model Factories
- Reuse shared test helpers and factories from `tests/fixtures/` and headless Arcade fixtures rather than creating ad-hoc, incomplete mocks.
- Ensure all created domain models (e.g. `SceneModel`, `Point`, `Dimension`) are initialized with valid canonical types and keyword arguments (`*`).

### C. Traceability & Categorization Markers (`TST-PYT`)
- Every test function must be decorated with a pytest marker:
  - `@pytest.mark.core` for core engine and framework utility tests.
  - `@pytest.mark.infra` for file IO, schema validation, and audio/asset loading tests.
  - `@pytest.mark.REQ_<PREFIX>_<ID>` for business requirement verification.

### D. No `__init__.py` Files in `tests/`
- Never place `__init__.py` inside any directory under `tests/` to prevent pytest collection namespace clashes.

## 3. Execution Workflow

### Step 1: Pre-Write Check
- Check test index via `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests <target_module>` or `test_index.json`.
- Verify the exact target mirrored test path under `tests/functional/unit/`.
- Check line count of target test file ($\le 400$ LOC).

### Step 2: Write Test Logic
- Adhere to Google-style docstrings on test classes and functions (`CDE-PYT-004`).
- Use keyword arguments and canonical model fixtures.
- Decorate with appropriate pytest marker.

### Step 3: Fast Feedback Loop (Do NOT run full QA yet)
- Run targeted pytest for this specific file:
  ```powershell
  poetry run pytest tests/functional/unit/pacframework/<path>/test_<module>.py -v
  ```
- Run targeted pre-flight check:
  ```powershell
  poetry run python run_qa.py --preflight
  ```
- Address any assertion, typing, or formatting errors in the targeted loop before triggering full QA.
