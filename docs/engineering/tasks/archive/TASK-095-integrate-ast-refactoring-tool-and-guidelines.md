---
id: TASK-095
title: Integrate Semantic AST Refactoring Tooling (Rope), Agent Skills, and Engineering Guidelines for Safe Symbol Renamings
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Add rope as a dev dependency, create a dedicated refactoring CLI script/helper, provide an agent skill for AST-based symbol renaming, and update engineering guidelines and AGENTS.md to mandate AST-based refactorings over manual string replacements.
tags: [task, tooling, refactoring, ast, rope, skills, guidelines]
conversation_id: "08de8236-cd8e-429b-ae88-22477546a334"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-095: Integrate Semantic AST Refactoring Tooling (Rope), Agent Skills, and Engineering Guidelines for Safe Symbol Renamings

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `08de8236-cd8e-429b-ae88-22477546a334`
  - **Design & Thought Log:** [TASK-095-thoughts.md](../../../scratch/TASK-095-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-095-logs.zip](./TASK-095-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Provide a deterministic, semantic AST/LSP-grade refactoring capability for Python symbols (classes, functions, methods, modules, variables) across `src/pacframework/`, `demo_game/`, and `tests/`. Add `rope` as a managed development dependency, implement a dedicated CLI refactoring helper (`scripts/refactor_symbol.py` or framework CLI integration), establish an `.agents/skills/refactor-symbol/` skill, and anchor strict rules in `.agents/AGENTS.md` and `docs/engineering/guidelines/` forbidding manual text-based renaming of Python symbols in favor of semantic AST tooling.

### 2. Functional & Technical Acceptance Criteria
- [x] **Dependency Integration:** `rope` is added to `[tool.poetry.group.dev.dependencies]` in `pyproject.toml` and verified in the lockfile.
- [x] **Refactoring Helper Tool (`scripts/refactor_symbol.py`):**
  - Provides CLI commands for semantic renaming:
    - By symbol name: `--file <path> --symbol <name> --new-name <identifier>`
    - By position: `--file <path> --line <int> --col <int> --new-name <identifier>`
  - Supports `--dry-run` to output unified diffs without modifying files.
  - Multi-root project awareness: Configures Rope project at workspace root (`.`) to recognize `src/`, `demo_game/src/`, and `tests/`.
- [x] **Agent Skill (`refactor-symbol`):** Create `.agents/skills/refactor-symbol/SKILL.md` documenting exact usage, CLI syntax, post-refactoring checks for dynamic assets (JSON schemas/YAML configs), and verification steps.
- [x] **Task Template Guardrails Header:**
  - Update `docs/engineering/tasks/task_template.md` to include the standard `## Mandatory Task Guardrails (Non-Negotiable)` section above Section I.
  - Update `.agents/skills/create-task/SKILL.md` template to generate tasks with the standardized guardrails header.
- [x] **Engineering Guidelines & Constitution:**
  - Create guideline rule `CDE-PYT-017` (Semantic AST Refactoring Mandate) under `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Update `.agents/AGENTS.md` (Section 6 - Code Style & Quality / Section 3 - Skill-First Development) with the mandate.
- [x] **Compliance & Verification:**
  - Add compliance test for `CDE-PYT-017`.
  - Full QA validation via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Refactoring Engine:** `rope` Python library (`rope.base.project.Project`, `rope.refactor.rename.Rename`, `rope.base.libutils`).
- **Target Directories & Scope:** `src/pacframework/`, `demo_game/src/game/`, `tests/`.
- **CLI Interface:**
  `poetry run python scripts/refactor_symbol.py --file <path> (--symbol <name> | --line <int> --col <int>) --new-name <identifier> [--dry-run]`
- **Safety Gates:** Dry-run diff preview, followed by automated type-checking (`pyright`).
- **Task Guardrails Standard:**
  Each task must explicitly carry the 5 core non-negotiable guardrails directly above Section I (WHAT).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed
- [x] `pyproject.toml` (Added `rope` to dev dependencies)
- [x] `scripts/refactor_symbol.py` (Implemented CLI refactoring wrapper)
- [x] `.agents/skills/refactor-symbol/SKILL.md` (Created agent skill)
- [x] `.agents/skills/implement-task/SKILL.md` (Updated with mandatory guardrails & refactoring rule)
- [x] `docs/engineering/tasks/task_template.md` (Added standard guardrails header)
- [x] `.agents/skills/create-task/SKILL.md` (Updated task template inside skill)
- [x] `docs/engineering/guidelines/code/python_coding_guideline.md` (Added CDE-PYT-017 rule)
- [x] `.agents/AGENTS.md` (Updated directives for semantic refactoring)
- [x] `tests/compliance/code/test_ast_refactoring_mandate.py` (Added compliance test)
- [x] `tests/functional/scripts/test_refactor_symbol.py` (Added functional test)

---

## III. QA (Quality Gate & Verification)
<!--
To be filled out after implementation and before archiving.
-->

### 1. Guideline Verification Checklist
- [x] Automated tools/tests pass (Ruff Format, Ruff Lint, Pyright Type Check).
- [x] Quality gate executed via `poetry run python run_qa.py` (282 framework tests, 7 demo game tests passed, 92.51% coverage).

### 2. QA Results
- **Status:** PASSED
- **QA Command:** `poetry run python run_qa.py`
- **Verification Log:**
  - `Ruff Format Check (Framework)`: PASSED
  - `Ruff Lint Check (Framework)`: PASSED
  - `Pyright Type Check (Framework)`: PASSED
  - `Pytest Execution (Framework)`: PASSED (282 passed)
  - `Ruff Format Check (Demo Game)`: PASSED
  - `Ruff Lint Check (Demo Game)`: PASSED
  - `Pytest Execution (Demo Game)`: PASSED (7 passed)
  - `Coverage Thresholds (Per-Module >= 80%, Total > 90%)`: 92.51% PASSED
