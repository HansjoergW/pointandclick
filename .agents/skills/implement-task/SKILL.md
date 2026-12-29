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

## Pre-Implementation: Read Frozen Design & Pre-Write Checklist
Before writing any code:
1. **Read Section I (WHAT)** of the task document thoroughly. Understand the goal, the acceptance criteria, and the architecture/design specification.
2. **Read the linked Guidelines** from the task metadata (`Active Guidelines` reference). These rules apply implicitly to all implementation work.
3. **Execute Mandatory Pre-Write Checklist (Non-Negotiable):**
   - **Step 0: Bird's Eye Architecture Orientation (`module_map.md`):**
     Consult `docs/product/architecture/module_map.md` to identify subsystem responsibilities and package boundaries for any unfamiliar modules before touching code.
   - **Step 1: Symbol & Import Verification:**
     Verify all imported external and internal symbols exist using `code_index.json` or `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>`. Never guess module paths.
   - **Step 2: Bi-Directional Test Mirroring Check (`CDE-TST-001`):**
     Ensure every new or modified source file under `src/` has its exact corresponding mirrored test path under `tests/functional/unit/`.
   - **Step 3: Upfront Module Line Count Check (`CDE-PYT-018` & `CDE-TST-011`):**
     Verify line counts of targeted source and test modules against tiered sizing (green $\le 500$, advisory $500$–$800$, hard ceiling $> 800$ LOC); check cohesion and decompose proactively if approaching threshold.
   - **Step 4: Canonical Contracts & Docstrings:**
     Prepare keyword-only signatures (`*`), `Point`/`Dimension` coordinate encapsulation, canonical attribute access (no `hasattr`/`getattr`), and full Google-style docstrings (`CDE-PYT-004`).
   - **Step 5: Implementation Lessons Learned Check:**
     Consult `docs/engineering/lessons_learned.md` Section 3 (*Implementation & Verification*, e.g. `LL-IMP-001`) and Section 4 (*Tooling*, e.g. `LL-TOL-001`, `LL-TOL-002`) to avoid known test path, mock, or Windows shell pitfalls.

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

### 3. Iterative Verification: Targeted Test & Preflight First
- **Targeted Feedback Loop (Mandatory):** During iterative coding and debugging, do NOT execute the monolithic `poetry run python run_qa.py` suite repeatedly (~70s).
- Instead, iterate using:
  1. Targeted pytest files: `poetry run pytest tests/path/to/test_<module>.py -v`
  2. Fast static preflight check: `poetry run python run_qa.py --preflight` (~15s)
- This catches syntax, typing, linting, and docstring errors in seconds without token-heavy QA runs.

### 3.1 Per-Work-Package Preflight Gate & Atomic Commit (`DOC-TSK-003`)
- For tasks decomposed into sequential Work Packages (`WP1`, `WP2`, ...):
  1. Implement the package's source and test changes.
     - **Special Rule for `BUG_FIX` Tasks (DOC-TSK-005):** In `WP1`, implement or update reproduction tests (Unit test preferred, or integration / E2E). Run targeted pytest on the newly authored test to demonstrate that the defect is reproduced (asserting failure or verifying test coverage of the bug). Do not apply production code fixes until `WP2`.
  2. Run targeted tests and verify they pass cleanly (for bug reproduction `WP1`, verify defect reproduction before committing).
  3. Execute `poetry run python run_qa.py --preflight` to catch formatting, typing, or lint regressions early.
  4. Log completion in Section II.3 (Execution Log / Notes) and tick off any satisfied Section I.2 Acceptance Criteria checkboxes (`- [ ]` -> `- [x]`) incrementally at the end of each WP so `--stage archive` passes cleanly without a trailing checkbox sweep.
  5. Perform an atomic Git commit (e.g. `git commit -m "feat(<scope>): <package summary>"` or `git commit -m "test(<scope>): reproduce defect for bugfix"`).
- **Rationale:** Intermediate commits establish clean re-edit windows for efficiency analysis and prevent cross-package cascading errors.

