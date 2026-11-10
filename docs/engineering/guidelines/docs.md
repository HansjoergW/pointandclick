---
id: GDL-DOCS
title: Docs Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category docs.
tags: [guidelines, compliance, docs]
---

## DOC-GEN-001 Markdown SVG Embedding Policy
**Description:** Verify SVG graphics in Markdown are directly embedded without code-block wrapping or blank lines.

**Rationale:** Markdown renderers fail to display SVGs if wrapped in code blocks or disrupted by blank lines.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-001-C-01 | SVGs must be directly embedded without code blocks or internal blank lines. | Static | MarkdownSvgProhibitionRule |

### Examples
❌ **Incorrect:**
```python
```xml
<svg>

</svg>
```
```
✅ **Correct:**
```python
<svg>
<path .../>
</svg>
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

## DOC-TSK-001 Task Lifecycle and Workflow Integrity
**Description:** Verify task templates, single active task limit, and feature branch matching.

**Rationale:** Guarantees clean traceability between task definitions, git branches, and execution logs.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-001-C-01 | Active task and branch name matching. | Static | TaskWorkflowIntegrityRule |
| DOC-TSK-001-C-02 | Task template structure integrity. | Static | TaskWorkflowIntegrityRule |
| DOC-TSK-001-C-03 | Bugfix tasks require reproduction test workpackage. | Static | TaskWorkflowIntegrityRule |

### Examples
❌ **Incorrect:**
```python
Working on main with multiple active tasks
```
✅ **Correct:**
```python
feat/task-244-... branch with exactly 1 active task
```
