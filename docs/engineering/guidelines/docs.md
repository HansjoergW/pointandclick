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

## DOC-GEN-002 Markdown YAML Frontmatter Standardization
**Description:** All markdown documentation files in docs/ must have valid YAML frontmatter with id, title, type, and status.

**Rationale:** Guarantees that documentation, requirements, and tasks are machine-parseable.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-002-C-01 | Markdown files in docs/ have valid frontmatter (id, title, type, status). | Static | MarkdownFrontmatterRule |
| DOC-TSK-002-C-01 | Task documents define standardized task_type. | Static | MarkdownFrontmatterRule |

### Examples
❌ **Incorrect:**
```python
# My Doc
Some text without frontmatter
```
✅ **Correct:**
```python
---
id: DOC-001
title: My Document
type: general
status: active
---
# My Document
```

---

## DOC-SPC-001 Specification Document Location, Structure, and Domain Separation
**Description:** Specifications must reside under docs/product/specs/<domain>/<CONTEXT_ID>.md and carry matching frontmatter.

**Rationale:** Guarantees strict domain separation and predictable machine referencing of specifications.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-001-C-01 | Specification files reside in flat allowed domain subfolders (dsn, fw, game) with uppercase stem. | Static | SpecificationDocumentRule |
| DOC-SPC-001-C-02 | Specification frontmatter matches SPEC-<CONTEXT_ID> and context_id matches uppercase stem. | Static | SpecificationDocumentRule |

### Examples
❌ **Incorrect:**
```python
docs/product/specs/my_spec.md
```
✅ **Correct:**
```python
docs/product/specs/dsn/DSN-CANVAS.md with id: SPEC-DSN-CANVAS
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
