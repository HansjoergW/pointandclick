---
id: TASK-125
title: Relocate Agent Skill Scripts and Reorganize Script Tests
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: Move agent-dedicated scripts (inspect_ast.py, refactor_symbol.py) into their respective skills (.agents/skills/*/scripts/), establish tests/scripts/ alongside tests/skills/, update guidelines, compliance tests, and documentation.
tags: [task, refactoring, skills, scripts, test-structure, guidelines, compliance]
conversation_id: "e435d4d7-19db-4c00-9b2f-4a84163ed591"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-125: Relocate Agent Skill Scripts and Reorganize Script Tests

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md), [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e435d4d7-19db-4c00-9b2f-4a84163ed591`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-125-logs.zip](./TASK-125-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Agent-dedicated helper tools (`inspect_ast.py`, `refactor_symbol.py`) currently residing in the repository's root `scripts/` directory must be relocated directly into their respective skill packages (`.agents/skills/inspect-ast/scripts/` and `.agents/skills/refactor-symbol/scripts/`).
Furthermore, test organization must be strictly segregated:
1. `tests/functional/scripts/` must be removed; tests for general repository utility scripts belong under `tests/scripts/`.
2. Tests for skill-dedicated scripts belong under `tests/skills/` (e.g. `tests/skills/test_inspect_ast.py`, `tests/skills/test_refactor_symbol.py`, joining `test_analyze_task_efficiency.py`).
3. Guidelines (`test_structure_guideline.md`, `python_coding_guideline.md`), compliance checks, documentation, and the task template must be updated and enforced.

### 2. Functional & Technical Acceptance Criteria
- [x] `scripts/inspect_ast.py` is moved to `.agents/skills/inspect-ast/scripts/inspect_ast.py`.
- [x] `scripts/refactor_symbol.py` is moved to `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`.
- [x] `tests/functional/scripts/` is completely eliminated.
- [x] Tests for skill tools are relocated to `tests/skills/`:
  - `tests/skills/test_inspect_ast.py`
  - `tests/skills/test_refactor_symbol.py`
- [x] Dedicated test directory `tests/scripts/` is supported and guidelines define the boundary:
  - `tests/functional/`: Exclusively for runtime framework and game components (`src/pacframework/`, `demo_game/`).
  - `tests/skills/`: For scripts & components belonging to `.agents/skills/*/scripts/`.
  - `tests/scripts/`: For standalone repo/automation scripts in `scripts/`.
- [x] Guidelines in `docs/engineering/guidelines/code/test_structure_guideline.md` are extended with rule `CDE-TST-012` (or updated `CDE-TST-010`) codifying this three-way separation.
- [x] Compliance tests (`test_test_structure.py`, `test_ast_refactoring_mandate.py`, `test_python_ast_rules.py`) are updated to verify the new paths and forbid tests in `tests/functional/scripts/`.
- [x] Documentation and agent constitution references (`.agents/AGENTS.md`, `docs/engineering/tasks/task_template.md`, `docs/product/architecture/tools.md`, skill definitions) are updated to point to the new skill script locations.
- [x] Full QA gate (`poetry run python run_qa.py`) passes without errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **File Relocations:**
  - `scripts/inspect_ast.py` $\rightarrow$ `.agents/skills/inspect-ast/scripts/inspect_ast.py`
  - `scripts/refactor_symbol.py` $\rightarrow$ `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`
  - `tests/functional/scripts/test_inspect_ast.py` $\rightarrow$ `tests/skills/test_inspect_ast.py`
  - `tests/functional/scripts/test_refactor_symbol.py` $\rightarrow$ `tests/skills/test_refactor_symbol.py`
- **Guidelines & Compliance Rule Updates:**
  - `docs/engineering/guidelines/code/test_structure_guideline.md`:
    - Update `CDE-TST-010` to clearly document that skill tool tests belong in `tests/skills/`.
    - Add rule `CDE-TST-012` ("Separation of Repository Script Tests"): Tests for root `scripts/` must reside in `tests/scripts/` and must never reside in `tests/functional/`.
  - `tests/compliance/code/test_test_structure.py`:
    - Add test `test_no_scripts_tests_in_functional()` asserting `tests/functional/scripts` does not exist.
    - Update `test_ast_refactoring_mandate.py` and `test_python_ast_rules.py` to point to `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`.
- **Target Files & Work Packages:**
  - **WP 1: Script & Test Relocation:**
    - Move script files and test files to their new destinations.
    - Update script internal path references if necessary.
  - **WP 2: Guideline & Compliance Updates:**
    - `docs/engineering/guidelines/code/test_structure_guideline.md`
    - `docs/engineering/guidelines/code/python_coding_guideline.md`
    - `tests/compliance/code/test_test_structure.py`
    - `tests/compliance/code/test_ast_refactoring_mandate.py`
    - `tests/compliance/code/test_python_ast_rules.py`
  - **WP 3: System Documentation & Agent Guardrails:**
    - `.agents/AGENTS.md`
    - `docs/engineering/tasks/task_template.md`
    - `docs/product/architecture/tools.md`
    - `.agents/skills/inspect-ast/SKILL.md`
    - `.agents/skills/refactor-symbol/SKILL.md`
    - `docs/product/architecture/code_index.json` & `test_index.json`
- **ADR Reference:** None needed (internal repository refactoring).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Skills & Scripts**
  - [NEW] `.agents/skills/inspect-ast/scripts/inspect_ast.py`
  - [DELETE] `scripts/inspect_ast.py`
  - [NEW] `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`
  - [DELETE] `scripts/refactor_symbol.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Tests: Skills & Structure**
  - [NEW] `tests/skills/test_inspect_ast.py`
  - [DELETE] `tests/functional/scripts/test_inspect_ast.py`
  - [NEW] `tests/skills/test_refactor_symbol.py`
  - [DELETE] `tests/functional/scripts/test_refactor_symbol.py`
  - [MODIFY] `tests/compliance/code/test_test_structure.py`
  - [MODIFY] `tests/compliance/code/test_ast_refactoring_mandate.py`
  - [MODIFY] `tests/compliance/code/test_python_ast_rules.py`
  - [MODIFY] `tests/compliance/code/test_code_complexity.py`

#### Guidelines & Documentation Changes
- [x] `docs/engineering/guidelines/code/test_structure_guideline.md` (Added `CDE-TST-012`)
- [x] `docs/engineering/guidelines/code/python_coding_guideline.md` (Updated `CDE-PYT-017` paths)
- [x] `.agents/AGENTS.md` (Updated CLI helper paths for agent efficiency)
- [x] `docs/engineering/tasks/task_template.md` (Updated refactor tool path)
- [x] `.agents/skills/create-task/SKILL.md` (Updated refactor tool path)
- [x] `.agents/skills/implement-task/SKILL.md` (Updated refactor tool path)
- [x] `.agents/skills/inspect-ast/SKILL.md` (Updated CLI invocation paths)
- [x] `.agents/skills/refactor-symbol/SKILL.md` (Updated CLI invocation paths)
- [x] `docs/product/architecture/tools.md` (Updated AST tool path)
- [x] `docs/product/architecture/test_index.json` (Synchronized via `update_test_index.py`)

### 3. Execution Log / Notes
- Skill scripts moved directly into `.agents/skills/<skill>/scripts/` to ensure tight encapsulation of agent tools.
- `tests/functional/scripts/` eliminated completely; tests moved to `tests/skills/`.
- Introduced `CDE-TST-012` compliance rule and automated test `test_no_scripts_tests_in_functional` ensuring clean domain separation.
- `test_code_complexity.py` enhanced to recognize both rule code (`C901`, `PLR0917`, etc.) and human-readable Ruff aliases (`complex-structure`, `too-many-positional-arguments`, etc.).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit / Skill Tests:** `poetry run pytest tests/skills/ tests/compliance/`
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] No `tests/functional/scripts/` directory exists.
- [x] Skill tests are located in `tests/skills/`.
- [x] All compliance checks pass.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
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
- [ ] Zip the conversation log folder to `TASK-125-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
