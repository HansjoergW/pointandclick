---
id: TASK-164
title: Overhaul Semantic Docstring Judge to Validate Codebase Docstrings with Mutation Verification
type: task
status: planned
task_type: BUG_FIX
description: Fix test_semantic_docstring_judge to evaluate real public docstrings across modified/codebase files, audit existing docstrings, and verify judge detection power against synthetic bad docstring mutations.
tags: [task, compliance, docstrings, ai-judge, mutation-testing, bugfix, harness-optimization]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-164: Overhaul Semantic Docstring Judge to Validate Codebase Docstrings with Mutation Verification

## metadata
- **Status:** PLANNED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-164-logs.zip](./TASK-164-logs.zip) (Created during archiving)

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
Currently, `test_semantic_docstring_judge.py` only extracts docstrings from 3 hardcoded files (`scene_manager.py`, `inventory_manager.py`, `ink_runner.py`) and asserts that this tiny sample passes. It does not:
1. Validate public docstrings across all modules in `src/pacframework/` and `src/pacdesigner/` (or git-modified files).
2. Actually test or verify that the judge engine (Antigravity SDK, agy CLI, Gemini API, or deterministic fallback) can reliably detect bad, tautological, or low-quality docstrings.

The goal of this task is to:
1. Conduct an initial full-codebase semantic audit of all existing public docstrings in `src/` to ensure full compliance.
2. Upgrade the extraction mechanism to scan all relevant public functions/methods (or diff-changed files during preflight).
3. Introduce a mutation/negative test suite within the test that feeds synthetically mutated docstrings (e.g. tautological, placeholder, or truncated docstrings) to ensure the judge accurately flags them and does not produce false negatives.

### 2. Functional & Technical Acceptance Criteria
- [ ] Initial audit: All existing public functions and methods in `src/pacframework/` and `src/pacdesigner/` are verified for semantic docstring quality. Any tautological or low-quality docstrings found in the codebase are remediated.
- [ ] `test_semantic_docstring_judge.py` dynamically discovers and evaluates public docstrings from `src/` (with optional mode/filter for diff-changed files or configured key modules).
- [ ] Mutation Verification: The test suite includes explicit negative tests (mutated docstrings) proving that tautological descriptions (e.g., `"Update position updates the position"`) and low-semantic summaries are detected as violations by the judge engine.
- [ ] Fallback Robustness: Both the deterministic fallback heuristic and the AI judge prompt reliably catch the mutated test cases.
- [ ] Module size limit: `tests/compliance/code/test_semantic_docstring_judge.py` strictly adheres to $\le 400$ LOC (`CDE-TST-011`).
- [ ] All QA checks pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Docstring Extraction Refactoring:**
  - Decouple docstring extraction into a helper function supporting either full `src/` scan or target file lists.
  - Exclude private functions (`_`), dunder methods (`__`), and standard framework overrides (`on_draw`, `on_update`, etc. matching `test_docstring_completeness.py`).
- **Mutation Verification (Negative Testing):**
  - Implement `test_semantic_judge_detects_mutations()`:
    - Provides a set of known defective docstrings:
      - Tautological: `"Process item processes the item."`
      - Trivial / placeholder: `"Does stuff."`, `"Helper function."`
      - Repetitive echo: `"Get scene name returns scene name."`
    - Asserts that the judge engine marks them as `compliant = False` and provides descriptive violation explanations.
- **Target Files & Symbol Contracts:**
  - *Module Size Pre-Flight Check:*
    - `tests/compliance/code/test_semantic_docstring_judge.py`: Currently 198 LOC.
    - If needed, extract fixture data or mutation cases into `tests/compliance/support/docstring_mutations.py` to keep the test module well under 300 LOC.
  - **WP1: Codebase Docstring Audit & Remediation**
    - Inspect current public docstrings across `src/pacframework` and `src/pacdesigner`.
    - Fix any lazy/tautological docstrings in source modules.
  - **WP2: Mutation Verification Suite**
    - Add synthetic mutation test cases to verify judge sensitivity against false negatives.
    - Ensure deterministic fallback heuristic and AI prompts handle tautologies cleanly.
  - **WP3: Full & Scoped Discovery**
    - Update extraction logic to evaluate all public interfaces or configured critical layers.
  - **WP4: QA Gate & Verification**
    - Run `poetry run pytest tests/compliance/code/test_semantic_docstring_judge.py` and `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Docstring Remediation (if violations found)**
  - [MODIFY] Source modules in `src/pacframework/` or `src/pacdesigner/` with enhanced semantic docstrings.

#### Test Code Changes (New & Modified Tests)
- [ ] **Semantic Docstring Judge & Mutation Verification**
  - [MODIFY] `tests/compliance/code/test_semantic_docstring_judge.py`
  - [NEW] `tests/compliance/support/docstring_samples.py` (if needed for synthetic mutations)

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/compliance/code/test_semantic_docstring_judge.py -vv`
- [ ] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] `tests/compliance/code/test_semantic_docstring_judge.py` LOC $\le 400$.
- [ ] Negative mutation tests confirm zero false negatives for tautological docstrings.

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-164-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
