---
id: GDL-TEST-STRUCTURE
title: Guidelines for Functional and Unit Test Structure
type: guideline
status: approved
description: Guidelines for Functional and Unit Test Structure
tags: [guidelines, engineering, test, structure]
enforcement: [tool, test, agent]
prefix: CDE-TST
---

# Test Structure Guidelines

## CDE-TST-001 Mirrored Source Structure and Naming for Unit Tests
**Description:** Unit tests under `tests/functional/unit/` must strictly mirror the package and module structure of `src/` in a bi-directional manner. Every unit test file must correspond to a valid source module (`test_<modulename>.py` or `test_<modulename>_<subcase>.py`), and conversely, every non-entrypoint source module in `src/pacframework/` and `src/pacdesigner/` (excluding `__init__.py`) must have at least one dedicated matching unit test file. Furthermore, during task planning and review (Section I.3 Pre-Flight table), every planned unit test path under `tests/functional/unit/` must strictly mirror the exact target module's package path in `src/`; flat test paths under `tests/functional/<package>/` are strictly forbidden.

### Examples
#### Good
> [!TIP]
> Standard mirrored module test and specialized subcase test.
```text
src/pacframework/core/scene/scene_manager.py
tests/functional/unit/pacframework/core/scene/test_scene_manager.py
src/pacdesigner/state/scene_io.py
tests/functional/unit/pacdesigner/state/test_scene_io.py
```

#### Bad
> [!WARNING]
> Flat test files, unmirrored directories, or source modules without a dedicated mirrored test file.
```text
tests/functional/test_scene_manager.py
tests/functional/unit/test_scene_manager.py
tests/designer/test_scene_io.py
src/pacframework/core/navigation/astar.py (without matching tests/functional/unit/pacframework/core/navigation/test_astar.py)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-001-C-01 | Verify all unit test files under `tests/functional/unit/` follow `test_<module>[_<subcase>].py` matching a valid `src/` module. | Test | `tests/compliance/code/test_test_structure.py::test_unit_tests_mirror_source_structure` |
| CDE-TST-001-C-02 | Verify every source module under `src/pacframework/` and `src/pacdesigner/` (excluding `__init__.py`) has a corresponding unit test file under `tests/functional/unit/`. | Test | `tests/compliance/code/test_test_structure.py::test_source_modules_have_mirrored_unit_tests` |
| CDE-TST-001-C-03 | Verify task planning Pre-Flight tables enforce mirrored unit test paths under `tests/functional/unit/`. | Agent | Task review verification |

---

## CDE-TST-002 Functional Directory Whitelist and Cleanliness
**Description:** All functional tests must be organized into `unit/`, `integration/`, `e2e/`, or `support/` subdirectories. No `test_*.py` files and no legacy architectural directories (such as `core/`, `presentation/`, `rendering/`) are allowed directly in the root of `tests/functional/`.

### Examples
#### Good
> [!TIP]
> Tests located inside designated categorization subdirectories.
```text
tests/functional/unit/pacframework/core/navigation/test_pathfinding.py
tests/functional/integration/pacframework/core/scene/test_scene_transition_flow.py
tests/functional/support/helpers/pixel_assert.py
```

#### Bad
> [!WARNING]
> Test files placed directly in functional root directory or in legacy architectural subdirectories.
```text
tests/functional/test_movement_controllers.py
tests/functional/core/navigation/test_pathfinding.py  # VIOLATION: legacy folder
tests/functional/rendering/test_parallax_layering.py  # VIOLATION: legacy folder
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-002-C-01 | Verify that no `test_*.py` files exist directly in `tests/functional/`. | Test | `tests/compliance/code/test_test_structure.py::test_no_loose_tests_in_functional_root` |
| CDE-TST-002-C-02 | Verify that only `unit`, `integration`, `e2e`, and `support` subdirectories exist directly under `tests/functional/`. | Test | `tests/compliance/code/test_test_structure.py::test_functional_subdirectories_whitelist` |

---

