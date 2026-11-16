---
id: TASK-165
title: Fast Compliance Harness - Autofix Capabilities, Actionable Diagnostic Stream and Diff-Scoped Preflight
type: task
status: superseded
task_type: HARNESS_OPTIMIZATION
description: Enhance the compliance test harness with an automated fix engine (--autofix), a token-efficient diagnostic output stream, and git-diff scoped execution for instant preflight verification.
tags: [task, compliance, autofix, diagnostics, token-efficiency, git-diff, preflight, harness-optimization]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-165: Fast Compliance Harness - Autofix Capabilities, Actionable Diagnostic Stream and Diff-Scoped Preflight

## metadata
- **Status:** SUPERSEDED (by `tools/ase_compliance` and `tools/runqa`; not implemented)
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-165-logs.zip](./TASK-165-logs.zip) (Created during archiving)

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
Currently, when compliance rules fail, pytest prints multi-screen tracebacks and repeated assertion blocks, consuming hundreds of context tokens. Furthermore, developers or AI agents have to manually resolve trivial mechanical violations (such as missing `*` keyword separators, missing index synchronizations, or YAML flow sequence formatting), even though deterministic autofixes are possible. Finally, running the entire compliance suite across all files during preflight takes unnecessary time when only a handful of files were modified in the working copy.

The goal of this task is to:
1. Provide a standalone compliance runner / CLI command (e.g. `poetry run python run_qa.py --fix` or `poetry run python scripts/run_compliance.py --fix`) that can deterministically apply automatic fixes for safe mechanical compliance rules.
2. Unify compliance failure output into a dedicated, token-optimized single-pass diagnostic stream: clear violation summaries without pytest traceback noise, grouping violations by file and providing one-line actionable remedy commands.
3. Support git-diff scoped compliance runs (`--diff` / `--changed-only`), enabling `run_qa.py --preflight` to run code and document compliance checks solely against modified/staged files, bringing preflight execution down to a few seconds.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Autofix Engine (`--fix`):**
  - Implement deterministic autofixes for mechanical compliance rules where AST/regex transformation is safe (e.g., adding keyword-only `*` delimiter to function definitions lacking it, formatting YAML coordinate pairs to flow sequences `[x, y]`, updating index files, and updating standard TOML allowlists).
  - Can be invoked via `poetry run python run_qa.py --fix` and standalone `poetry run python scripts/run_compliance.py --fix`.
- [ ] **Token-Optimized Single-Pass Diagnostic Stream:**
  - Compliance test failures output a concise, structured report without repeated pytest boilerplate or frame traces:
    `[RULE-ID] path/to/file.py:line - Problem description -> Suggested Fix / Autofixable: Yes|No`
  - Output is printed once in an aggregated block, drastically saving LLM context tokens.
- [ ] **Diff-Scoped Execution (`--diff` / `--preflight`):**
  - Compliance check runners support `--diff` / `--changed-only` using `git diff --name-only` (staged and unstaged against HEAD).
  - In `run_qa.py --preflight`, code compliance tests only evaluate files modified in the current git working tree.
  - Falls back to full scan automatically if no git repository or `--all` is specified.
- [ ] **Quality & Verification:**
  - All existing compliance checks remain 100% accurate and pass cleanly in both full and diff-scoped modes.
  - Passes `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Architecture & Component Separation:**
  - `scripts/compliance_runner.py` (or `scripts/run_compliance.py`):
    - Core driver for executing compliance checks outside of or integrated with pytest.
    - Resolves changed files via `git status --porcelain` or `git diff --name-only HEAD`.
    - Formats concise diagnostic messages.
  - `src/pacframework/` remains untouched (developer harness only).
  - `tests/compliance/support/autofix_engine.py`:
    - Contains individual rule fixers:
      - `fix_keyword_only_def`: Inserts `*` after `self`/`cls` in functions with positional parameters.
      - `fix_yaml_coordinates`: Formats block sequences `- - 10\n - 20` into flow sequences `[10, 20]`.
  - Integration in `run_qa.py`:
    - Flags: `--fix` (runs ruff --fix + compliance autofixes), `--diff` (restricts checks to modified files).
- **Target Files & Symbol Contracts:**
  - *Module Size Pre-Flight Check:*
    - `run_qa.py`: Currently 662 LOC. To avoid growing further, move runner/autofix logic to `scripts/run_compliance.py` and invoke it from `run_qa.py`.
    - `scripts/run_compliance.py` (NEW): ~200-250 LOC.
    - `tests/compliance/support/autofix_engine.py` (NEW): ~150 LOC.
  - **WP1: Diff File Resolver & Diagnostic Reporter**
    - File: `scripts/run_compliance.py`
    - Implements git diff detection and single-pass token-efficient diagnostics output.
  - **WP2: Autofix Engine**
    - File: `tests/compliance/support/autofix_engine.py`
    - Implements safe mechanical transformations (e.g. YAML flow sequence formatting, keyword argument `*` insertion, allowlist registration).
  - **WP3: Integration into `run_qa.py` and Preflight**
    - Enable `--diff` and `--fix` in `run_qa.py`.
    - Speed up `run_qa.py --preflight` by evaluating changed files only.
  - **WP4: QA Gate & Verification**
    - Test autofix capabilities with unit tests in `tests/functional/unit/compliance/`.
    - Verify with `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] None (Applies to developer tooling and test harness)

#### Test & Script Code Changes
- [ ] **Runner & Autofix Engine**
  - [NEW] `scripts/run_compliance.py`
  - [NEW] `tests/compliance/support/autofix_engine.py`
  - [NEW] `tests/functional/unit/compliance/test_autofix_engine.py`
- [ ] **QA Integration**
  - [MODIFY] `run_qa.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/functional/unit/compliance/test_autofix_engine.py`
- [ ] **Diff Mode Check:** `poetry run python scripts/run_compliance.py --diff`
- [ ] **Autofix Dry-Run:** `poetry run python scripts/run_compliance.py --fix`
- [ ] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All new script and test files remain strictly $\le 400$ LOC.
- [ ] Diagnostic output contains no redundant traceback lines.

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-165-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
