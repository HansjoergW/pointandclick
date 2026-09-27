---
id: TASK-133
title: Enhance AST Inspection Tooling, Test Mapping and Agent Verification Ergonomics
type: task
status: UNDER_REVIEW
task_type: REFACTORING
description: Improve developer and agent efficiency tooling by adding symbol lookup and test-mapping capabilities to inspect-ast, resilient CLI aliases, and pre-flight validation to prevent common QA failures.
tags: [task, ast, tooling, inspect-ast, test-index, developer-ergonomics, efficiency]
conversation_id: "9df66d7d-1541-48e8-aa62-a4421caeda0c"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-133: Enhance AST Inspection Tooling, Test Mapping and Agent Verification Ergonomics

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `9df66d7d-1541-48e8-aa62-a4421caeda0c`
  - **Design & Thought Log:** [TASK-133-thoughts.md](../../../scratch/TASK-133-thoughts.md)
  - **Execution Logs Archive:** [TASK-133-logs.zip](./TASK-133-logs.zip)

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
The efficiency audit of [TASK-132](docs/engineering/tasks/archive/TASK-132-decouple-subsystems-and-coordinators-via-eventbus.md) revealed that while `inspect_ast.py` usage achieved a breakthrough (102 calls, reducing `view_file` to 35.1%), major friction points remain:
1. **CLI Ergonomics & Subcommand Failures:** Agents frequently attempted intuitive subcommands like `symbol` or lacked exact file paths, resulting in argparse errors and extra exploration steps.
2. **Untapped `test_index.json`:** Test index synchronization is automated, but the index was consulted 0 times because agents lacked a CLI tool to query tests for a given symbol or module.
3. **Avoidable QA Failures (47 failed commands in TASK-132):** Missing Google docstring `Args:` sections on new methods and minor line-count limit overruns (401 lines) repeatedly broke monolithic QA gate runs late in the task.

The goal of this task is to enhance `inspect_ast.py` with global symbol lookup and test-mapping capabilities, provide forgiving CLI aliases (`symbol`), and introduce a fast pre-flight lint/docstring validation mode in `run_qa.py` (or standalone script) to drastically cut feedback cycles.

### 2. Functional & Technical Acceptance Criteria
- [ ] `inspect_ast.py` supports a `symbol` subcommand (showing signature, docstring, line range, and public methods for a class or function).
- [ ] `inspect_ast.py` supports global symbol lookup (`inspect_ast.py find <symbol_name>` or `--find`) that automatically resolves the file path using `code_index.json`.
- [ ] `inspect_ast.py` supports querying `test_index.json` via a new subcommand `tests` (`inspect_ast.py tests <symbol_or_module>`) to instantly report all covering test cases and test files.
- [ ] `run_qa.py` supports a `--fast` (or `--preflight`) flag that runs static checks (Ruff, line lengths, docstring completeness, index sync) in under 3 seconds without spinning up the full graphical test suites.
- [ ] The `inspect-ast` skill documentation (`.agents/skills/inspect-ast/SKILL.md`) and `.agents/AGENTS.md` are updated with the enhanced query commands.
- [ ] Comprehensive unit tests in `tests/skills/test_inspect_ast.py` verify all new subcommands and flags.

### 3. Architecture & Design Specification (The "Design-Freeze")

- **Interface & CLI Changes:**
  - Update `.agents/skills/inspect-ast/scripts/inspect_ast.py`:
    - **Subcommand `symbol`:**
      `inspect_ast.py symbol <path_or_module> <symbol>` (and optional `--path` fallback or alias):
      Extracts signature, docstring, line range, and for classes: list of public/protected methods with line numbers.
    - **Subcommand `find`:**
      `inspect_ast.py find <symbol_name>`:
      Consults `docs/product/architecture/code_index.json`. If found, displays matching module path(s), layer, and summary. If `--inspect` or `--show` flag is supplied (or default single match), prints signature directly.
    - **Subcommand `tests`:**
      `inspect_ast.py tests <target_name>`:
      Consults `docs/product/architecture/test_index.json`. Matches `target_name` against test file paths, test case names, and mirrored unit test paths (e.g. `src/pacframework/foo/bar.py` -> `tests/functional/unit/foo/test_bar.py` or symbol matching in test cases). Returns covering test files and specific `test_*` functions.
  - Update `run_qa.py`:
    - Add `--preflight` (alias `--fast`) CLI flag.
    - When `--preflight` is passed:
      1. Run `auto_format_codebase()` (Ruff format & fix)
      2. Run `auto_update_code_index()` & `auto_update_test_index()`
      3. Run `Ruff Format Check (Framework)`
      4. Run `Ruff Lint Check (Framework)`
      5. Run `Pyright Type Check (Framework)`
      6. Run `Ruff Format Check (Demo Game)`
      7. Run `Ruff Lint Check (Demo Game)`
      8. Run `Pyright Type Check (Demo Game)`
      9. Skip Pytest suites (unit, functional, compliance, arcade views).
      10. Output execution time (<3s expected) and concise status summary.

- **Work Packages (Sequential Execution):**
  - **WP1: CLI Ergonomics & Global Symbol Lookup in `inspect_ast.py`**
    - Implement `find` and `symbol` commands in `inspect_ast.py`.
    - Add unit tests in `tests/skills/test_inspect_ast.py` covering `find` (with mock or actual code_index) and `symbol`.
  - **WP2: Test Mapping Subcommand (`tests`) in `inspect_ast.py`**
    - Implement `tests` command in `inspect_ast.py` resolving module paths or symbols to test files/cases via `test_index.json`.
    - Add unit tests in `tests/skills/test_inspect_ast.py`.
  - **WP3: Fast Pre-Flight Verification Mode in `run_qa.py`**
    - Add `--preflight` / `--fast` flag to `run_qa.py`.
    - Verify behavior and speed via `poetry run python run_qa.py --preflight`.
  - **WP4: Skill Documentation & Agent Constitution Sync**
    - Update `.agents/skills/inspect-ast/SKILL.md` with full usage examples for `symbol`, `find`, and `tests`.
    - Update `.agents/AGENTS.md` (Section 5 & Section 2) mentioning `--preflight` and new `inspect-ast` capabilities.
    - Run full QA gate: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Details & Real-Time Log)

### Real-Time Implementation Log
<!--
Log decisions, code changes, and commands executed in real-time.
-->
- [ ] WP1: CLI Ergonomics & Global Symbol Lookup in `inspect_ast.py`
- [ ] WP2: Test Mapping Subcommand (`tests`) in `inspect_ast.py`
- [ ] WP3: Fast Pre-Flight Verification Mode in `run_qa.py`
- [ ] WP4: Skill Documentation & Agent Constitution Sync

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/skills/test_inspect_ast.py -v`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All new subcommands documented in Google docstrings and skill instructions.
- [ ] Test coverage meets framework threshold requirements (>90%).

### 3. Test & Verification Output
```bash
# Output from run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-133-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Move completed task file to `docs/engineering/tasks/archive/`.
- [ ] Commit with message `docs(tasks): archive TASK-133 with session logs`.