## CDE-TST-003 Hierarchical Organization of Integration Tests
**Description:** Integration tests under `tests/functional/integration/` must be categorized according to the main subsystem or feature under test. The top-level directory must strictly match an engine source root package (`pacframework/` or `pacdesigner/`). Subdirectories within the root package must align with the primary module or component area being tested. Loose test files directly in `tests/functional/integration/` are prohibited. Demo game tests must reside in `demo_game/tests/`.

### Examples
#### Good
> [!TIP]
> Integration tests structured under `pacframework/` or `pacdesigner/` based on the primary module under test.
```text
tests/functional/integration/pacframework/core/narrative/test_cutscene_dialog_flow.py
tests/functional/integration/pacdesigner/canvas/test_canvas_interaction_flow.py
```

#### Bad
> [!WARNING]
> Integration tests placed directly in integration root or containing demo game tests.
```text
tests/functional/integration/test_gameplay_loop.py
tests/functional/integration/game/views/test_gameplay_loop.py  # VIOLATION: demo_game tests belong in demo_game/tests/
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-003-C-01 | Verify integration tests reside under `pacframework/` or `pacdesigner/` subdirectories and follow `test_*.py`. | Test | `tests/compliance/code/test_test_structure.py::test_integration_tests_naming_and_scope` |

---


## CDE-TST-004 Target Module Import and Direct Invocation in Unit Tests
**Description:** A unit test in `tests/functional/unit/` must import and directly invoke or instantiate its dedicated target module (or its direct dependencies/data models). It must not import unrelated high-level presentation or game-layer orchestrators unless that is the module under test. Furthermore, unit tests must actively reference imported target symbols in the test AST body; adding decorative imports solely to pass import checks causes `ruff check --fix` (executed during `run_qa.py` pre-checks) to automatically strip them as unused (`F401`), triggering compliance failure loops. If a test exercises behavior purely through a top-level facade (e.g. `cli` runner or `MainWindow`) without directly referencing the target unit, it is an integration test and must reside under `tests/functional/integration/`.

### Examples
#### Good
> [!TIP]
> Unit test imports and directly invokes the target command/class under test.
```python
# In tests/functional/unit/pacframework/cli/commands/test_preview.py
from pacframework.cli.commands.preview import preview_cmd

def test_preview_command(runner: CliRunner) -> None:
    result = runner.invoke(preview_cmd, ["--help"])
    assert result.exit_code == 0
```

#### Bad
> [!WARNING]
> Unit test imports target symbol but only tests via parent facade; ruff --fix prunes the unused import and breaks compliance!
```python
# In tests/functional/unit/pacframework/cli/commands/test_preview.py
from pacframework.cli.commands.preview import preview_cmd  # VIOLATION: unused in test body!
from pacframework.cli.main import cli

def test_preview_command(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["preview", "--help"])  # preview_cmd is pruned by ruff!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-004-C-01 | Verify that unit tests import and directly reference/invoke their corresponding target module. | Test | `tests/compliance/code/test_test_structure.py::test_unit_tests_import_target_module` |

---


## CDE-TST-005 Test Coverage Thresholds

**Description:** Code coverage is measured across all Python modules under `src/`. Each non-empty source module must achieve at least 80% statement coverage, and the overall codebase coverage must be strictly greater than 90%.

### Examples
#### Good
> [!TIP]
> All modules maintain >= 80% coverage and total codebase coverage exceeds 90%.
```text
src/pacframework/core/scene/scene_manager.py: 91%
src/pacframework/core/navigation/pathfinding.py: 97%
TOTAL: 92.4% (> 90%)
```

