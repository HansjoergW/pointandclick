---
id: GDL-DOCS
title: Docs Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category docs.
tags: [guidelines, compliance, docs]
---

## DOC-GEN-001 Mandatory English Language Policy
**Description:** All project documentation, specifications, guidelines, and task files must strictly be written in English.

**Rationale:** A uniform language guarantees accessible international collaboration, prevents cognitive switching overhead, and optimizes LLM tokens.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-001-C-01 | Zero German conversational stopwords in documentation and task prose. | Static | LanguagePolicyRule |

### Examples
❌ **Incorrect:**
```python
Dieser Task wurde erstellt für das neue Feature und muss getestet werden.
```
✅ **Correct:**
```python
This task was created for the new feature and must be tested.
```

---

## DOC-TSK-001 Task Document Structure and Section Completeness
**Description:** Task markdown documents must contain standard Section headers (I. WHAT, II. HOW, III. QA).

**Rationale:** Standardized structure enables automated extraction of acceptance criteria, implementation logs, and QA metrics.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-001-C-01 | Task document contains Section I, Section II, and Section III headers. | Static | TaskWorkflowRule |

### Examples
❌ **Incorrect:**
```python
# Task
Some notes without sections
```
✅ **Correct:**
```python
# TASK-001
## I. WHAT
## II. HOW
## III. QA
```
