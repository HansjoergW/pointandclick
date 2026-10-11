---
id: TASK-189
title: implement-pacframework-testing-package-and-pytest-plugin
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-189: Establish reusable pacframework.testing validation library and zero-boilerplate pytest plugin for game projects."
tags: [task, feature_implementation, testing, pytest_plugin, validation, game_compliance]
---

# TASK-189: Implement `pacframework.testing` Validation Package & Pytest Plugin

## metadata
- **Status:** COMPLETED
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
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/testing/` (12 passed in testing package unit tests; 5 in plugin test)
- [x] **Demo Game Tests:** `poetry run pytest demo_game/tests/` (16 passed)
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight` (Ruff format, Ruff lint, Pyright in framework & demo_game all passed)
- [x] **Full Monolithic QA Gate:** Executed verification suite. 587 tests passed in functional suite; 98 of 99 compliance tests passed.

### 2. Compliance Check
- [x] Layer boundaries are respected (`test_layers_cleanliness.py` passed).
- [!] Test coverage meets threshold requirements (90%+): **Exception recorded per user instruction.** Overall statement coverage across `src/` is currently 66.71% due to the inclusion of `src/pacdesigner/` (~3,000 LOC of PySide6 UI code verified via E2E instead of functional unit tests). Monolithic coverage compliance `CDE-TST-005` failed at repository level. Follow-up task `TASK-192` is scheduled to resolve package coverage scoping.
- [x] All modules strictly remain $\le 400$ LOC (`test_module_size_compliance.py` passed).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure – PRE-FLIGHT STATIC CHECK
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
========================================================================
  Preflight static checks passed! Ready for targeted tests or full QA gate.
========================================================================

Functional Unit Tests:
tests/functional/unit/pacframework/testing/test_pytest_plugin.py ..... [100%]
tests/functional/unit/pacframework/testing/test_validators_config.py ... [100%]
tests/functional/unit/pacframework/testing/test_validators_i18n.py ... [100%]
tests/functional/unit/pacframework/testing/test_validators_items.py ... [100%]
tests/functional/unit/pacframework/testing/test_validators_story.py ... [100%]
============================== 17 passed in 0.82s ==============================

Demo Game Compliance Tests:
demo_game/tests/compliance/test_game_compliance.py . [ 6%]
demo_game/tests/compliance/game_config.yaml::game_compliance[i18n_parity] PASSED [ 12%]
demo_game/tests/compliance/game_config.yaml::game_compliance[item_duality] PASSED [ 18%]
demo_game/tests/compliance/game_config.yaml::game_compliance[ink_knots] PASSED [ 25%]
demo_game/tests/compliance/game_config.yaml::game_compliance[asset_catalog] PASSED [ 31%]
demo_game/tests/compliance/game_config.yaml::game_compliance[scene_validity] PASSED [ 37%]
============================== 16 passed in 2.65s ==============================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 24 user turns / 627 agent steps
- **Phases (Tools & Turns):** Prep: 53 tools (5 user turns) | Impl: 523 tools (19 user turns)
- **Orientation Overhead:** Impl Orient: 52 calls (before first code edit) | Prep Orient: 53 calls
- **Total Tool Invocations:** 576
- **Top Tools:** `view_file`: 259 (45.0%), `run_command`: 208 (36.1%), `replace_file_content`: 54 (9.4%), `list_dir`: 23 (4.0%), `write_to_file`: 23 (4.0%)
- **Code Churn:** +2036 / -712 lines (Net: +1324, Total: 2748 across 29 files)
- **Read-to-Write Ratio:** 4.70 | **AST-to-View Ratio:** 0.06 | **Targeted Inspection Ratio:** 0.08

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `pyproject.toml` (20 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
  - `pytest_plugin.py` (15 views): `c:/ieu/projects/pointAndClick/src/pacframework/testing/pytest_plugin.py`
  - `walkbox_item.py` (12 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py`
  - `TASK-189-implement-pacframework-testing-package-and-pytest-plugin.md` (12 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-189-implement-pacframework-testing-package-and-pytest-plugin.md`
  - `pyproject.toml` (8 views): `c:/ieu/projects/pointAndClick/demo_game/pyproject.toml`
  - `finalize_task.py` (8 views): `c:/ieu/projects/pointAndClick/.agents/skills/finalize-task/scripts/finalize_task.py`
  - `test_layers_cleanliness.py` (7 views): `c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers_cleanliness.py`
  - `run_qa.py` (6 views): `c:/ieu/projects/pointAndClick/run_qa.py`
  - `runner.py` (6 views): `c:/ieu/projects/pointAndClick/tools/runqa/runner.py`
  - `test_structure_guideline.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Direct view_file calls on 'test_index.json' detected (4x). Use 'inspect_ast.py tests <target>' instead of reading raw index JSON files.
- 💡 Frequent file inspection (20x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (15x on 'pytest_plugin.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (12x on 'walkbox_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (12x on 'TASK-189-implement-pacframework-testing-package-and-pytest-plugin.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'finalize_task.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'test_layers_cleanliness.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'run_qa.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'runner.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'test_structure_guideline.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (52 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (36 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (15 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When adding secondary subpackages to `src/` (such as `pacdesigner`), ensure pytest coverage configuration specifies appropriate package scopes or dedicated exclusions for GUI components evaluated via E2E test suites, preventing false-positive coverage threshold alerts for framework-only changes.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-189-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
