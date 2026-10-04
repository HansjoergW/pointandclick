---
id: TASK-142
title: Implement Meta-Compliance Test for Tool Configurations Against Engineering Guidelines
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: Implement automated meta-compliance tests that verify tool configurations in pyproject.toml (e.g. Ruff rules, limits, Pyright modes) strictly enforce the checks declared as Type Tool in engineering guidelines.
tags: [task, compliance, guidelines, tooling, ruff, pyright, pyproject]
conversation_id: "fe9b5a1a-7146-4761-ba9f-c7359bb72811"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-142: Implement Meta-Compliance Test for Tool Configurations Against Engineering Guidelines

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Compliance Infrastructure)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cdda0bf7-2f45-4b2d-aba3-8ea7e602c0db`
  - **Design & Thought Log:** [TASK-142-thoughts.md](../../../scratch/TASK-142-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-142-logs.zip](./TASK-142-logs.zip) (Created during archiving)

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
Currently, `test_guideline_coverage.py` verifies that all guideline rules of `Type: Test` have corresponding compliance tests. However, guideline checks of `Type: Tool` (e.g. Ruff lint rules, complexity limits, max positional arguments, Pyright modes) are assumed to be active without automated verification. If a rule is omitted, commented out, or placed into `ignore` in `pyproject.toml`, the QA gate still passes while the guideline is silently unenforced.
The goal of this task is to implement an automated meta-compliance test (`tests/compliance/test_tool_config_compliance.py`) that audits the effective tool configurations in `pyproject.toml` against the requirements declared in the engineering guidelines.

### 2. Functional & Technical Acceptance Criteria
- [x] A new meta-compliance test `tests/compliance/test_tool_config_compliance.py` is implemented and decorated with `@pytest.mark.compliance`.
- [x] The test parses `pyproject.toml` using `tomllib` (Python standard library in 3.11+).
- [x] The test verifies that all mandatory Ruff rule sets, explicit lint rules, and thresholds configured for `Type: Tool` in `docs/engineering/guidelines/` are actively present in `[tool.ruff.lint.select]` and specific limit tables (e.g., `mccabe.max-complexity <= 12`, `pylint.max-positional-args = 0`, `pylint.max-branches <= 12`, `pylint.max-statements <= 50`, `pylint.max-nested-blocks <= 4`).
- [x] The test verifies that none of the mandatory rules are shadowed in `[tool.ruff.lint.ignore]` (or that any ignore exceptions are explicit and documented).
- [x] Outdated references in guidelines (e.g., legacy `mypy` mentions that were superseded by Pyright) are cleaned up or aligned with current tool stack.
- [x] The test runs quickly in-memory (<50ms) and is executed as part of `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Symbol Contracts:**
  - **WP1: Guideline Alignment & Typo Cleanup**
    - Clean up outdated tool references in `docs/engineering/guidelines/code/python_coding_guideline.md` (e.g. replace legacy `mypy` references with `pyright`).
  - **WP2: Meta-Compliance Test Implementation**
    - Implement `tests/compliance/test_tool_config_compliance.py`.
    - Function `test_ruff_lint_configuration_enforces_guideline_rules()`: Verifies `select`, `ignore`, and threshold limits (`max-complexity`, `max-positional-args`, `max-branches`, `max-statements`, `max-nested-blocks`, `preview = true` for `PLR1702`).
    - Function `test_ruff_format_configuration()`: Verifies `line-length = 120` and `quote-style = "double"`.
    - Function `test_pyright_configuration_present()`: Verifies Pyright configuration adheres to standard type checking.
  - **WP3: Test Index & QA Gate Verification**
    - Update test index (`scripts/update_test_index.py`).
    - Validate via `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Guidelines Alignment**
  - [MODIFY] [python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md): Updated CDE-PYT-002 reference from `mypy` to `pyright`.

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [NEW] [test_tool_config_compliance.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/test_tool_config_compliance.py): Created meta-compliance test suite auditing `pyproject.toml` tool configurations.
  - [MODIFY] [test_index.json](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/test_index.json): Synchronized test index with new compliance tests.

### 3. Execution Log / Notes
- Aligned `CDE-PYT-002` checklist reference with current project tooling (`poetry run pyright src/`).
- Added tests verifying Ruff lint select rulesets (`E, F, W, I, UP, B, SIM, RUF, PTH, verbose-raise, error-instead-of-exception, pytest-composite-assertion`), limits (`max-complexity <= 12`, `max-positional-args = 0`, `max-branches <= 12`, `max-statements <= 50`, `max-nested-blocks <= 4`), formatting (`line-length = 120`, `quote-style = "double"`), and Pyright setup.
- All checks pass cleanly in targeted execution (~110ms) and through full QA gate.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Targeted Test:** `poetry run pytest tests/compliance/test_tool_config_compliance.py`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Test is tagged with `@pytest.mark.compliance` and listed in test index.
- [x] No performance regression on QA runs.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (77.61s elapsed)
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
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-142-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Move task file to `docs/engineering/tasks/archive/`.
- [ ] Run test index update.
