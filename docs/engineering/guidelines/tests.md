---
id: GDL-TESTS
title: Tests Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category tests.
tags: [guidelines, compliance, tests]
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
