---
name: implement-functional-test
description: Use this skill to implement or modify Pytest functional tests (unit, integration, e2e) under tests/functional/ following naming, CWD isolation, and traceability guidelines. It enforces traceability markers and dynamic guideline checks.
---

# Implement Functional Test Skill

This skill guides the implementation of functional tests (Unit, Integration, and E2E) inside `tests/functional/` to ensure high quality and complete requirement traceability.

## 1. Directory Structure & Naming
Place tests in the appropriate directory matching their test phase and use the correct prefix:
- **Unit Tests:** `tests/functional/unit/test_ut_*.py` (tests pure Python logic, functions, and models).
- **Integration Tests:** `tests/functional/integration/test_it_*.py` (tests service orchestrators, CLI outputs, and SQLite adapters).
- **E2E Tests:** `tests/functional/e2e/test_e2e_*.py` (tests end-to-end command-line executions).

## 2. Execution Workflow

### Step 1: Consult Test Codebase Index & Dynamic Guidelines
Before writing or modifying any test, check `docs/product/architecture/test_index.json` to identify existing related test suites, cases, and categories rather than performing large exploratory file reads.
Then locate and read the guidelines in `doc/engineering/guidelines/` related to python testing:
- Read `doc/engineering/guidelines/test/python_testing_guidelines.md` (TST-PYT).
- Read `docs/engineering/guidelines/code/test_structure_guideline.md` (CDE-TST, including 400-line limit `CDE-TST-011`).
- If testing Click CLI commands, read `doc/engineering/guidelines/test/click_testing_guideline.md` (TST-CLK).

You **must** comply with all active rules defined in these guidelines.

### Step 2: Decorate with Traceability Markers
Every test function must be decorated with at least one traceability marker:
- **Business Requirement Test:** `@pytest.mark.REQ_[PREFIX]_[NUM]` (e.g. `@pytest.mark.REQ_REF_001`). Hyphens in the Requirement ID must be replaced by underscores.
- **Infrastructural/Adapter Test:** `@pytest.mark.infra` (e.g. database schema setup, network checks).
- **Core System Helper Test:** `@pytest.mark.core` (e.g. config loading, custom exceptions, or presentation output helpers).

Any test missing a valid traceability marker will fail collection fast.

### Step 3: Write Test Logic
- **No `__init__.py` files:** Never create `__init__.py` inside the `tests/` directory tree to prevent namespace collisions.
- **Isolate CWD:** Make sure database files or other filesystem outputs are isolated (leveraging the global autouse fixture that changes the CWD to a temporary path, or using the `tmp_path` fixture explicitly).
- **Mocking at Boundaries:**
  - Mock external services and network calls (e.g., payment gateways).
  - CLI command tests must only be smoke tests that mock the `PaymentService` and verify command parsing and delegation.

### Step 4: Verify Tests
Run the test suite using poetry:
```bash
poetry run pytest tests/functional/
```
Ensure all tests compile, collect, and pass successfully.
