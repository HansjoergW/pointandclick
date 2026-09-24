---
id: TASK-123
title: Implement Standalone AST Code Inspector CLI and Agent Skill
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Build a standalone developer CLI script (scripts/inspect_ast.py) using Python's AST and Rope to inspect symbol signatures, bodies, call-hierarchies, and references without reading full source files, backed by an agent skill (.agents/skills/inspect-ast/).
tags: [task, ast, tooling, inspect-ast, token-efficiency, agent-efficiency]
conversation_id: "f843e116-f4e1-4beb-98fb-42885bc2dfb9"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_code_guideline.md
---

# TASK-123: Implement Standalone AST Code Inspector CLI and Agent Skill

## metadata
- **Status:** IN_PROGRESS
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

This task is structured into three clear Work Packages (WPs):
- **WP 1: AST Local Inspection (`signature` & `body`) + CLI Foundation:** Fast, deterministic extraction of signatures, parameter types, return types, docstrings, and exact source code slices using Python's built-in AST.
- **WP 2: Structural & Semantic Analysis (`subclasses` & `callers`):** Project-wide AST traversal for discovering class hierarchies (`subclasses`) and call-site usages (`callers`) utilizing AST visitation and `rope`.
- **WP 3: Integration (Skill, Agent Constitution & QA):** Dedicated agent skill (`.agents/skills/inspect-ast/SKILL.md`), guidance in `.agents/AGENTS.md`, and comprehensive verification via the full QA pipeline.

### 2. Functional & Technical Acceptance Criteria

#### WP 1: AST Local Inspection (`signature` & `body`)
- [x] **CLI Infrastructure:**
  - Standalone executable CLI script `scripts/inspect_ast.py` with clean subcommand architecture and `--help`.
  - Enforces Zero Positional Arguments policy internally (keyword-only calls `*`).
  - Formats output deterministically as clean Markdown (with syntax fencing and line range anchors `[L<start>-L<end>]`).
- [x] **Subcommand `signature`:**
  - `poetry run python scripts/inspect_ast.py signature <file_path> <symbol_name>`
  - Extracts class, function, or method signatures including full type annotations and docstring, omitting the function body.
  - Returns clear error exit code (e.g. exit 1) with descriptive error if symbol is not found.
- [x] **Subcommand `body`:**
  - `poetry run python scripts/inspect_ast.py body <file_path> <symbol_name>`
  - Extracts exact source lines with line number prefix or range metadata `[L<start>-L<end>]`.
- [x] **Unit Tests (WP 1):**
  - Comprehensive unit tests in `tests/functional/scripts/test_inspect_ast.py` covering signatures, methods, nested functions, docstrings, and not-found scenarios.

#### WP 2: Structural & Semantic Analysis (`subclasses` & `callers`)
- [x] **Subcommand `subclasses`:**
  - `poetry run python scripts/inspect_ast.py subclasses <base_class> [--path PATH]`
  - Scans Python files under the specified directory path (defaults to workspace `src/` and `demo_game/src/`) and returns all classes inheriting from `<base_class>` with their file paths and line numbers.
- [x] **Subcommand `callers`:**
  - `poetry run python scripts/inspect_ast.py callers <symbol_name> [--path PATH]`
  - Identifies call sites/references across the specified codebase directory using AST call node visitation and semantic resolution.
- [x] **Unit Tests (WP 2):**
  - Tests covering inheritance hierarchy discovery and caller detection across multi-file test fixture structures.

#### WP 3: Integration (Skill, Agent Constitution & QA)
- [x] **Skill Definition:**
  - Create `.agents/skills/inspect-ast/SKILL.md` detailing invocation workflows, CLI examples, and directives to prefer `inspect_ast.py` before `view_file` when locating symbol logic.
- [x] **Constitution & Guidelines Update:**
  - Update `.agents/AGENTS.md` (Section 5 / Token & Tool Efficiency) referencing `scripts/inspect_ast.py` and `inspect-ast` skill.
- [x] **Quality Assurance:**
  - Pass full test suite and quality gates: `poetry run python run_qa.py` (Ruff format, Ruff lint, Pyright, Pytest >90% coverage).

---

## II. HOW (Architecture & Implementation Plan)

### 1. Architectural Concept
- Build `scripts/inspect_ast.py` as an independent developer tool utilizing Python's `ast` standard library, `inspect.cleandoc` for docstrings, and `rope` for project-wide semantic analysis.
- Structured into modular helper functions with strict typing and keyword-only arguments.
- Markdown-native terminal output for optimal readability in both human shells and LLM context windows.

### 2. Work Packages Breakdown
- **Work Package 1 (WP 1): AST Local Inspection & CLI Core** [COMPLETED]
  - Setup CLI runner in `scripts/inspect_ast.py`.
  - Implemented `_resolve_file_path`, `_find_method_in_class`, and `_find_symbol_node` for top-level functions, classes, and class methods.
  - Implemented `_format_signature_header` preserving complete multi-line keyword-only argument signatures and return annotations.
  - Implemented `get_signature_markdown` and `get_body_markdown` outputting clean Markdown blocks with line anchors `[L<start>-L<end>]`.
  - Created functional test suite in `tests/functional/scripts/test_inspect_ast.py` verifying signatures, methods, bodies, and missing symbol errors.
- **Work Package 2 (WP 2): Structural & Cross-File Symbol Analysis** [COMPLETED]
  - Implemented `_matches_base_name` and `_find_subclasses_in_tree` supporting direct and attribute-qualified base class matching.
  - Implemented `find_subclasses_markdown` scanning files with deterministic Markdown report formatting.
  - Implemented `_matches_call_target` and `find_callers_markdown` identifying AST `Call` sites with line numbers and trimmed code snippets across files.
  - Extended CLI with `subclasses` and `callers` subcommands with configurable `--path`.
  - Added multi-file fixture functional tests in `tests/functional/scripts/test_inspect_ast.py`.
- **Work Package 3 (WP 3): Skill Creation, Constitution Alignment & QA Gate** [COMPLETED]
  - Authored `.agents/skills/inspect-ast/SKILL.md` with complete CLI reference and token efficiency guidelines.
  - Updated `.agents/AGENTS.md` (Section 5 / AST-First Symbol Inspection directive).
  - Executed `scripts/update_test_index.py` ensuring index synchronization.
  - Executed full QA verification via `run_qa.py`.

### 3. File Artifacts & Changes
- `[NEW] scripts/inspect_ast.py` - Standalone AST Code Inspector CLI.
- `[NEW] tests/functional/scripts/test_inspect_ast.py` - Functional test suite for the CLI.
- `[NEW] .agents/skills/inspect-ast/SKILL.md` - Agent skill for targeted AST code queries.
- `[MODIFY] .agents/AGENTS.md` - Add reference to AST Inspector in Section 5/6.
- `[MODIFY] docs/product/architecture/test_index.json` - Synced test index with new tests.

---

## III. QA (Verification & Quality Gate)

### 1. Targeted Test Commands
- `poetry run pytest tests/functional/scripts/test_inspect_ast.py` -> 7 passed in 1.38s.

### 2. Full QA Gate Execution
- `poetry run python run_qa.py` -> PASSED (All 10 checks passed: Ruff format, Ruff lint, Pyright, Pytest functional & compliance for framework and demo game).


