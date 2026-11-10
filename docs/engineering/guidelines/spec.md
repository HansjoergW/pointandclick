---
id: GDL-SPEC
title: Spec Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category spec.
tags: [guidelines, compliance, spec]
---

## DOC-SPC-002 Specification Governance & Traceability
**Description:** Verify specification feature/constraint hashes and test marker traceability.

**Rationale:** Keeps architectural specifications and automated tests 100% synchronized.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-002-C-01 | Specification feature hashes match specification markdown content. | Static | SpecificationGovernanceRule |
| DOC-SPC-003-C-01 | Implemented specification features have tested: true and valid pytest markers. | Static | SpecificationGovernanceRule |

### Examples
❌ **Incorrect:**
```python
Feature marked IMPLEMENTED without test or with stale hash
```
✅ **Correct:**
```python
Features with matching sha hashes and test markers
```
