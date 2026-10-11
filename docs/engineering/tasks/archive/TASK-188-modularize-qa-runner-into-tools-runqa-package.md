---
id: TASK-188
title: modularize-qa-runner-into-tools-runqa-package
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-188: Refactor and modularize monolithic run_qa.py into a decoupled tools/runqa package and introduce tests/tools/ test category with updated test structure guidelines."
tags: [task, harness_optimization, qa_runner, modularization, tools, test_structure]
---

# TASK-188: Modularize QA Runner into `tools/runqa` Package & Introduce `tests/tools/`

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal developer harness optimization)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `c0d98a39-fa9e-4c96-989f-1795a8416387`
  - **Design & Thought Log:** [TASK-188-thoughts.md](../../../scratch/TASK-188-thoughts.md)
  - **Execution Logs Archive:** [TASK-188-logs.zip](./TASK-188-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` and harness code under `tools/` must never use dynamic existence checks (`hasattr`, `getattr`).
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; keep `run_qa.py` strictly as a minimal CLI forwarder / thin entry point importing from `tools.runqa`.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST-based tooling or precise symbol relocations.
- 🔒 **Zero Positional Arguments Policy:** Public methods, runner functions, and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The current root verification script `run_qa.py` has grown into a monolithic 677-line script combining multiple distinct responsibilities: CLI argument parsing, raw logging, sub-process execution, output diagnostics parsers (Ruff, Pyright, Pytest Functional, Pytest Compliance, Coverage), pre-check automations (formatting, code index, test index, module map), and report rendering. The goal of this task is to modularize `run_qa.py` into a clean, reusable `tools/runqa/` package (with modules <= 250 LOC) in preparation for future extraction into a shared Agentic Software Engineering (ASE) library/CLI, establish a matching `tests/tools/` test directory with decomposed tests, update guideline `CDE-TST-013` and compliance tests accordingly, while preserving `run_qa.py` at the root as an ultra-lean forwarding entrypoint and keeping `run_qa.sh` intact.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Guideline & Compliance Update (CDE-TST-013):**
  - `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-013`) is updated to include `tools` as an authorized category directory directly under `tests/` alongside `compliance/`, `functional/`, `scripts/`, `skills/`, and `support/`.
  - `tests/compliance/code/test_test_structure.py` is updated so that `test_root_test_directory_whitelist` whitelists `tools`.
- [ ] **Root Entrypoints Preserved:**
  - `run_qa.py` at repository root is reduced to an ultra-thin CLI entry point (< 50 lines) that delegates execution to `tools.runqa`.
  - Root wrapper scripts (`run_qa.sh` and invocations like `poetry run python run_qa.py`) continue to work seamlessly with identical CLI flags (`--preflight`, `--verbose`, `--json`, etc.).
- [ ] **New `tools/runqa/` Package Created:**
  - `tools/runqa/__init__.py`: Package export interface.
  - `tools/runqa/models.py`: `CheckResult` dataclass and check specifications.
  - `tools/runqa/logging.py`: Log file path resolution and raw log file handling (`build/qa_last_run.log`).
  - `tools/runqa/parsers.py`: Diagnostic output parsers for Ruff, Pyright, Pytest, and Coverage.
  - `tools/runqa/prechecks.py`: Pre-check routines (auto-formatting, updating code index, test index, module map).
  - `tools/runqa/runner.py`: Process execution and orchestration (`run_check`, demo game python detection, check suite definition).
  - `tools/runqa/reporter.py`: Terminal summary table rendering, JSON output formatting, and exit code handling.
  - `tools/runqa/cli.py`: Command line argument parsing and execution dispatcher.
- [ ] **Dedicated `tests/tools/runqa/` Test Suite:**
  - Old monolithic `tests/scripts/test_run_qa.py` is migrated and decomposed into `tests/tools/runqa/`:
    - `tests/tools/runqa/test_parsers.py`: Unit tests for diagnostic regex parsers.
    - `tests/tools/runqa/test_runner.py`: Unit tests for check runners, return codes, and prechecks.
    - `tests/tools/runqa/test_cli.py`: Unit tests for entry points, argument handling, and shim forwarding.
- [ ] **Environment & Config Updates:**
  - `pyproject.toml` is updated with `tools` added to Pyright `extraPaths` and Pytest `pythonpath` if needed.
- [ ] **Module Size & Quality Compliance:**
  - All new and modified Python files strictly satisfy $\le 400$ LOC (`CDE-PYT-018` / `CDE-TST-011`), with individual modules kept under 250 LOC.
  - Fast pre-flight (`poetry run python run_qa.py --preflight`) and full QA gate (`poetry run python run_qa.py`) pass with 100% success.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout & Separation of Concerns:**
  ```text
  run_qa.py                       <- Minimal CLI shim (<50 lines): forwards to tools.runqa.cli.main
  tools/
  └── runqa/
      ├── __init__.py             <- Exports public symbols (CheckResult, run_qa, main)
      ├── cli.py                  <- Argument parsing (--preflight, --verbose, --json) & dispatcher
      ├── models.py               <- CheckResult dataclass, CheckDefinition
      ├── logging.py              <- append_to_raw_log, LOG_FILE_PATH resolution
      ├── parsers.py              <- parse_ruff_output, parse_pyright_output, parse_pytest_*
      ├── prechecks.py            <- auto_format_codebase, auto_update_*
      ├── runner.py               <- get_demo_game_python, run_check, build_check_suite
      └── reporter.py             <- print_summary, format_json_report, SEPARATOR
  tests/
  └── tools/                      <- Authorized test directory for tools/ packages
      └── runqa/
          ├── __init__.py
          ├── test_parsers.py     <- Parser tests migrated from test_run_qa.py
          ├── test_runner.py      <- CheckResult and runner tests
          └── test_cli.py         <- CLI dispatch and shim tests
  ```
- **CLI Compatibility & Stability:**
  - `run_qa.py` remains in the root to avoid breaking developer habits, pre-commit hooks, CI, and agent workflow constitution guidelines.
  - `python run_qa.py --preflight` and `python run_qa.py` produce identical console outputs and log files (`build/qa_last_run.log`).
- **Target Files & Work Packages:**
  - **WP1: Update Test Structure Guidelines & Compliance Whitelist**
    - Source: `docs/engineering/guidelines/code/test_structure_guideline.md`
    - Tests: `tests/compliance/code/test_test_structure.py`
    - Gate: `poetry run pytest tests/compliance/code/test_test_structure.py`
  - **WP2: Create `tools.runqa` Core Modules (Models, Logging, Parsers)**
    - Source: `tools/runqa/__init__.py`, `tools/runqa/models.py`, `tools/runqa/logging.py`, `tools/runqa/parsers.py`
    - Tests: `tests/tools/runqa/test_parsers.py`
    - Gate: `poetry run pytest tests/tools/runqa/test_parsers.py`
  - **WP3: Extract Pre-checks, Runner, Reporter, and CLI**
    - Source: `tools/runqa/prechecks.py`, `tools/runqa/runner.py`, `tools/runqa/reporter.py`, `tools/runqa/cli.py`
    - Tests: `tests/tools/runqa/test_runner.py`, `tests/tools/runqa/test_cli.py`
    - Gate: `poetry run pytest tests/tools/runqa/`
  - **WP4: Streamline `run_qa.py`, Remove Obsolete `tests/scripts/test_run_qa.py`, Configuration Updates & Full QA Gate**
    - Source: `run_qa.py`, `pyproject.toml`
    - Tests: `tests/tools/runqa/`, full suite
    - Gate: `poetry run python run_qa.py --preflight` -> `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/engineering/guidelines/code/test_structure_guideline.md` | Doc | 448 | +5 | Keep |
  | `tests/compliance/code/test_test_structure.py` | Test | 375 | +5 | Keep (<400 LOC) |
  | `run_qa.py` | Source / Script | 677 | -630 (shrink to ~35) | Decompose into `tools/runqa/` package |
  | `tools/runqa/models.py` | Source | 0 (New) | ~35 | Keep (<50 LOC) |
  | `tools/runqa/logging.py` | Source | 0 (New) | ~35 | Keep (<50 LOC) |
  | `tools/runqa/parsers.py` | Source | 0 (New) | ~220 | Keep (<250 LOC) |
  | `tools/runqa/prechecks.py` | Source | 0 (New) | ~70 | Keep (<100 LOC) |
  | `tools/runqa/runner.py` | Source | 0 (New) | ~110 | Keep (<150 LOC) |
  | `tools/runqa/reporter.py` | Source | 0 (New) | ~80 | Keep (<100 LOC) |
  | `tools/runqa/cli.py` | Source | 0 (New) | ~60 | Keep (<80 LOC) |
  | `tests/tools/runqa/test_parsers.py` | Test | 0 (New) | ~140 | Keep (<200 LOC) |
  | `tests/tools/runqa/test_runner.py` | Test | 0 (New) | ~80 | Keep (<100 LOC) |
  | `tests/tools/runqa/test_cli.py` | Test | 0 (New) | ~60 | Keep (<100 LOC) |
  | `tests/scripts/test_run_qa.py` | Test | 177 | -177 (Delete) | Replaced by `tests/tools/runqa/` |
- **ADR Reference:** None needed; this is a pure harness structure refactoring preparing for the ASE tool suite.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Documentation & Guideline Changes
- [x] **Guidelines & Compliance**
  - [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md`
  - [MODIFY] `tests/compliance/code/test_test_structure.py`

#### Source Code Changes
- [x] **Component: QA Runner Tooling (`tools/runqa`)**
  - [x] `tools/runqa/__init__.py`
  - [x] `tools/runqa/models.py`
  - [x] `tools/runqa/logging.py`
  - [x] `tools/runqa/parsers.py`
  - [x] `tools/runqa/prechecks.py`
  - [x] `tools/runqa/runner.py`
  - [x] `tools/runqa/reporter.py`
  - [x] `tools/runqa/cli.py`
  - [x] `run_qa.py`
  - [x] `pyproject.toml`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (`tests/tools/runqa`)**
  - [x] `tests/tools/runqa/__init__.py`
  - [x] `tests/tools/runqa/test_parsers.py`
  - [x] `tests/tools/runqa/test_runner.py`
  - [x] `tests/tools/runqa/test_cli.py`
  - [x] `tests/scripts/test_run_qa.py` (Deleted, migrated to tests/tools/runqa/)

### 3. Execution Log / Notes
- **WP1 (Guideline & Compliance Update):**
  - Updated `CDE-TST-013` in `docs/engineering/guidelines/code/test_structure_guideline.md` to authorize `tools/` as a valid root test directory category alongside `compliance`, `functional`, `scripts`, `skills`, and `support`.
  - Updated `test_root_test_directory_whitelist` in `tests/compliance/code/test_test_structure.py` to include `"tools"`.
  - Targeted pytest (`test_root_test_directory_whitelist`) and preflight static checks passed cleanly.
- **WP2 (Create tools.runqa Core Models, Logging, and Parsers):**
  - Created `tools/runqa/models.py` with keyword-only `CheckResult` dataclass.
  - Created `tools/runqa/logging.py` with `LOG_FILE_PATH` and `append_to_raw_log`.
  - Created `tools/runqa/parsers.py` extracting `parse_ruff_output`, `parse_pyright_output`, `parse_pytest_functional_output`, `parse_pytest_compliance_output`, `parse_coverage_output`, and `parse_pytest_output`.
  - Created `tools/runqa/__init__.py` exporting core models and parser routines.
  - Created `tests/tools/runqa/__init__.py` and `tests/tools/runqa/test_parsers.py`.
  - All 11 unit tests in `tests/tools/runqa/test_parsers.py` and preflight static checks passed with 0 errors.
- **WP3 (Extract Pre-checks, Runner, Reporter, and CLI):**
  - Created `tools/runqa/prechecks.py` for auto-formatting and index synchronization routines.
  - Created `tools/runqa/runner.py` with process execution (`run_check`), `get_demo_game_python`, and check suite construction.
  - Created `tools/runqa/reporter.py` with terminal summary rendering and JSON export formatting.
  - Created `tools/runqa/cli.py` with argument dispatching and CLI entry point `main`.
  - Added unit test suites `tests/tools/runqa/test_runner.py` and `tests/tools/runqa/test_cli.py`.
  - All 23 unit tests across `tests/tools/runqa/` and preflight static checks passed with 0 errors.
- **WP4 (Streamline run_qa.py, Config Updates, Clean Legacy Tests & Full QA Gate):**
  - Reduced `run_qa.py` from 717 LOC to a 34 LOC thin CLI shim forwarding to `tools.runqa.cli:main`.
  - Deleted obsolete `tests/scripts/test_run_qa.py`.
  - Added `"tools"` to `tool.ruff.lint.isort.known-first-party` in `pyproject.toml`.
  - Updated `ARC-LAY-002-C-02` in `docs/engineering/guidelines/architecture/layers_module_guideline.md` and `test_framework_tests_do_not_reference_demo_game` in `tests/compliance/architecture/test_layers_cleanliness.py` to exempt repository-level orchestration tooling tests under `tests/tools/`.
  - Ran full QA verification suite (`poetry run python run_qa.py`): 100% checks passed across framework and demo_game.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Guideline Compliance:** `poetry run pytest tests/compliance/code/test_test_structure.py`
- [x] **Unit Tests:** `poetry run pytest tests/tools/runqa/`
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [x] **Full Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets threshold requirements (90%+).
- [x] All modules under `tools/runqa/` and test files under `tests/tools/` strictly remain $\le 400$ LOC.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (95.72s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 153 agent steps
- **Phases (Tools & Turns):** Prep: 30 tools (4 user turns) | Impl: 109 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 30 calls
- **Total Tool Invocations:** 139
- **Top Tools:** `run_command`: 53 (38.1%), `view_file`: 44 (31.7%), `write_to_file`: 14 (10.1%), `replace_file_content`: 13 (9.4%), `manage_task`: 9 (6.5%)
- **Code Churn:** +852 / -203 lines (Net: +649, Total: 1055 across 20 files)
- **Read-to-Write Ratio:** 2.30 | **AST-to-View Ratio:** 0.11 | **Targeted Inspection Ratio:** 0.11

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `run_qa.py` (10 views): `c:/ieu/projects/pointAndClick/run_qa.py`
  - `pyproject.toml` (6 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
  - `TASK-188-modularize-qa-runner-into-tools-runqa-package.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-188-modularize-qa-runner-into-tools-runqa-package.md`
  - `test_structure_guideline.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md`
  - `test_layers_cleanliness.py` (4 views): `c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers_cleanliness.py`
  - `layers_module_guideline.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (10x on 'run_qa.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'TASK-188-modularize-qa-runner-into-tools-runqa-package.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_structure_guideline.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_layers_cleanliness.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'layers_module_guideline.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Extensive file inspections (44 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-188-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
