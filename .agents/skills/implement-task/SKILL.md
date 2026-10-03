---
name: implement-task
description: Use this skill when executing/coding a task that is in READY_TO_IMPLEMENT state. This skill guides the agent to read the frozen design, read the active guidelines, write source and test code, log all changes in Section II (HOW), and validate via the Quality Gate in Section III (QA). Use this skill when starting to code or writing tests for a specific task.
---

# Implement Task Skill

This skill guides the agent through the coding and validation phase of a task.

## Prerequisites
- The task **must** be in status `READY_TO_IMPLEMENT`. If it is not, do not proceed — ask the user to run the `review-task` skill first.
- Set the task status to `IN_PROGRESS` immediately when starting work.
- **Language Directive:** All conversation turns, execution logs, and QA reports must be in **English**, regardless of whether the user prompts in German or English.

## Pre-Implementation: Read Frozen Design & Guidelines
Before writing any code:
1. **Read Section I (WHAT)** of the task document thoroughly. Understand the goal, the acceptance criteria, and the architecture/design specification.
2. **Read the linked Guidelines** from the task metadata (`Active Guidelines` reference). These rules apply implicitly to all implementation work.

## Rules during Implementation

### 1. Adhere to the Frozen Design & Mandatory Guardrails
- Refer strictly to the **Architecture & Design Specification** in Section I (WHAT) of the task. Do not make ad-hoc structural design or pattern decisions.
- Strictly respect all **Mandatory Task Guardrails (Non-Negotiable)** in the task header.
- **AST-First Inspection Rule:** Never use `view_file` on Python files (>200 lines) for symbol, signature, or test case exploration. Use `inspect_ast.py` (`.agents/skills/inspect-ast/scripts/inspect_ast.py`), `code_index.json`, or `test_index.json` to inspect methods, signatures, docstrings, callers, and test suites. `view_file` is strictly restricted to checking exact line numbers immediately before `replace_file_content`.
- For all symbol renamings across files (classes, methods, modules), use the `refactor-symbol` skill (`.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) instead of manual string replacements.
- If you discover that the design is flawed or needs changes, you **must halt**, move the task back to `UNDER_REVIEW`, and inform the user.

### 2. Populate Section II: HOW (Implementation Log)
- As you write code, document every modified or created file in the checklist.
- **Source Code Changes:** List all modified classes/methods/files in the respective component layers.
- **Test Code Changes:** List all unit, integration, and smoke test files created or modified. 
- Ensure every changed source file is backed by a corresponding test file entry.
- Log any unexpected findings or deviations in Section II.3 (Execution Log / Notes).

### 3. Iterative Verification: Targeted Test First
- **Targeted Test First Policy:** During iterative coding and debugging, do NOT execute the monolithic `poetry run python run_qa.py` suite repeatedly.
- Instead, run targeted pytest sub-suites or specific test files (e.g. `poetry run pytest tests/functional/test_specific.py -v`) and targeted lint/type checks (`ruff check`, `pyright`).
- This minimizes execution time and avoids token waste during iterative fix loops.

### 4. Verify via Quality Gate (Section III: QA)
- Set the task status to `VALIDATING`.
- Run the full project verification suite: `poetry run python run_qa.py` (Linter, Formatter, Pyright Typechecker, Pytest with Coverage).
- `run_qa.py` runs by default in a token-optimized compact mode (<25 lines on full pass) and renders parsed high-signal error diagnostics if a check fails. The complete unbuffered raw output is always stored in `build/qa_last_run.log`.
- Run the compliance checks to ensure layer boundaries and guidelines are respected.
- Copy the successful test output directly into Section III.3.
- If verification fails, set the status back to `IN_PROGRESS`, fix the issues using targeted testing, and re-run.
