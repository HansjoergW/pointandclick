---
id: GDL-TESTS
title: Tests Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category tests.
tags: [guidelines, compliance, tests]
---

## Built-in Framework Rules

### CDE-TST-001 Test Suite Structure and Mirroring Architecture
**Description:** Verify functional test directories, unit test mirroring, and test naming conventions.

**Rationale:** Bi-directional test mirroring and organized test directories ensure maintainable test harnesses.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-001-C-01 | Unit tests mirror valid modules or packages under src/. | Static | TestSuiteStructureRule |
| CDE-TST-001-C-02 | Production source modules have mirrored unit tests. | Static | TestSuiteStructureRule |
| CDE-TST-002-C-01 | No loose test files directly in tests/functional/ root. | Static | TestSuiteStructureRule |
| CDE-TST-002-C-02 | Only whitelisted subdirectories exist directly under tests/functional/. | Static | TestSuiteStructureRule |
| CDE-TST-003-C-01 | Integration tests reside under game/ or pacframework/ subdirectories. | Static | TestSuiteStructureRule |

#### Examples
❌ **Incorrect:**
```python
tests/functional/test_loose.py or unmirrored unit test locations
```
✅ **Correct:**
```python
tests/functional/unit/pacframework/test_module.py mirroring src/pacframework/module.py
```

---

### CDE-TST-004 Target Module Import and Direct Invocation in Unit Tests
**Description:** Unit test files must import at least one symbol from the target source package.

**Rationale:** Unit tests must exercise real target modules directly rather than testing only local mocks.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-004-C-01 | Unit test modules under tests/functional/unit/ import from target source packages. | Static | UnitTestTargetImportRule |

#### Examples
❌ **Incorrect:**
```python
def test_math(): assert 1 + 1 == 2
```
✅ **Correct:**
```python
from pacframework.core.navigation.geometry import Point
```

---

### CDE-TST-006 Mandatory Scenario Documentation for Integration Tests
**Description:** Every integration test function must include a docstring describing the tested scenario.

**Rationale:** Integration tests span multiple subsystems; scenario docstrings clarify the expected contract.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-006-C-01 | Integration test functions under tests/functional/integration/ have non-empty docstrings. | Static | IntegrationTestDocstringRule |

#### Examples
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

### CDE-TST-007 Test Resource Isolation
**Description:** Functional, unit, integration, and E2E tests must define or generate their own isolated resources under tests/functional/ or tmp_path and must not reference application or tool directories.

**Rationale:** Tests coupled to demo_game or external asset directories break when game content evolves.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-007-C-01 | Tests under tests/functional/ do not import from forbidden external packages (e.g. demo_game). | Static | TestResourceIsolationRule |
| CDE-TST-007-C-02 | Tests under tests/functional/ do not reference external resource paths (e.g. demo_game/, localtools/). | Static | TestResourceIsolationRule |

#### Examples
❌ **Incorrect:**
```python
scene_path = REPO_ROOT / "demo_game/assets/data/scenes/room_street.yaml"
```
✅ **Correct:**
```python
scene_path = tmp_path / "assets/data/scenes/room_test.yaml"
```

---

### CDE-TST-008 Atomic Pytest Assertions and Plugin Hygiene
**Description:** Enforces atomic assertions (no composite 'and' in asserts) and root conftest exclusivity for pytest_plugins.

**Rationale:** Guarantees clear, precise failure reporting when an assertion fails.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-008-C-02 | Test functions use atomic assertions rather than compound 'and' expressions. | Static | TestAssertionAndPluginRule |
| CDE-TST-015-C-01 | pytest_plugins is defined strictly in root tests/conftest.py. | Static | TestAssertionAndPluginRule |

#### Examples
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

### CDE-TST-011 Test File Maximum Length Limit
**Description:** Test modules under tests/ should remain <= 500 lines, with a hard ceiling at 800 lines.

**Rationale:** Large test files make diagnosing assertion failures harder and degrade test suite clarity. Tests up to 500 LOC are normal; 500-800 LOC are soft advisory for cohesive scenario suites; > 800 LOC require decomposition.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-011-C-01 | Test modules <= 500 lines (advisory) and <= 800 lines (hard ceiling). | Static | TestSuiteModuleSizeRule |

#### Examples
❌ **Incorrect:**
```python
# Monolithic test file with > 800 lines
```
✅ **Correct:**
```python
# Decomposed into separate test scenarios or helper fixtures (< 500 lines)
```

---

### CDE-TST-012 Separation of Repository Script Tests
**Description:** Tests for repository scripts and developer tools must reside under tests/scripts/ or tests/tools/.

**Rationale:** Keeps engine functional test suites decoupled from developer tooling and governance scripts.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-012-C-01 | Tests under tests/functional/ do not import scripts or tools packages. | Static | ScriptTestSeparationRule |

#### Examples
❌ **Incorrect:**
```python
from tools.task_efficiency import builder  # inside tests/functional/
```
✅ **Correct:**
```python
from tools.task_efficiency import builder  # inside tests/tools/
```

---

### CDE-TST-014 Central Test Path Constants Enforcement
**Description:** Test modules must import REPO_ROOT or SUPPORT_RESOURCES_DIR instead of using __file__ ancestry arithmetic.

**Rationale:** Ancestry arithmetic is fragile and breaks when tests are moved or executed from different workdirs.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-014-C-01 | Zero __file__.parents[N] or chained .parent.parent arithmetic in test files. | Static | TestAncestryArithmeticRule |

#### Examples
❌ **Incorrect:**
```python
ROOT = Path(__file__).resolve().parents[2]
```
✅ **Correct:**
```python
from tests.support.paths import REPO_ROOT
```