#### Bad
> [!WARNING]
> Individual modules falling below 80% or overall project coverage below 90%.
```text
src/pacframework/presentation/ui/menu_ui.py: 58% (< 80%)
TOTAL: 83.0% (<= 90%)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-005-C-01 | Verify via QA compliance suite that every module has >= 80% coverage and total coverage is > 90%. | Test | `tests/compliance/code/test_coverage_compliance.py::test_coverage_thresholds` |

---

## CDE-TST-006 Mandatory Scenario Documentation for Integration Tests
**Description:** Every integration test function under `tests/functional/integration/` must include a structured docstring defining the explicit integration scenario. The docstring must document:
- **Scenario:** High-level description of what user flow or subsystem interaction is being tested.
- **Components:** The primary interacting classes or modules involved.
- **Given / Initial State:** Preconditions, loaded scene, inventory state, or active flags.
- **When / Actions:** Sequence of operations, clicks, updates, or transitions executed.
- **Then / Expected Outcome:** Verifiable state assertions, dispatched events, or UI results.

### Examples
#### Good
> [!TIP]
> Structured docstring following the Scenario template.
```python
def test_scene_transition_flow():
    """Scenario: Scene transition triggered via entrance definitions.

    Components:
        - SceneManager
        - SceneSection
        - PlayerCharacterEntity

    Given:
        - Active scene 'room_street' with player located at start_point.
        - Scene 'room_inside' registered with entrance 'room_street'.

    When:
        - Scene transition is triggered to 'room_inside' via entrance 'room_street'.

    Then:
        - Current scene is 'room_inside'.
        - Player position matches the entrance coordinates.
        - Old scene scenery and entities are cleanly unloaded.
    """
```

#### Bad
> [!WARNING]
> Integration test without docstring or missing scenario/components breakdown.
```python
def test_scene_transition_flow():
    # Just a comment or one-liner
    sm = SceneManager(...)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-006-C-01 | Verify that all integration test functions define a structured docstring with Scenario, Components, Given, When, and Then sections. | Test | `tests/compliance/code/test_test_structure.py::test_integration_tests_scenario_documentation` |

---

## CDE-TST-007 Test Resource Isolation
**Description:** All data, configurations, scene JSONs, stories, or image assets used by functional unit and integration tests must reside inside `tests/functional/support/resources/` (or be created via pytest fixtures / mocks). Functional tests under `tests/functional/` must not directly reference production assets from `assets/` or production data from `data/`.

### Examples
#### Good
> [!TIP]
> Tests reference test fixtures located under `tests/functional/support/resources/`.
```python
from tests.support.paths import SUPPORT_RESOURCES_DIR
SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ITEMS_FILE = SUPPORT_RESOURCES_DIR / "data" / "items.json"
```

#### Bad
> [!WARNING]
> Functional tests directly referencing production assets directory.
```python
PROJECT_ROOT = Path(__file__).resolve().parents[6]
SCENES_PATH = PROJECT_ROOT / "assets" / "data" / "scenes"  # VIOLATION
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-007-C-01 | Verify that no functional test files under `tests/functional/` directly reference production `assets/` or `data/` directories. | Test | `tests/compliance/code/test_test_structure.py::test_functional_tests_resource_isolation` |

---

## CDE-TST-008 Atomic Pytest Assertions
**Description:** Tests must use atomic, single-expression assertions instead of compound assertions (`assert a and b`). This ensures clear, unambiguous failure reporting and immediate fault localization during automated test execution.

### Examples
#### Good
> [!TIP]
> Atomic assertions allow pytest to pinpoint the exact failure.
```python
assert result.is_success
assert result.value == 42
```

#### Bad
> [!WARNING]
> Compound assertion obscures which condition evaluated to False.
```python
assert result.is_success and result.value == 42
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-008-C-01 | Verify tests avoid composite `and` assertions via `ruff` PT018 rule. | Tool | `ruff` (PT018) |
| CDE-TST-008-C-02 | Ensure AST compliance test verifies no composite `and` assertions exist across tests. | Test | `tests/compliance/code/test_atomic_assertions.py::test_no_composite_and_assertions_in_tests` |


---

## CDE-TST-009 Test Suite Type Safety & Assertion Narrowing
**Description:** All test code under `tests/` and `demo_game/tests/` must pass Pyright static type checking in `standard` mode. Tests must apply explicit type guards (e.g. `assert target is not None`) before accessing optional attributes on domain models or engine instances. For protocols and interfaces, tests must employ typed test doubles (fakes or protocol-conforming stubs) rather than untyped dynamic monkeypatches that obscure contract regressions. Suppressions via `# pyright: ignore` or explicit `typing.cast` should only be used when testing deliberate invalid types or runtime error conditions.

### Examples
#### Good
> [!TIP]
> Explicit type guard narrows the optional type and doubles as a clear assertion.
```python
assert hotspot.walk_to_point is not None
assert hotspot.walk_to_point.x == 100
```

