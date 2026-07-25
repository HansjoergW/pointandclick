---
name: compliance-check
description: Use this skill to execute compliance tests and verify code compliance with engineering guidelines. It runs pytest on compliance tests, executes formatting and linting checks, and generates a report. Use this skill when a user mentions "run compliance check", "verify task guidelines", or "check quality gate".
---

# Compliance Check Skill

This skill enforces engineering guidelines by running the Quality Gate checks and documenting results.

## Workflow

1. **Verify Static Rules (Linting and Formatting):**
   Run the following commands:
   ```bash
   poetry run ruff check src/
   poetry run ruff format --check src/
   poetry run mypy src/
   ```

2. **Verify Architecture and Compliance Tests:**
   Run pytest against the compliance directory:
   ```bash
   poetry run pytest tests/compliance/
   ```

3. **Verify Functional Tests:**
   Ensure regression tests are green:
   ```bash
   poetry run pytest tests/functional/
   ```

4. **Document Quality Gate in Task.md:**
   Update Section 3 of the active task:
   - Change Status to `COMPLETED`.
   - Update `Quality Gate Result` to `PASS` or `FAIL`.
   - Log the precise proofs (e.g. `Linter: PASS`, `Architecture isolation: PASS`).
