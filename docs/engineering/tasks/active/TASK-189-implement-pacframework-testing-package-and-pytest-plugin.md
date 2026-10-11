---
id: TASK-189
title: implement-pacframework-testing-package-and-pytest-plugin
type: task
status: IN_PROGRESS
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-189: Establish reusable pacframework.testing validation library and zero-boilerplate pytest plugin for game projects."
tags: [task, feature_implementation, testing, pytest_plugin, validation, game_compliance]
---

# TASK-189: Implement `pacframework.testing` Validation Package & Pytest Plugin

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None (Framework capability & testing infrastructure)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md), [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `6aae51bf-6e47-4ea4-becd-1fb402fe925a`
  - **Design & Thought Log:** [TASK-189-thoughts.md](../../../scratch/TASK-189-thoughts.md)
  - **Execution Logs Archive:** [TASK-189-logs.zip](./TASK-189-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production and testing code must never use dynamic existence checks (`hasattr`, `getattr`).
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace duplicated test logic in `demo_game/tests/compliance/` by enabling the pytest plugin.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST-based tooling or precise symbol relocations.
- 🔒 **Zero Positional Arguments Policy:** Public methods, validator functions, and plugin hooks must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, adventure game compliance tests (such as validating i18n translation key parity, item narrative variable duality according to DR-006, ink knots references, and asset catalog validity) reside as duplicated boilerplate tests inside `demo_game/tests/compliance/`. The goal of this task is to enhance `pacframework.testing` with a comprehensive set of game asset validators and provide a built-in `pacframework.testing.pytest_plugin` registered via entry points. Any game built with `pacframework` can then activate these checks with zero boilerplate test code (via Option A automatic test collection when a PAC game configuration is detected), while `demo_game` tests are streamlined to verify this plugin in action.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Core Validator Library in `pacframework.testing`:**
  - `validate_i18n_parity`: Validates that all configured languages contain 100% translation key parity with the default language.
  - `validate_item_narrative_duality`: Validates that all items in `items.yaml` start with `item.` and have a matching `item_<id>` story variable declared in `main_story.json` (DR-006).
  - `validate_ink_knots`: Validates that all `ink_knot:` action targets in scene YAML/JSON files exist in the compiled story.
  - `validate_asset_catalog`: Validates that the game asset catalog matches schema constraints.
  - `validate_game_config_paths`: Validates that all paths referenced in `game_config.yaml` exist.
- [ ] **Pytest Plugin Implementation (`pacframework.testing.pytest_plugin` - Option A: Zero-Boilerplate Auto-Collection):**
  - Implements standard pytest collection hooks (`pytest_collect_file` returning a custom `pytest.File` / `pytest.Item` collector or dynamic generation during session start) when a PAC game configuration (`game_config.yaml` or `game_config.json`) is discovered in or above the test root.
  - Auto-generates the compliance tests without requiring any test `.py` file inside the game repository:
    1. `test_game_config_paths` (`DOC-CFG-001`)
    2. `test_i18n_parity` (`I18N-PAR-001`)
    3. `test_item_narrative_compliance` (`CDE-ITM-001-C-01`)
    4. `test_ink_knots` (`CDE-INK-003-C-01`)
    5. `test_asset_catalog` (`DOC-AST-001-C-01`)
  - Correctly marks each auto-generated test item with `@pytest.mark.compliance("<RULE-ID>")` so existing compliance reporting and filtering work seamlessly.
  - Exposes pytest CLI options and configuration flags:
    - `--pac-game-root`: Explicit override for the game project root directory (defaults to auto-discovery).
    - `--disable-pac-compliance`: Flag to disable automatic test generation if a game project chooses to opt out.
  - Provides reusable fixtures (`pac_game_root`, `pac_game_config`) for custom game tests.
- [ ] **Entry Point Registration in `pyproject.toml`:**
  - Register `pytest11` entry point: `pacframework = "pacframework.testing.pytest_plugin"`.
- [ ] **Streamline `demo_game`:**
  - Enable the plugin for `demo_game` via poetry entrypoint discovery or pytest config.
  - Remove redundant duplicate compliance test files from `demo_game/tests/compliance/` (or replace with a single test asserting plugin auto-collection status if desired).
  - Ensure all demo game compliance tests run and pass cleanly via `poetry run python run_qa.py`.
- [ ] **Unit Tests for the Plugin and Validators:**
  - Unit tests in `tests/functional/unit/pacframework/testing/` verifying validators on valid and intentionally broken synthetic fixtures.
  - Pytest-pytester / plugin integration tests ensuring the plugin correctly discovers and executes the checks.
- [ ] **Line Count Ceilings:**
  - All new files remain $\le 250$ LOC, well within the 400 LOC ceiling (`CDE-PYT-018` / `CDE-TST-011`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Package Layout:**
  ```text
  src/pacframework/testing/
  ├── __init__.py               <- Exports validators and plugin symbols
  ├── validators_i18n.py        <- validate_i18n_parity, flatten_translation_dict, load_language_keys
  ├── validators_items.py       <- validate_item_narrative_duality, item_id_to_var_name checks
  ├── validators_story.py       <- validate_ink_knots
  ├── validators_config.py      <- validate_game_config_paths, validate_asset_catalog
  └── pytest_plugin.py          <- Pytest hooks (pytest_addoption, pytest_collect_file/session), fixtures, and auto-generated compliance items
  ```
- **Pytest Plugin Mechanics (Option A - Zero Boilerplate):**
  - **Hook Strategy:**
    - Use `pytest_addoption` to register `--pac-game-root` and `--disable-pac-compliance`.
    - Use `pytest_collect_file` (matching `game_config.yaml` / `game_config.json` or a synthetic virtual collection file) to instantiate a `PACComplianceCollector(pytest.File)` which yields `PACComplianceItem(pytest.Item)` for each standard game compliance rule.
    - Each `PACComplianceItem` is initialized with the proper compliance marker and executes the respective validator function against the detected game context.
  - **Markers & Reporting:**
    - Each item assigns `item.add_marker(pytest.mark.compliance(rule_id))`.
- **Target Files & Work Packages:**
  - **WP1: Decompose & Expand Validators in `pacframework.testing`**
    - Source: `src/pacframework/testing/validators_*.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_*.py`
    - Gate: Targeted pytest + `--preflight`
  - **WP2: Implement `pytest_plugin.py` & Entrypoint Registration**
    - Source: `src/pacframework/testing/pytest_plugin.py`, `pyproject.toml`
    - Tests: `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
    - Gate: Targeted pytest + `--preflight`
  - **WP3: Activate Plugin in `demo_game` & Clean Up Boilerplate Tests**
    - Source: `demo_game/pyproject.toml`, `demo_game/tests/compliance/`
    - Tests: `demo_game/tests/`
    - Gate: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/testing/validators.py` | Source | 205 | -205 (Split) | Decompose into focused validator modules |
  | `src/pacframework/testing/validators_i18n.py` | Source | 0 (New) | ~80 | Keep (<100 LOC) |
  | `src/pacframework/testing/validators_items.py` | Source | 0 (New) | ~70 | Keep (<100 LOC) |
  | `src/pacframework/testing/validators_story.py` | Source | 0 (New) | ~60 | Keep (<100 LOC) |
  | `src/pacframework/testing/validators_config.py` | Source | 0 (New) | ~80 | Keep (<100 LOC) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 0 (New) | ~120 | Keep (<150 LOC) |
  | `tests/functional/unit/pacframework/testing/...` | Tests | 0 (New) | ~180 across 3 files | Keep each test file < 120 LOC |
  | `demo_game/tests/compliance/...` | Tests | ~120 | -80 (Streamline) | Streamline boilerplate |
- **ADR Reference:** None needed.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Testing Validators & Plugin (`src/pacframework/testing`)**
  - [x] `src/pacframework/testing/validators_i18n.py`
  - [x] `src/pacframework/testing/validators_items.py`
  - [x] `src/pacframework/testing/validators_story.py`
  - [x] `src/pacframework/testing/validators_config.py`
  - [x] `src/pacframework/testing/pytest_plugin.py`
  - [x] `src/pacframework/testing/__init__.py`
  - [x] `src/pacframework/testing/validators.py` (DELETED)
  - [x] `pyproject.toml`
  - [x] `demo_game/pyproject.toml`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Integration Tests**
  - [x] `tests/functional/unit/pacframework/testing/test_validators_i18n.py`
  - [x] `tests/functional/unit/pacframework/testing/test_validators_items.py`
  - [x] `tests/functional/unit/pacframework/testing/test_validators_story.py`
  - [x] `tests/functional/unit/pacframework/testing/test_validators_config.py`
  - [x] `tests/functional/unit/pacframework/testing/test_pytest_plugin.py`
  - [x] `demo_game/tests/compliance/test_game_compliance.py` (replaced 5 boilerplate files with single fixture assertion test)

### 3. Execution Log / Notes
- **WP1 Completed:** Decomposed monolithic `src/pacframework/testing/validators.py` into focused submodules (`validators_i18n.py`, `validators_items.py`, `validators_story.py`, `validators_config.py`) and updated `__init__.py`. Replaced `test_validators.py` with 4 dedicated test files (`test_validators_i18n.py`, `test_validators_items.py`, `test_validators_story.py`, `test_validators_config.py`). All 12 unit tests passed and preflight static checks (Ruff format, Ruff lint, Pyright) passed with 0 errors.
- **WP2 Completed:** Implemented `pytest_plugin.py` with `PACComplianceFile` and `PACComplianceItem` automated zero-boilerplate collector, registered entry point `[project.entry-points.pytest11]` in `pyproject.toml`, exported plugin symbols in `pacframework.testing`, added unit tests in `test_pytest_plugin.py` (all 5 passed), and verified preflight check (Ruff format, Ruff lint, Pyright all passed).
- **WP3 Completed:** Streamlined `demo_game/tests/compliance/` by replacing the 5 duplicate boilerplate test files with `test_game_compliance.py` verifying plugin fixture resolution, verified that pytest automatic collection runs and passes all 5 game compliance checks directly from `game_config.yaml`, and confirmed all 16 demo game tests pass cleanly. Synchronized `code_index.json` and `test_index.json`. Preflight static checks passed with 0 errors.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/testing/`
- [ ] **Demo Game Tests:** `poetry run pytest demo_game/tests/`
- [ ] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [ ] **Full Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets threshold requirements (90%+).
- [ ] All modules strictly remain $\le 400$ LOC.

### 3. Test & Verification Output
```bash
# Terminal output of the successful verification run
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:**
- **Tool Distribution:**
- **Code Churn:**

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:**
- **Inspection Loops:**

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-189-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