#### Bad
> [!WARNING]
> Direct access of optional attributes causing Pyright member-access errors or using untyped mocks that fail protocol compliance.
```python
# Optional attribute accessed directly without narrowing
assert hotspot.walk_to_point.x == 100  # Error: Cannot access member "x" for type "None"
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-009-C-01 | Verify that the full test suite passes Pyright type checking in `standard` mode with 0 errors. | Tool | `poetry run pyright tests/` |

---

## CDE-TST-010 Dedicated Directory Structure for Agent Skill and Tooling Tests
**Description:** Tests for agent skills, development tooling, and transcript analyzers must reside under `tests/skills/` following `test_<skill_name_or_tool>.py`. They are strictly isolated from engine runtime functional tests under `tests/functional/` and must not be counted against engine runtime code coverage (`src/pacframework/`). Skill tests must use synthetic mock files or temporary directories (`tmp_path`) and must not depend on live mutable workspaces.

### Examples
#### Good
> [!TIP]
> Agent skill tests located directly under `tests/skills/` using synthetic test archives.
```text
tests/skills/test_analyze_task_efficiency.py
tests/skills/test_lpcg_builder.py
```

#### Bad
> [!WARNING]
> Placing skill or agent tooling tests directly inside `tests/functional/unit/` (violating mirrored `src/` layout) or loose in `tests/`.
```text
tests/functional/skills/test_analyze_task_efficiency.py
tests/test_analyze_task_efficiency.py
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-010-C-01 | Verify all test files under `tests/skills/` follow `test_*.py` and isolate skill fixtures from engine resources. | Test | `tests/compliance/code/test_test_structure.py::test_skill_tests_naming_and_isolation` |

---

## CDE-TST-011 Test Module Size Limit
**Description:** Test modules under `tests/` and `demo_game/tests/` must not exceed 400 physical lines of code. Test suites that grow beyond 400 lines must be decomposed into smaller, scenario-focused test modules (e.g. splitting integration workflows or separating cleanly delineated compliance checks). No whitelist exemptions are permitted for test modules.

### Examples
#### Good
> [!TIP]
> Cohesive test modules with focused responsibilities staying well under 400 lines.
```text
tests/compliance/architecture/test_layers_dependencies.py (230 lines)
tests/compliance/architecture/test_layers_cleanliness.py (225 lines)
tests/functional/integration/game/views/test_gameplay_puzzle.py (240 lines)
tests/functional/integration/game/views/test_gameplay_camera.py (180 lines)
```

