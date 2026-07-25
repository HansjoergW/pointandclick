---
name: create-compliance-test
description: Use this skill when you need to create a new compliance test file or add a new compliance check to tests/compliance/. It enforces the mandatory pytest compliance markers, file path conventions, and provides execution templates.
---

# Create Compliance Test Skill

This skill guides the implementation of automated Quality Gate checks in the `tests/compliance/` directory to ensure compliance tests are mapped to specific engineering guideline rules.

## 1. Directory Structure
Compliance tests are categorized to match the guideline rules and must be placed in their corresponding directories:
- `tests/compliance/architecture/` (for **ARC** rules)
- `tests/compliance/code/` (for **CDE** rules)
- `tests/compliance/document/` (for **DOC** rules)
- `tests/compliance/test/` (for **TST** rules)

All compliance test files must start with the `test_` prefix (e.g., `test_product_docs.py`).

## 2. Mandatory Compliance Markers
Every compliance test function in `tests/compliance/` **must** be decorated with one or more `@pytest.mark.compliance(...)` markers. 

If a test function is not marked, or if the marker is invalid, pytest collection will fail immediately.

### Marker Signature:
```python
@pytest.mark.compliance(rule="[RULE-ID]", check="[CHECK-ID]")
```
- **`rule`:** The guideline rule being tested (e.g. `DOC-PRD-001`).
- **`check`:** The specific checklist check item being verified (e.g. `DOC-PRD-001-C-01`).
- **Inward Consistency:** The `check` ID must start with the `rule` ID prefix followed by `-C-` (e.g. `DOC-PRD-001` leads to `DOC-PRD-001-C-01`).

If a single test verifies multiple check items, apply multiple `@pytest.mark.compliance` decorators.

---

## 3. Workflow for Creating a Test

### Step 1: Identify Guideline Rule and Check
Identify the Rule-ID and the specific Check-ID in the `doc/engineering/guidelines/` documents (e.g., `DOC-REQ-003` and check `DOC-REQ-003-C-01`).

### Step 2: Determine Location and Filename
Select the directory according to the category. Open or create the corresponding test file (e.g., `tests/compliance/document/test_product_docs.py`).

### Step 3: Implement Test with Decorator
Write the test function and apply the marker(s).

#### Template:
```python
import pytest
from pathlib import Path

# Identify rule: DOC-PRD-001, check: DOC-PRD-001-C-01
@pytest.mark.compliance(rule="DOC-PRD-001", check="DOC-PRD-001-C-01")
def test_some_document_rule():
    # Write assertion logic here
    assert True
```

### Step 4: Verify Collection
Run pytest to verify that the test is successfully collected and that the collection is not aborted by conftest:
```bash
poetry run pytest tests/compliance/
```
