---
id: TASK-161
title: Reorganize and Standardize Test Suite Directory Hierarchy and Compliance Rules
type: task
status: IN_PROGRESS
task_type: REFACTORING
description: Clean up and standardize the test directory hierarchy by restricting tests/ root to compliance, functional, scripts, and skills, relocating test support (fixtures, helpers, resources) under tests/functional/, organizing functional tests strictly into unit, integration, and e2e prefixed by root package (pacframework, pacdesigner), migrating legacy demo_game integration tests to demo_game/tests/, and enforcing via automated compliance rules.
tags: [task, refactoring, tests, test-structure, compliance, pacframework, pacdesigner, demo_game]
conversation_id: "b5a75b90-eab0-4975-9aad-c1a76a9bf6fb"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-161: Reorganize and Standardize Test Suite Directory Hierarchy and Compliance Rules

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR: None
  - Active Guidelines: [test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b5a75b90-eab0-4975-9aad-c1a76a9bf6fb`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-161-logs.zip](./TASK-161-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST refactoring or exact path refactoring without leaving orphaned imports or outdated paths.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish a clean, standardized, and deterministic directory structure across the entire test suite. Currently, `tests/` contains top-level clutter (`designer/`, `fixtures/`, `helpers/`, `resources/`), legacy subdirectories under `tests/functional/` (`core/`, `presentation/`, `rendering/`), and misplaced demo game integration tests (`tests/functional/integration/game/`). This task eliminates the clutter by:
1. Restricting `tests/` root strictly to `compliance/`, `functional/`, `scripts/`, `skills/` (and root `conftest.py`).
2. Moving shared test support directories (`fixtures/`, `helpers/`, `resources/`) under `tests/functional/support/` (or dedicated subfolders under `tests/functional/`).
3. Moving `tests/designer/` tests into `tests/functional/unit/pacdesigner/` and `tests/functional/integration/pacdesigner/`.
4. Dissolving legacy `tests/functional/core/`, `presentation/`, `rendering/` into mirrored `tests/functional/unit/pacframework/` and `tests/functional/integration/pacframework/`.
5. Moving `tests/functional/integration/game/` into `demo_game/tests/integration/`.
6. Updating [test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md) and [test_test_structure.py](../../../../tests/compliance/code/test_test_structure.py) to permanently enforce these conventions via automated compliance checks.

### 2. Target Directory Hierarchy & Specification

```text
tests/
├── conftest.py                             # Root fixtures (headless display, synthetic palettes)
├── compliance/                             # Architecture, guideline, and style compliance rules
│   ├── architecture/
│   ├── code/
│   └── document/
├── functional/                             # All runtime functional tests for src/ packages
│   ├── support/                            # Shared test support infrastructure
│   │   ├── fixtures/                       # Shared reusable test fixtures
│   │   ├── helpers/                        # Test helpers (e.g. pixel_assert, mock event generators)
│   │   └── resources/                      # Synthetic palettes, textures, scenes, items
│   ├── unit/                               # 1:1 bi-directional mirrored unit tests
│   │   ├── pacframework/                   # Strictly mirrors src/pacframework/
│   │   └── pacdesigner/                    # Strictly mirrors src/pacdesigner/
│   ├── integration/                        # Multi-component & subsystem flow tests
│   │   ├── pacframework/                   # Subsystem interactions (scene + camera + audio + narrative)
│   │   └── pacdesigner/                    # Full canvas + inspector + document context interaction
│   └── e2e/                                # End-to-end full application workflow tests
│       ├── pacframework/
│       └── pacdesigner/
├── scripts/                                # Verification of CLI scripts in scripts/
└── skills/                                 # Verification of agent skills in .agents/skills/

demo_game/
└── tests/
    ├── compliance/                         # Standalone demo game compliance tests
    ├── integration/                        # Multi-scene / gameplay loop integration tests
    │   └── test_gameplay_loop.py
    └── unit/                               # Entry point and game unit tests
        └── test_main.py
```

### 3. Unit vs. Integration vs. E2E Clear Boundary Rules

| Test Type | Directory Location | Scope & Characteristics | Mocking Strategy |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/functional/unit/<package>/<path>/test_<module>.py` | Tests a single class or module in isolation. Mandatory 1:1 bi-directional mirroring with `src/`. | All external collaborators, IO, and subsystems are mocked or stubbed. Only pure value objects (`Point`, `Dimension`, dataclasses) are used real. |
| **Integration** | `tests/functional/integration/<package>/<subsystem>/test_<flow>.py` | Tests interaction between two or more collaborating subsystems or modules (e.g. `SceneManager` + `ActionDispatcher` + `MovementController`). Requires scenario docstrings (`Scenario:`, `Components:`, `Given:`, `When:`, `Then:`). | Real instances of collaborating engine objects are wired together. Only OS/display/external boundaries (e.g. window surface, file system where applicable) may be mocked or run headless. |
| **E2E** | `tests/functional/e2e/<package>/test_<scenario>.py` | Tests full end-to-end user workflows from application startup to target state completion. | Full application running in headless loop with synthetic input event queues. |

### 4. Functional & Technical Acceptance Criteria
- [ ] **Acceptance Criterion 1 (Root Test Directory Whitelist & Compliance Check):**
  - New compliance rule `CDE-TST-013` strictly enforces that no directories exist directly under `tests/` other than `compliance/`, `functional/`, `scripts/`, `skills/` (and root `__pycache__` if generated).
  - Any unauthorized directory directly under `tests/` triggers an immediate compliance test failure with an actionable error message.
  - `tests/designer/`, `tests/fixtures/`, `tests/helpers/`, and `tests/resources/` are completely removed from `tests/` root.
- [ ] **Acceptance Criterion 2 (Functional Directory Whitelist & Cleanliness):**
  - Compliance check in `CDE-TST-002` updated to enforce that only `unit/`, `integration/`, `e2e/`, and `support/` are permitted directly under `tests/functional/`.
  - Legacy directories directly under `tests/functional/` (`core/`, `presentation/`, `rendering/`) are completely dissolved and fail compliance if present.
- [ ] **Acceptance Criterion 3 (Source Package Subdirectories & Mirroring):**
  - Inside `tests/functional/unit/`, `tests/functional/integration/`, and `tests/functional/e2e/`, the top-level directories strictly match the source root packages: `pacframework/` and `pacdesigner/`.
  - `CDE-TST-001` (unit test mirroring) is updated to validate both `src/pacframework/` and `src/pacdesigner/`.
- [ ] **Acceptance Criterion 4 (Relocation of pacdesigner Tests):**
  - Existing tests from `tests/designer/` are moved to their respective unit or integration paths under `tests/functional/unit/pacdesigner/` and `tests/functional/integration/pacdesigner/`.
- [ ] **Acceptance Criterion 5 (Relocation of demo_game Tests):**
  - `tests/functional/integration/game/` is moved to `demo_game/tests/integration/`.
  - All demo game tests pass within the standalone demo game test runner and QA pipeline.
- [ ] **Acceptance Criterion 6 (Automated Compliance Rule Updates):**
  - `CDE-TST-001`, `CDE-TST-002`, `CDE-TST-003`, and `CDE-TST-007` in `docs/engineering/guidelines/code/test_structure_guideline.md` are updated to reflect the new structure.
  - New compliance check `CDE-TST-013` (Root Test Directory Whitelist) is added to `docs/engineering/guidelines/code/test_structure_guideline.md`.
  - `tests/compliance/code/test_test_structure.py` verifies all rules automatically.
- [ ] **Acceptance Criterion 7 (Skill Audit & Updates):**
  - Audit `.agents/skills/` for references to old test paths. Specifically update `.agents/skills/implement-functional-test/SKILL.md` (which currently references `tests/fixtures/`, `demo_game` under `unit/`, etc.) to align with the new structure (`tests/functional/support/`, `pacdesigner/`, and `demo_game/tests/`).
  - Audit `inspect-ast` and `update_test_index.py` scripts to ensure indexing recognizes the new structure seamlessly.
- [ ] **Acceptance Criterion 8 (run_qa.py Reversion):**
  - Revert the temporary inclusion of `"tests/designer/"` in `run_qa.py` (`Pytest Functional (Framework)` arguments).
  - Framework functional tests are invoked cleanly via `"tests/functional/"`.
- [ ] **Acceptance Criterion 9 (Task Efficiency Metrics & Dashboard Correction):**
  - Recalculate/update the codebase metrics for `TASK-160` in `docs/engineering/reports/task_efficiency_index.json` and regenerate `task_efficiency_dashboard.html` to reflect the designer test lines (previously omitted because `tests/designer/` was outside `tests/functional/`).
- [ ] **Acceptance Criterion 10 (Quality Assurance Pass):**
  - All test imports are updated and functional.
  - `poetry run python scripts/update_test_index.py` runs cleanly.
  - `poetry run python run_qa.py` passes with 100% compliance and $\ge 90\%$ test coverage.

### 5. Work Packages (WP Heuristic)

#### WP1: Guideline & Compliance Rule Definition
- Update `docs/engineering/guidelines/code/test_structure_guideline.md`:
  - Define root test folder whitelist (`CDE-TST-013`).
  - Update `CDE-TST-001` to cover `src/pacdesigner/` alongside `src/pacframework/`.
  - Update `CDE-TST-002` to whitelist only `unit/`, `integration/`, `e2e/`, and `support/` in `tests/functional/`.
  - Update `CDE-TST-003` to restrict functional integration roots strictly to `pacframework/` and `pacdesigner/`.
  - Update `CDE-TST-007` to point to `tests/functional/support/resources/`.
- Update `tests/compliance/code/test_test_structure.py` with corresponding automated compliance tests.

#### WP2: Relocate Test Support Infrastructure (fixtures, helpers, resources)
- Move:
  - `tests/fixtures/` -> `tests/functional/support/fixtures/`
  - `tests/helpers/` -> `tests/functional/support/helpers/`
  - `tests/resources/` -> `tests/functional/support/resources/`
- Update imports across the test suite (`from tests.helpers...` -> `from tests.functional.support.helpers...`, etc.).
- Update `tests/conftest.py` and `tests/functional/conftest.py` to provide shared fixtures and helpers directly.

#### WP3: Relocate pacdesigner and Legacy Functional Tests & Revert run_qa.py
- Move tests from `tests/designer/` to:
  - `tests/functional/unit/pacdesigner/...` (state, canvas items, hierarchy, inspector, main window)
  - `tests/functional/integration/pacdesigner/...` (canvas view integration, document context)
- Dissolve `tests/functional/core/`, `tests/functional/presentation/`, `tests/functional/rendering/`:
  - Move single-module tests to `tests/functional/unit/pacframework/...`
  - Move multi-component flow tests to `tests/functional/integration/pacframework/...`
- Revert `"tests/designer/"` in `run_qa.py` line 527.

#### WP4: Relocate demo_game Tests
- Move `tests/functional/integration/game/` to `demo_game/tests/integration/`.
- Update `demo_game/tests/conftest.py` if needed.
- Verify `pytest demo_game/tests/` passes.

#### WP5: Skill Audit, Efficiency Dashboard Correction, Index Synchronization & QA Gate Verification
- Update `.agents/skills/implement-functional-test/SKILL.md` with the new paths and rules.
- Recalculate/update codebase size metrics for `TASK-160` and regenerate efficiency dashboard (`task_efficiency_dashboard.html`).
- Verify AST tools and index scripts (`scripts/update_test_index.py`).
- Run `poetry run python scripts/update_test_index.py` and `poetry run python scripts/update_code_index.py`.
- Run full QA suite `poetry run python run_qa.py`.

---

## II. HOW (Execution & Implementation Log)

### 1. Work Package Execution
- **WP1: Guideline & Compliance Rule Updates (Commit `6a9b188`)**
  - Updated [test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md):
    - Added `CDE-TST-013` (Root Test Directory Whitelist) permitting only `compliance/`, `functional/`, `scripts/`, `skills/` (and root `conftest.py`).
    - Updated `CDE-TST-001` (bi-directional unit test mirroring) to cover both `src/pacframework/` and `src/pacdesigner/`.
    - Updated `CDE-TST-002` (functional directory cleanliness) to whitelist only `unit/`, `integration/`, `e2e/`, and `support/`.
    - Updated `CDE-TST-003` to restrict functional integration tests strictly to `pacframework/` and `pacdesigner/`.
    - Updated `CDE-TST-007` to reference `tests/functional/support/resources/`.
  - Updated [test_test_structure.py](../../../../tests/compliance/code/test_test_structure.py) with automated checks `test_root_test_directory_whitelist` and `test_functional_subdirectories_whitelist`.
- **WP2: Relocate Test Support Infrastructure (Commit `44cb98f`)**
  - Created `tests/functional/support/`.
  - Moved `tests/fixtures/` to `tests/functional/support/fixtures/`.
  - Moved `tests/helpers/` to `tests/functional/support/helpers/`.
  - Moved `tests/resources/` to `tests/functional/support/resources/`.
  - Updated imports and paths in `tests/conftest.py`, `generator.py`, `pixel_assert.py`, `test_synthetic_resources.py`, and `test_editor.py`.
- **WP3: Relocate pacdesigner & Legacy Functional Tests & Revert run_qa.py (Commit `d647532`)**
  - Relocated `tests/designer/` tests into `tests/functional/unit/pacdesigner/` and `tests/functional/integration/pacdesigner/`.
  - Dissolved legacy folders `tests/functional/core/`, `tests/functional/presentation/`, and `tests/functional/rendering/` into mirrored unit and integration folders under `tests/functional/unit/pacframework/` and `tests/functional/integration/pacframework/`.
  - Reverted the temporary inclusion of `"tests/designer/"` in `run_qa.py` (line 527).
- **WP4: Relocate demo_game Integration Tests (Commit `a1ab4fa`)**
  - Moved `tests/functional/integration/game/views/test_gameplay_camera.py` and `test_gameplay_loop.py` to `demo_game/tests/integration/views/`.
  - Updated `TEST_RESOURCES_DIR` paths in demo game tests.
  - Verified demo game test suite (`pytest demo_game/tests/`).
- **WP5: Skill Updates, Efficiency Dashboard Correction & QA Gate Verification**
  - Updated [.agents/skills/implement-functional-test/SKILL.md](../../../../.agents/skills/implement-functional-test/SKILL.md) to document the new `support/`, `pacdesigner/`, and `demo_game/` paths.
  - Corrected `TASK-160` codebase metrics in `task_efficiency_index.json` (adding 9 test files / 508 lines) and regenerated `task_efficiency_dashboard.html`.
  - Updated all functional test files resolving `support/resources`.
  - Synchronized `test_index.json` and `code_index.json`.

---

## III. QA (Verification & Quality Gate)

### 1. Automated Verification
- [x] **Preflight Static Checks:** `poetry run python run_qa.py --preflight` (Passed, 18.78s)
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_test_structure.py -v` (11 passed)
- [x] **Full Functional Framework Suite:** `poetry run pytest tests/functional/ -q` (595 passed)
- [x] **Full Demo Game Suite:** `poetry run pytest demo_game/tests/ -v` (14 passed)
- [x] **Full Monolithic QA Gate:** `poetry run python run_qa.py` (All checks passed, 101.43s)

### 2. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (101.43s elapsed)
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
