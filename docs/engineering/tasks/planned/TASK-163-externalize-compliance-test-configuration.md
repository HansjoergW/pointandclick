---
id: TASK-163
title: Externalize Compliance Configuration and Streamline Keyword/Parameter Rules
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: Externalize hardcoded compliance test allowlists and whitelists (keyword-only calls, parameter encapsulation, etc.) into a dedicated configuration file and optimize check efficiency.
tags: [task, compliance, configuration, harness-optimization, toml]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-163: Externalize Compliance Configuration and Streamline Keyword/Parameter Rules

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-163-logs.zip](./TASK-163-logs.zip) (Created during archiving)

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
Currently, compliance rules such as `test_keyword_only_calls.py` (384 LOC, approaching the 400 LOC ceiling) and `test_parameter_encapsulation.py` maintain large hardcoded Python sets (`ALLOWED_BUILTINS`, `ALLOWED_METHODS`, `EXCLUDED_FUNCTION_NAMES`) directly within test code. Every time a new third-party method (Arcade, PySide6, Python standard library) or coordinate helper is introduced, developers and agents must modify test source code, inflating test files and risking compliance ceiling violations (`CDE-TST-011`).

The goal of this task is to externalize compliance exemptions, whitelists, and rule configurations into a structured configuration file (e.g. `tests/compliance/compliance_config.toml` or `pyproject.toml [tool.compliance]`), provide a lightweight loader helper, drastically reduce the LOC of `test_keyword_only_calls.py` (~100-150 LOC), and make the configuration more expressive, grouped (e.g., standard primitives, logging, PySide6/Qt, Arcade), and efficient to maintain.

### 2. Functional & Technical Acceptance Criteria
- [ ] Compliance exemptions and allowlists are stored in an external configuration file (`tests/compliance/compliance_config.toml` or configured in `pyproject.toml`) using Python standard library `tomllib` (Python 3.12+).
- [ ] `test_keyword_only_calls.py` loads `allowed_builtins` and categorized `allowed_methods` (e.g., logging, strings, arcade, qt) from the external config, reducing its size well below 200 LOC (far below the 400 LOC ceiling).
- [ ] `test_parameter_encapsulation.py` loads `excluded_function_names` and coordinate parameter sets from the external config instead of hardcoded lists.
- [ ] The configuration schema is cleanly structured, documented, and validates that configuration entries are non-empty and well-formed.
- [ ] Failure messages emitted when a violation occurs explicitly direct developers/agents to update the external config file rather than editing test code.
- [ ] All compliance checks and existing test suites pass cleanly via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Configuration Format & Location:**
  - File: `tests/compliance/compliance_config.toml`.
  - Sections:
    - `[keyword_only_calls]`: `allowed_builtins = [...]`
    - `[keyword_only_calls.allowed_methods]`: Grouped tables or lists (e.g., `builtins_and_primitives`, `logging`, `string_and_regex`, `pyside6`, `arcade`, `pathlib_and_io`).
    - `[parameter_encapsulation]`: `excluded_function_names = [...]`
- **Config Loader Helper:**
  - File: `tests/compliance/config.py` (or `support/compliance_config.py`).
  - Implements cached loading via `tomllib.loads` or `tomllib.load` reading `tests/compliance/compliance_config.toml`.
  - Provides typed dataclass / accessors: e.g., `get_keyword_only_config() -> tuple[set[str], set[str]]` and `get_parameter_encapsulation_config() -> set[str]`.
- **Target Files & Symbol Contracts:**
  - *Module Size Pre-Flight Check:*
    - `tests/compliance/code/test_keyword_only_calls.py`: Currently 384 LOC. After moving ~250 lines of data to TOML, it will be ~100-120 LOC.
    - `tests/compliance/code/test_parameter_encapsulation.py`: Currently 92 LOC.
    - `tests/compliance/support/config_loader.py` (NEW): ~40-60 LOC.
  - **WP1: Configuration Schema & Loader**
    - File: `tests/compliance/compliance_config.toml` (External definitions)
    - File: `tests/compliance/support/config_loader.py` (Typed cached loader using `tomllib`)
    - Tests: `tests/functional/unit/compliance/test_compliance_config_loader.py`
  - **WP2: Refactor Compliance Tests**
    - File: `tests/compliance/code/test_keyword_only_calls.py`
    - File: `tests/compliance/code/test_parameter_encapsulation.py`
    - Updates failure messages to point to `tests/compliance/compliance_config.toml`.
  - **WP3: Quality Gate & Verification**
    - Run full verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] None (Applies to test harness & developer tooling)

#### Test Code Changes (New & Modified Tests)
- [ ] **Compliance Configuration & Loader**
  - [NEW] `tests/compliance/compliance_config.toml`
  - [NEW] `tests/compliance/support/config_loader.py`
  - [NEW] `tests/functional/unit/compliance/test_compliance_config_loader.py`
- [ ] **Compliance Tests Refactored**
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/code/test_parameter_encapsulation.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/compliance/code/test_keyword_only_calls.py tests/compliance/code/test_parameter_encapsulation.py`
- [ ] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] `tests/compliance/code/test_keyword_only_calls.py` LOC $\le 400$ (target $\le 150$).
- [ ] All compliance tests pass without hardcoded exclusions in Python code.

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-163-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
