---
id: GDL-TESTS
title: Tests Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category tests.
tags: [guidelines, compliance, tests]
---

## CDE-TST-001 Bi-Directional Unit Test Path Mirroring
**Description:** Unit test files under tests/functional/unit/ must mirror source structure under src/.

**Rationale:** Path mirroring guarantees 1:1 traceability, eliminates ambiguity, and simplifies automated discovery.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-001-C-01 | Unit test files mirror existing source files in src/. | Static | UnitTestPathMirroringRule |

### Examples
❌ **Incorrect:**
```python
tests/functional/unit/test_random.py (without matching src/random.py)
```
✅ **Correct:**
```python
tests/functional/unit/pacframework/core/test_engine.py <-> src/pacframework/core/engine.py
```

---

## CDE-TST-011 Test File Maximum Length Limit
**Description:** Test modules under tests/ must strictly remain <= 400 lines.

**Rationale:** Large test files make diagnosing assertion failures harder and exceed token limits.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-TST-011-C-01 | Test modules <= 400 lines of code. | Static | TestSuiteModuleSizeRule |

### Examples
❌ **Incorrect:**
```python
# Monolithic test file with > 400 lines
```
✅ **Correct:**
```python
# Decomposed into separate test scenarios or helper fixtures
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