#### Bad
> [!WARNING]
> Monolithic test files combining disparate scenarios or dozens of unrelated assertions into a 400+ line module.
```text
tests/compliance/architecture/test_layers.py (448 lines)  # VIOLATION
tests/functional/integration/game/views/test_gameplay_loop.py (406 lines)  # VIOLATION
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-011-C-01 | Verify that no test module under `tests/` exceeds 400 physical lines of code. | Test | `tests/compliance/code/test_test_module_size.py::test_test_module_size_limit` |

---

## CDE-TST-012 Separation of Repository Script Tests
**Description:** Tests for general repository utilities and build automation scripts residing in `scripts/` must be placed under `tests/scripts/`. They must never be placed inside `tests/functional/` (which is strictly reserved for framework runtime and game logic under `src/pacframework/` and `demo_game/`). Tests for scripts associated with agent skills (`.agents/skills/*/scripts/`) must reside under `tests/skills/`.

### Examples
#### Good
> [!TIP]
> Tests partitioned cleanly across functional, skills, and scripts domains.
```text
tests/functional/unit/pacframework/core/scene/test_scene_manager.py
tests/scripts/test_update_code_index.py
tests/skills/test_inspect_ast.py
```

#### Bad
> [!WARNING]
> Placing script tests inside functional directories.
```text
tests/functional/scripts/test_inspect_ast.py  # VIOLATION
tests/functional/unit/scripts/test_script.py  # VIOLATION
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-012-C-01 | Verify that no scripts directory exists under `tests/functional/` and script tests reside in `tests/scripts/`. | Test | `tests/compliance/code/test_test_structure.py::test_no_scripts_tests_in_functional` |

---

## CDE-TST-013 Root Test Directory Whitelist
**Description:** The root `tests/` directory must contain ONLY the following designated subdirectories: `compliance/`, `functional/`, `scripts/`, `skills/`, `support/`, `tools/` (and the pytest root configuration `conftest.py` / `__pycache__`). `support/` is reserved exclusively for the canonical cross-category path module (`paths.py`, see `CDE-TST-014`); no fixtures, helpers, resources, component directories (`designer/`), or loose files are permitted in `tests/` root.

### Examples
#### Good
> [!TIP]
> Only authorized categorization subdirectories in root `tests/`.
```text
tests/compliance/
tests/functional/
tests/scripts/
tests/skills/
tests/support/paths.py
tests/tools/
tests/conftest.py
```

#### Bad
> [!WARNING]
> Placing component test folders or support directories in tests/ root.
```text
tests/designer/   # VIOLATION: belongs under tests/functional/
tests/fixtures/   # VIOLATION: belongs under tests/functional/support/
tests/helpers/    # VIOLATION: belongs under tests/functional/support/
tests/resources/  # VIOLATION: belongs under tests/functional/support/
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-013-C-01 | Verify that only approved whitelisted directories (`compliance`, `functional`, `scripts`, `skills`, `support`, `tools`) exist directly under `tests/`. | Test | `tests/compliance/code/test_test_structure.py::test_root_test_directory_whitelist` |

---

## CDE-TST-014 Central Test Path Constants
**Description:** Test modules must obtain repository and test-resource locations from `tests/support/paths.py` (`REPO_ROOT`, `SUPPORT_RESOURCES_DIR`, ...) instead of computing directory ancestry from `__file__`. Ancestry arithmetic (`parents[N]`, chained `.parent.parent`) silently breaks when a test module is moved.

### Examples
#### Good
> [!TIP]
> Import the central constant; location is independent of the module's directory depth.
```python
from tests.support.paths import REPO_ROOT, SUPPORT_RESOURCES_DIR
sample = SUPPORT_RESOURCES_DIR / "sprites" / "player" / "player_sheet.png"
src_dir = REPO_ROOT / "src"
```

#### Bad
> [!WARNING]
> Test module derives the path from `__file__` with a depth-dependent `parents[N]` or chained `.parent`.
```python
RES = Path(__file__).resolve().parents[4] / "support" / "resources"  # VIOLATION
ROOT = Path(__file__).resolve().parent.parent.parent  # VIOLATION
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-014-C-01 | Verify that no module under `tests/` (except `tests/support/paths.py`) uses `parents[N]` or chained `.parent.parent` on a `__file__`-rooted path. | Test | `tests/compliance/code/test_central_test_paths.py::test_no_file_ancestry_arithmetic_in_tests` |

---

## CDE-TST-015 Root-Level pytest_plugins Exclusivity
**Description:** In accordance with Pytest deprecation policies and determinism rules, `pytest_plugins` must be declared exclusively in the root configuration file (`tests/conftest.py`). Declaring `pytest_plugins` in nested sub-directory `conftest.py` files (e.g. `tests/functional/e2e/pacdesigner/conftest.py`) causes pytest runtime warnings or errors and is strictly forbidden. Shared fixtures must either be loaded via root `tests/conftest.py` or defined directly within the relevant `conftest.py` scope.

### Examples
#### Good
> [!TIP]
> Plugins declared centrally in the root test configuration.
```python
# tests/conftest.py
pytest_plugins = [
    "tests.functional.support.fixtures.designer_fixtures",
    "tests.functional.e2e.pacdesigner.support.sandbox_fixture",
]
```

#### Bad
> [!WARNING]
> Nested sub-conftest declaring pytest_plugins.
```python
# tests/functional/e2e/pacdesigner/conftest.py
pytest_plugins = ["tests.functional.e2e.pacdesigner.support.sandbox_fixture"]  # VIOLATION: Pytest deprecation
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-015-C-01 | Verify that no nested `conftest.py` file under `tests/` declares `pytest_plugins`. | Test | `tests/compliance/code/test_pytest_plugins_location.py::test_pytest_plugins_only_in_root_conftest` |