---

## Project-Specific Rules

### P-CDE-E2E-007 E2E Fidelity & Anti-Bypass Enforcement
**Description:** E2E tests and shared E2E drivers under tests/functional/e2e/ must exercise live UI actions, input events, and runtime pipelines instead of invoking private handlers, backend commands, or internal registries directly.

**Rationale:** Prevents E2E tests and shared drivers from silently bypassing Qt/Arcade event wiring, command forwarding, and UI interaction paths.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-E2E-007-C-001 | No direct backend command/undo bypasses (*.push_command, *.undo_stack.undo/redo). | Static | E2EFidelityRule |
| P-CDE-E2E-007-C-002 | No private handler/state mutations on production objects (._on_*, ._create_*, ._delete_*, ._add_*, ._prompt_*, ._manipulator.*, ._undo_filter.eventFilter, ._set_dirty, ._preview_config = ...). | Static | E2EFidelityRule |
| P-CDE-E2E-007-C-003 | No direct Framework runtime bypasses (*.story.choose_choice_index, *.ink_event_registry.dispatch, *.hotspot_action_registry.dispatch, *.inventory_ui.select_item, *.trigger_dialog_or_knot). | Static | E2EFidelityRule |

#### Examples
❌ **Incorrect:**
```python
ctx.undo_stack.undo()
ctx.push_command(cmd)
inspector._on_add_component()
view.context.story.choose_choice_index(0)
```
✅ **Correct:**
```python
window._undo_action.trigger()
driver.trigger_undo_shortcut_in_inspector(target_widget=spin)
driver.click_inspector_button(text='+ Add Component')
driver.choose_dialog_option(index=0)
```

---

### P-CDE-FW-001 Headless Arcade Window Isolation and Teardown in Tests
**Description:** Tests instantiating arcade.Window directly must pass visible=False and close the window in a try/finally block (or fixture/driver teardown) to prevent cross-test OpenGL state leakage.

**Rationale:** An unclosed hidden arcade.Window leaks global OpenGL/Arcade window state across pytest tests and masks deferred host/config binding defects.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-FW-001-C-01 | Every arcade.Window(...) instantiation in tests/functional/ passes visible=False. | Static | ArcadeWindowIsolationRule |
| P-CDE-FW-001-C-02 | Every test function instantiating arcade.Window(...) closes it in a try/finally block calling .close() or arcade.close_window(). | Static | ArcadeWindowIsolationRule |

#### Examples
❌ **Incorrect:**
```python
win = arcade.Window(width=640, height=360, visible=False)
view.setup()  # leaked!
```
✅ **Correct:**
```python
win = arcade.Window(width=640, height=360, visible=False)
try:
    view.setup()
finally:
    win.close()
```

---

### P-CDE-FW-E2E-001 Framework End-to-End Testing Guidelines
**Description:** Framework E2E tests under tests/functional/e2e/pacframework/ must interact exclusively via three-actor driver facades (GameplayAppDriver, BootstrapAppDriver, CliAppDriver), use deterministic frame stepping (no time.sleep() or view.on_update), announce steps via driver.step(...), carry @pytest.mark.e2e and @pytest.mark.usecase markers, and isolate synthetic fixtures (no demo_game/ or localtools/ paths; headless by default with optional --game-headed --slowmo).

**Rationale:** Keeps framework E2E tests hermetic, decoupled from Arcade window lifecycles, and deterministic across headless CI and interactive --game-headed --slowmo observation.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-FW-E2E-001-C-01 | Framework E2E tests do not directly import arcade or bypass drivers to scene_section/mouse handlers. | Static | FrameworkE2ETestingRule |
| P-CDE-FW-E2E-002-C-01 | Framework E2E tests step simulation via driver.advance_frames/advance_until (no view.on_update or time.sleep()). | Static | FrameworkE2ETestingRule |
| P-CDE-FW-E2E-003-C-01 | Framework E2E test functions announce driver.step(...) and carry @pytest.mark.e2e and @pytest.mark.usecase markers. | Static | FrameworkE2ETestingRule |
| P-CDE-FW-E2E-004-C-01 | Framework E2E tests do not reference demo_game/ or localtools/ paths (use synthetic sandbox; headless default, --game-headed --slowmo optional). | Static | FrameworkE2ETestingRule |

#### Examples
❌ **Incorrect:**
```python
import arcade
import time
time.sleep(0.5)
view.scene_section.on_mouse_press(x, y, 1, 0)
view.on_update(2.0)
```
✅ **Correct:**
```python
@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-001")
def test_walk(gameplay_driver):
    gameplay_driver.step("Step 1: Click hotspot")
    gameplay_driver.click_hotspot(hotspot_id="npc_character")
    gameplay_driver.advance_until(predicate=lambda d: d.is_dialog_active)
```

---

### P-CDE-TST-001 Self-Contained Registry Fixtures for pytest-xdist Worker Isolation
**Description:** Unit test modules invoking global-registry-backed canvas projector helpers must explicitly initialize or reset registries via an autouse/module fixture or per-test call.

**Rationale:** Under pytest-xdist parallel workers, tests relying on collection-order side effects fail when executed in an isolated worker with an empty global projector registry.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-TST-001-C-01 | Test files under tests/functional/ calling canvas projector helpers declare an autouse/module fixture or explicit per-test registry reset/registration call. | Static | RegistryFixtureIsolationRule |

#### Examples
❌ **Incorrect:**
```python
def test_proj() -> None:
    elem = create_drawable_element(...)  # relies on prior module
```
✅ **Correct:**
```python
@pytest.fixture(autouse=True)
def _ensure_projectors() -> None:
    reset_canvas_projector_registries()
```
