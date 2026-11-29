---
id: GDL-TESTS
title: Tests Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category tests.
tags: [guidelines, compliance, tests]
---

## CDE-FW-E2E-001 Framework End-to-End Testing Guidelines
**Description:** Framework E2E tests under tests/functional/e2e/pacframework/ must interact exclusively via three-actor driver facades (GameplayAppDriver, BootstrapAppDriver, CliAppDriver) using deterministic frame stepping without direct Arcade window or internal view calls.

**Rationale:** Keeps framework E2E tests decoupled from Arcade window lifecycles, guarantees viewport/camera coordinate fidelity, and ensures deterministic frame-stepped execution in headless and headed modes.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-FW-E2E-001-C-01 | Framework E2E tests do not directly import arcade or bypass drivers to scene_section. | Static | FrameworkE2ETestingRule |
| CDE-FW-E2E-002-C-01 | Framework E2E tests step simulation via driver.advance_frames/advance_until, not view.on_update. | Static | FrameworkE2ETestingRule |

### Examples
❌ **Incorrect:**
```python
import arcade
view.scene_section.on_mouse_press(x, y, 1, 0)
view.on_update(2.0)
```
✅ **Correct:**
```python
gameplay_driver.step("Step 1: Click hotspot")
gameplay_driver.click_hotspot(hotspot_id="npc_character")
gameplay_driver.advance_until(predicate=lambda d: d.is_dialog_active)
```

---

## CDE-TST-001 Test Suite Structure and Mirroring Architecture
**Description:** Verify functional test directories, unit test mirroring, and test naming conventions.

**Rationale:** Bi-directional test mirroring and organized test directories ensure maintainable test harnesses.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-001-C-01 | Unit tests mirror valid modules or packages under src/. | Static | TestSuiteStructureRule |
| CDE-TST-001-C-02 | Production source modules have mirrored unit tests. | Static | TestSuiteStructureRule |
| CDE-TST-002-C-01 | No loose test files directly in tests/functional/ root. | Static | TestSuiteStructureRule |
| CDE-TST-002-C-02 | Only whitelisted subdirectories exist directly under tests/functional/. | Static | TestSuiteStructureRule |
| CDE-TST-003-C-01 | Integration tests reside under game/ or pacframework/ subdirectories. | Static | TestSuiteStructureRule |

### Examples
❌ **Incorrect:**
```python
tests/functional/test_loose.py or unmirrored unit test locations
```
✅ **Correct:**
```python
tests/functional/unit/pacframework/test_module.py mirroring src/pacframework/module.py
```

---

## CDE-TST-004 Target Module Import and Direct Invocation in Unit Tests
**Description:** Unit test files must import at least one symbol from the target source package.

**Rationale:** Unit tests must exercise real target modules directly rather than testing only local mocks.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-004-C-01 | Unit test modules under tests/functional/unit/ import from target source packages. | Static | UnitTestTargetImportRule |

### Examples
❌ **Incorrect:**
```python
def test_math(): assert 1 + 1 == 2
```
✅ **Correct:**
```python
from pacframework.core.navigation.geometry import Point
```

---

## CDE-TST-006 Mandatory Scenario Documentation for Integration Tests
**Description:** Every integration test function must include a docstring describing the tested scenario.

**Rationale:** Integration tests span multiple subsystems; scenario docstrings clarify the expected contract.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-006-C-01 | Integration test functions under tests/functional/integration/ have non-empty docstrings. | Static | IntegrationTestDocstringRule |

### Examples
❌ **Incorrect:**
```python
def test_scene_flow(): ...
```
✅ **Correct:**
```python
def test_scene_flow():
    """Verify scene transition updates inventory and camera."""
```

---

## CDE-TST-007 Test Resource Isolation
**Description:** Functional, unit, integration, and E2E tests must define or generate their own isolated resources under tests/functional/ or tmp_path and must not reference application or tool directories.

**Rationale:** Tests coupled to demo_game or external asset directories break when game content evolves.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-007-C-01 | Tests under tests/functional/ do not import from forbidden external packages (e.g. demo_game). | Static | TestResourceIsolationRule |
| CDE-TST-007-C-02 | Tests under tests/functional/ do not reference external resource paths (e.g. demo_game/, localtools/). | Static | TestResourceIsolationRule |

### Examples
❌ **Incorrect:**
```python
scene_path = REPO_ROOT / "demo_game/assets/data/scenes/room_street.yaml"
```
✅ **Correct:**
```python
scene_path = tmp_path / "assets/data/scenes/room_test.yaml"
```

---

## CDE-TST-008 Atomic Pytest Assertions and Plugin Hygiene
**Description:** Enforces atomic assertions (no composite 'and' in asserts) and root conftest exclusivity for pytest_plugins.

**Rationale:** Guarantees clear, precise failure reporting when an assertion fails.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-008-C-02 | Test functions use atomic assertions rather than compound 'and' expressions. | Static | TestAssertionAndPluginRule |
| CDE-TST-015-C-01 | pytest_plugins is defined strictly in root tests/conftest.py. | Static | TestAssertionAndPluginRule |

### Examples
❌ **Incorrect:**
```python
assert condition_a and condition_b
```
✅ **Correct:**
```python
assert condition_a
assert condition_b
```

---

## CDE-TST-011 Test File Maximum Length Limit
**Description:** Test modules under tests/ should remain <= 500 lines, with a hard ceiling at 800 lines.

**Rationale:** Large test files make diagnosing assertion failures harder and degrade test suite clarity. Tests up to 500 LOC are normal; 500-800 LOC are soft advisory for cohesive scenario suites; > 800 LOC require decomposition.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-011-C-01 | Test modules <= 500 lines (advisory) and <= 800 lines (hard ceiling). | Static | TestSuiteModuleSizeRule |

### Examples
❌ **Incorrect:**
```python
# Monolithic test file with > 800 lines
```
✅ **Correct:**
```python
# Decomposed into separate test scenarios or helper fixtures (< 500 lines)
```

---

## CDE-TST-012 Separation of Repository Script Tests
**Description:** Tests for repository scripts and developer tools must reside under tests/scripts/ or tests/tools/.

**Rationale:** Keeps engine functional test suites decoupled from developer tooling and governance scripts.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-012-C-01 | Tests under tests/functional/ do not import scripts or tools packages. | Static | ScriptTestSeparationRule |

### Examples
❌ **Incorrect:**
```python
from tools.task_efficiency import builder  # inside tests/functional/
```
✅ **Correct:**
```python
from tools.task_efficiency import builder  # inside tests/tools/
```

---

## CDE-TST-014 Central Test Path Constants Enforcement
**Description:** Test modules must import REPO_ROOT or SUPPORT_RESOURCES_DIR instead of using __file__ ancestry arithmetic.

**Rationale:** Ancestry arithmetic is fragile and breaks when tests are moved or executed from different workdirs.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-014-C-01 | Zero __file__.parents[N] or chained .parent.parent arithmetic in test files. | Static | TestAncestryArithmeticRule |

### Examples
❌ **Incorrect:**
```python
ROOT = Path(__file__).resolve().parents[2]
```
✅ **Correct:**
```python
from tests.support.paths import REPO_ROOT
```
