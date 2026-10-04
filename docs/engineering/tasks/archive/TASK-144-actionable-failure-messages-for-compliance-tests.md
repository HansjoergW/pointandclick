---
id: TASK-144
title: Actionable Failure Messages for Core Compliance Tests & Dedicated Compliance QA Output Parsing
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: Improve developer and agent ergonomics by transforming compliance test assertion errors into self-contained, actionable guidance (including rule IDs, failing file/line, and exact fix instructions) and introducing dedicated compliance vs functional test failure output parsing in run_qa.py.
tags: [task, compliance, run-qa, ergonomics, docstring, keyword-only, parameter-encapsulation]
conversation_id: "529879df-1ca5-4a6e-9eb2-d4f6c7d5541d"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-144: Actionable Failure Messages for Core Compliance Tests & Dedicated Compliance QA Output Parsing

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `529879df-1ca5-4a6e-9eb2-d4f6c7d5541d`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-144-logs.zip](./TASK-144-logs.zip)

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
When compliance tests fail during development, agents and developers currently waste excessive tokens and roundtrips inspecting test implementations (e.g. 12x `view_file` on `test_keyword_only_calls.py` and 9x on `test_docstring_completeness.py` in TASK-143) to understand why an assertion failed or which whitelist/format was expected.
This task:
1. Re-engineers failure output of core AST compliance tests to format violation messages as structured, self-contained, and actionable instructions (`[RULE-ID] target:line - Problem: ... - Fix: ...`).
2. Separates the generic `parse_pytest_output` in `run_qa.py` into distinct functional test failure parsing and compliance test failure parsing, ensuring compliance failures present clear violation tables/instructions without boilerplate pytest frame dumps.

### 2. Functional & Technical Acceptance Criteria
- [x] Core compliance tests format every violation with rule ID, location (`file:line`), description of problem, and concrete fix instruction:
  - `tests/compliance/code/test_docstring_completeness.py` (Google docstring Args/Returns formatting, exact expected indent, decorator exemptions)
  - `tests/compliance/code/test_keyword_only_calls.py` (Keyword-only policy, external third-party whitelist mechanism vs. missing kwarg in src)
  - `tests/compliance/code/test_parameter_encapsulation.py` (Parameter threshold, dataclass/DTO suggestion)
- [x] `run_qa.py` provides separate parsing functions:
  - `parse_pytest_functional_output`: focuses on test assertions, diffs, exceptions, and failure frames.
  - `parse_pytest_compliance_output`: specifically extracts and highlights rule violations, file locations, and prescriptive fix instructions while stripping pytest assertion boilerplate.
- [x] Verification via `poetry run python run_qa.py` passes 100% with no regressions.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Structured Violation Format
All AST-based compliance tests report violations using a standardized multi-line string or formatter:
```text
[<RULE-ID>] <relative_path>:<lineno> in '<symbol_name>'
  Problem: <concise statement of violation>
  Fix:     <concrete action to fix in source code or whitelist>
```

#### B. Dedicated Parser in `run_qa.py`
In `run_qa.py`:
- `parse_pytest_functional_output(raw: str) -> str`: Retains existing pytest traceback filtering, assertion lines, and test summaries for functional/integration tests.
- `parse_pytest_compliance_output(raw: str) -> str`: Targets compliance-specific output patterns (extracting rule blocks, summary of broken rules, actionable fix guidelines) and eliminates standard pytest frame trees (`> ... E ...`).
- Route in `run_check`: If check name contains `"compliance"` (e.g. `"Pytest Compliance (Framework)"` or `"Pytest Compliance (Demo Game)"`), invoke `parse_pytest_compliance_output`.

#### C. Work Packages
- **WP1: Enrich Core AST Code Compliance Tests**
  - Targets:
    - `tests/compliance/code/test_docstring_completeness.py`
    - `tests/compliance/code/test_keyword_only_calls.py`
    - `tests/compliance/code/test_parameter_encapsulation.py`
- **WP2: Dedicated Output Parsers in `run_qa.py`**
  - Targets:
    - `run_qa.py` (`parse_pytest_functional_output`, `parse_pytest_compliance_output`, routing in `run_check`)
    - `tests/scripts/test_run_qa.py` (Unit tests for parsers)
- **WP3: Verification & Quality Gate**
  - Run `poetry run python run_qa.py` to ensure all tests pass and diagnostics are verified.

---

## II. HOW (Execution & Implementation Log)

### 1. Pre-Flight Verification
- Clean workspace check: `git status --porcelain`
- Branch: `feat/task-144-actionable-compliance-messages`

### 2. Implementation Steps
- [x] WP1: Enrich AST compliance tests with structured actionable error messages.
- [x] WP2: Introduce `parse_pytest_compliance_output` in `run_qa.py` and route appropriately.
- [x] WP3: Add parser unit tests in `tests/scripts/test_run_qa.py`.

### 3. Execution Log / Notes
- **WP1 Executed:**
  - Updated [test_docstring_completeness.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_docstring_completeness.py) with structured `[CDE-PYT-016]` tags, explicit missing arguments lists, 4-space indent guidance, and returns section templates.
  - Updated [test_keyword_only_calls.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_keyword_only_calls.py) with structured `[CDE-PYT-007]` tags, actionable fix guidance separating keyword argument caller fixes from third-party `ALLOWED_METHODS` whitelist additions.
  - Updated [test_parameter_encapsulation.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_parameter_encapsulation.py) with structured `[CDE-PYT-008]` tags, actionable instructions to encapsulate coordinate/dimension pairs into `Point` / `Dimension` or whitelist third-party event handlers in `EXCLUDED_FUNCTION_NAMES`.
- **WP2 Executed:**
  - Implemented `parse_pytest_compliance_output` in [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py) stripping pytest internal frame overhead while highlighting rule violation blocks and failed check names.
  - Renamed generic functional parser to `parse_pytest_functional_output`, maintaining `parse_pytest_output` as backwards compatibility alias.
  - Updated `run_check` router in `run_qa.py` to dispatch checks containing `"compliance"` to `parse_pytest_compliance_output`.
  - Added full test coverage for both parsers in [test_run_qa.py](file:///c:/ieu/projects/pointAndClick/tests/scripts/test_run_qa.py).
- **WP3 Executed:**
  - Preflight checks (`run_qa.py --preflight`) completed with 100% pass across Ruff format, Ruff lint, and Pyright.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run pytest tests/compliance/code/`
- [x] `poetry run pytest tests/scripts/test_run_qa.py`
- [x] `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All compliance checks pass.
- [x] Coverage remains >90%.

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
========================================================================
  SUMMARY (73.46s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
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
- [ ] Zip execution log to `TASK-144-logs.zip`.
- [ ] Finalize task and update index.