### 3.2 Type-Specific Implementation Flows (`HRN-TSK-001`)
Follow the phase flow defined in `docs/engineering/harness/task_workflows.md` (Section 4) for the task's `task_type`:
- **`BUG_FIX` (TDD-first):** Implement `WP1` reproduction test -> confirm it fails against current code -> implement fix in `WP2+` -> confirm pass -> check off `WP1` and the Section III reproduction confirmation checkbox.
- **`FEATURE_IMPLEMENTATION` (Spec-driven):** Implement per WP -> write mirrored tests with `@pytest.mark.spec` -> update spec statuses/hashes -> check off all `Implemented`, `Tested`, and `Spec Synced` cells in `#### Spec Traceability Matrix` -> review and update affected user guides under `docs/user/` (`framework/`, `designer/`, `gamedev/`) whenever user-facing features, constraints, CLI commands, or validators change -> verify `poetry run python -m tools.ase_compliance check --stage archive --rule DOC-SPC-002 --format json` reports `0` drift -> execute mandatory independent read-only `research` subagent audit (Section 3.3).
- **`REFACTORING` (Safety-first):** Verify baseline tests pass (add characterization tests if coverage is missing) -> apply AST-first refactoring (`refactor-symbol`) -> verify behavior preservation -> check off the Section III behavior-preservation checkbox -> execute mandatory independent read-only `research` subagent audit (Section 3.3).
- **`HARNESS_OPTIMIZATION` (Rule-first):** Update guideline/compliance test or validator first -> update skill/script -> verify via unit test or dry-run -> check off the Section III verification checkbox -> execute mandatory independent read-only `research` subagent audit (Section 3.3).
- **`GENERAL` (Standard):** Execute WPs sequentially -> log changes in Section II -> run full QA gate.

### 3.3 Mandatory Independent Read-Only Subagent Audit (`HRN-TSK-001`)
Required for `FEATURE_IMPLEMENTATION`, `REFACTORING`, and `HARNESS_OPTIMIZATION` tasks (exempt: `BUG_FIX`, `GENERAL`):
1. **Timing (Strict Non-Parallel Rule):** Execute after all Work Packages, targeted pytest runs, and `run_qa.py --preflight` pass, and **strictly before** running the final `poetry run python run_qa.py` gate (`VALIDATING`). **Never** launch `run_qa.py` in parallel with the independent subagent audit — wait for the audit verdict, resolve any defects, commit them, and only then run `run_qa.py` once so `build/qa_last_run.json` matches `HEAD`.
2. **Isolation & Token-Optimized Scope:** Invoke a fresh read-only `research` subagent once per task (`invoke_subagent(TypeName="research", Model="flash", ...)`) with the task's Section I (`WHAT`) contract and the exact branch diff file list from `git diff --name-only main...HEAD` so it inspects only changed files across all WPs.
3. **Audit Focus by `task_type`:**
   - **`FEATURE_IMPLEMENTATION`:** Verify implementation and tests against the `Spec Traceability Matrix` (`F-*`/`C-*` IDs) and linked specs, and confirm affected `docs/user/` guides were updated when user-facing behavior changed.
   - **`REFACTORING`:** Verify structural changes against `Behavior-Preservation Invariants` (confirm no unintended behavioral drift or weakened test assertions).
   - **`HARNESS_OPTIMIZATION`:** Verify modified skills, scripts, and rules against the target specification/guideline (confirm no contradictions, duplications, or non-deterministic checks).
4. **Outcome Handling:** Resolve any defects reported by the subagent, re-verify via targeted tests, record the audit verdict/summary in Section II.3 (Execution Log / Notes), and tick `- [x] Independent read-only subagent audit completed against target spec/invariants/guideline` in Section III.2. Enforced deterministically by `poetry run python -m tools.ase_compliance check --stage archive` (`TSK-ARCH-AUDIT-001`).

### 4. Verify via Quality Gate (Section III: QA)
- Set the task status to `VALIDATING`.
- Only after targeted tests and `--preflight` pass, run the full project verification suite: `poetry run python run_qa.py` (Linter, Formatter, Pyright Typechecker, Pytest with Coverage).
- `run_qa.py` runs by default in a token-optimized compact mode (<25 lines on full pass) and renders parsed high-signal error diagnostics if a check fails. The complete unbuffered raw output is always stored in `build/qa_last_run.log`.
- Run the compliance checks to ensure layer boundaries and guidelines are respected.
- Copy the successful test output directly into Section III.3.
- If verification fails, set the status back to `IN_PROGRESS`, fix the issues using targeted testing, and re-run.
