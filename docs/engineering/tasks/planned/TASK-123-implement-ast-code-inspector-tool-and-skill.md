---
id: TASK-123
title: Implement Standalone AST Code Inspector CLI and Agent Skill
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Build a standalone developer CLI script (scripts/inspect_ast.py) using Python's AST and Rope to inspect symbol signatures, bodies, call-hierarchies, and references without reading full source files, backed by an agent skill (.agents/skills/inspect-ast/).
tags: [task, ast, tooling, inspect-ast, token-efficiency, agent-efficiency]
conversation_id: "24742a64-eb1f-40d0-80f0-8aee3f4b0f18"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_code_guideline.md
---

# TASK-123: Implement Standalone AST Code Inspector CLI and Agent Skill

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_code_guideline.md](../../../engineering/guidelines/code/python_code_guideline.md)
  - Preceding Tasks:
    - [docs/engineering/tasks/archive/TASK-120-implement-codebase-index-module-size-limits-and-agentic-workflow-guardrails.md](../../../engineering/tasks/archive/TASK-120-implement-codebase-index-module-size-limits-and-agentic-workflow-guardrails.md)
    - [docs/engineering/tasks/planned/TASK-122-implement-test-codebase-index-and-enforce-test-module-size-limits.md](../../../engineering/tasks/planned/TASK-122-implement-test-codebase-index-and-enforce-test-module-size-limits.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `24742a64-eb1f-40d0-80f0-8aee3f4b0f18`
  - **Design & Thought Log:** null
  - **Preparation Logs Archive:** [TASK-123-preparation-logs.zip](../../archive/TASK-123-preparation-logs.zip)
  - **Execution Logs Archive:** [TASK-123-logs.zip](./TASK-123-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production and tool code must not use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims.
- 🛠️ **Canonical Attribute Access:** Objects and models must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST Refactoring tooling for renaming classes, methods, or modules.
- 🔒 **Zero Positional Arguments Policy:** Public methods, functions, and CLI functions must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When AI agents or developers need to inspect specific functions, methods, class hierarchies, or call sites, loading entire 200–400 line Python files via `view_file` consumes excessive context tokens and causes orientation latency. While `docs/product/architecture/code_index.json` provides an excellent global symbol map ("the world map"), an on-the-fly AST inspector serves as "the magnifying glass" for precise symbol queries.

This task creates:
1. **Standalone AST Code Inspector CLI (`scripts/inspect_ast.py`):** An independent developer utility (separate from the game engine CLI `pacframework.cli`) supporting:
   - `signature <file_or_module> <symbol>`: Extracts class/function signatures, parameter types, return types, and docstrings without function bodies.
   - `body <file_or_module> <symbol>`: Extracts the exact source code slice and line numbers for a given symbol.
   - `subclasses <class_name> [--path PATH]`: Discovers all classes inheriting from a specific base class.
   - `callers <symbol_name> [--path PATH]`: Identifies call sites/usages of a function or method across the codebase using AST node visitation and Rope where needed.
2. **Dedicated Agent Skill (`.agents/skills/inspect-ast/SKILL.md`):** Teaches the agent to use `inspect_ast.py` whenever pinpointing symbol logic instead of performing large exploratory file views.
3. **Guardrails & Constitution Alignment:** Update `.agents/AGENTS.md` and guidelines to recommend AST inspection for targeted symbol lookups.
4. **Comprehensive Test Suite:** Unit and functional tests under `tests/functional/scripts/test_inspect_ast.py` ensuring robustness, deterministic outputs, and error handling.

### 2. Functional & Technical Acceptance Criteria
- [ ] **CLI Capabilities:**
  - `poetry run python scripts/inspect_ast.py signature <path> <symbol>` returns signature + docstring in Markdown format.
  - `poetry run python scripts/inspect_ast.py body <path> <symbol>` returns exact symbol body with line range `[L<start>-L<end>]`.
  - `poetry run python scripts/inspect_ast.py subclasses <base_class>` scans ASTs under specified path.
  - `poetry run python scripts/inspect_ast.py callers <function_or_method>` finds AST call references.
  - Fast execution (<1s) with zero external runtime framework dependencies (standalone dev tool).
- [ ] **Dependency Evaluation:**
  - Standard library `ast` is primary for syntax tree traversal and line extraction.
  - Existing dev dependency `rope` (already in `pyproject.toml`) is leveraged for semantic cross-file lookups (callers/definitions) without introducing heavy external binaries.
- [ ] **Skill Definition:**
  - `.agents/skills/inspect-ast/SKILL.md` document complete with triggers, usage examples, and guardrails against excessive `view_file` usage.
- [ ] **Quality Assurance:**
  - Full test coverage in `tests/functional/scripts/test_inspect_ast.py`.
  - `poetry run python run_qa.py` passes with zero lint, format, typecheck, or test failures.

---

## II. HOW (Architecture & Implementation Plan)

### 1. Architectural Concept
- Build `scripts/inspect_ast.py` as a standalone script utilizing Python's built-in `ast` module and `inspect.cleandoc` for AST traversal, supplemented by `rope` for project-wide semantic analysis where needed.
- Return structured Markdown output that easily embeds into LLM contexts and human terminals alike.

### 2. File Artifacts & Changes
- `[NEW] scripts/inspect_ast.py` - Standalone AST Code Inspector CLI.
- `[NEW] tests/functional/scripts/test_inspect_ast.py` - Functional test suite for the CLI.
- `[NEW] .agents/skills/inspect-ast/SKILL.md` - Agent skill for targeted AST code queries.
- `[MODIFY] .agents/AGENTS.md` - Add reference to AST Inspector in Section 5/6.

---

## III. QA (Verification & Quality Gate)

### 1. Targeted Test Commands
- `poetry run pytest tests/functional/scripts/test_inspect_ast.py`

### 2. Full QA Gate Execution
- `poetry run python run_qa.py`
