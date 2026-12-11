---
id: GDL-SPEC
title: Spec Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category spec.
tags: [guidelines, compliance, spec]
---

## Built-in Framework Rules

### DOC-SPC-002 Specification Governance & Traceability
**Description:** Verify specification feature/constraint hashes and test marker traceability.

**Rationale:** Keeps architectural specifications and automated tests 100% synchronized.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-002-C-01 | Specification feature hashes match specification markdown content. | Static | SpecificationDriftRule |
| DOC-SPC-003-C-01 | Implemented specification features have tested: true and valid pytest markers. | Static | SpecificationDriftRule |

#### Examples
❌ **Incorrect:**
```python
Feature marked IMPLEMENTED without test or with stale hash
```
✅ **Correct:**
```python
Features with matching sha hashes and test markers
```

---

### DOC-SPC-006 E2E Use Case Coverage & Hash Traceability
**Description:** Verify e2e_coverage.yaml SSOT hashes, Use Case test links, and report E2E coverage gaps.

**Rationale:** Keeps E2E Use Cases, coverage dispositions, and specification hashes synchronized without drift.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-006-C-01 | All Spec IDs and 5-char hashes in e2e_coverage.yaml match docs/product/specs/. | Static | E2ECoverageRule |
| DOC-SPC-006-C-02 | Approved Use Cases have matching @pytest.mark.usecase markers in tests/functional/e2e/. | Static | E2ECoverageRule |

#### Examples
❌ **Incorrect:**
```python
Stale spec hash or orphan @pytest.mark.usecase marker in E2E tests
```
✅ **Correct:**
```python
Hash-verified e2e_coverage.yaml SSOT linked to approved UC documents and E2E markers
```
