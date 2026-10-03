---
id: GDL-GENERAL
title: General Documentation Guidelines
type: guideline
status: approved
description: General Documentation Guidelines
tags: [guidelines, engineering, general]
enforcement: [tool, test, agent]
prefix: DOC-GEN
---

# General Documentation Guidelines

## DOC-GEN-001 SVG Diagram Embedding
**Description:** SVG graphics in markdown files (`.md` files) must be directly embedded as HTML `<svg>` tags and must NOT be wrapped inside markdown code blocks. Furthermore, there must be NO empty/blank lines within the `<svg>...</svg>` block, as blank lines break rendering in the markdown preview.

### Examples
#### Good
> [!TIP]
> Directly embedded SVG tag with no blank lines.
```xml
<svg viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="40" fill="red"/>
</svg>
```

#### Bad
> [!WARNING]
> Embedded inside code block or containing empty/blank lines.
```xml
<!-- Bad: Contains blank lines -->
<svg viewBox="0 0 100 100">

</svg>
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-001-C-01 | Verify all markdown files embed `<svg>` directly (no markdown code blocks around them) and contain no empty lines within the `<svg>` tag boundaries. | Test | tests/compliance/document/test_markdown_svg.py |

---

## DOC-GEN-002 Markdown YAML Frontmatter Standardization
**Description:** Every Markdown file (`.md`) under `docs/` must start with a valid YAML frontmatter block containing mandatory base metadata (`id`, `title`, `type`, `status`, `description`, `tags`) to ensure token-efficient context discovery, semantic indexing, and automated verification.

### Examples
#### Good
> [!TIP]
> Complete and valid YAML frontmatter with mandatory base keys and optional type extensions.
```yaml
---
id: DOC-GEN-GUIDELINE
title: General Documentation Guidelines
type: guideline
status: approved
description: Core guidelines for documentation structure, embedding, and frontmatter.
tags: [documentation, guidelines, frontmatter, svg]
enforcement: [test, agent]
---
```

#### Bad
> [!WARNING]
> Missing frontmatter entirely, missing required base fields (like tags or description), or using invalid type/status enums.
```markdown
# General Documentation Guidelines
This file does not have a YAML frontmatter block.
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-002-C-01 | Verify all markdown files under docs/ start with valid YAML frontmatter containing mandatory base keys (id, title, type, status, description, tags). | Test | tests/compliance/document/test_docs_frontmatter_compliance.py |

---

## DOC-GEN-003 English Language Policy for Documentation and Skills
**Description:** All Markdown documentation under `docs/` as well as all skill definitions under `.agents/skills/` must be written exclusively in concise, professional English to maintain a consistent international standard across the codebase and avoid model drift. Non-English prose in explanations, headers, templates, and logs is prohibited, while code spans, syntax blocks, and user trigger example phrases are ignored.

### Examples
#### Good
> [!TIP]
> Architecture specification and skill response templates described in concise English.
```markdown
# Viewport and Cameras
The camera controller manages letterboxing and clamps coordinates within world bounds.

### 🧭 Project Status & Orientation
**Current Status:** None
```

#### Bad
> [!WARNING]
> Documentation text, skill response templates, or implementation notes containing German prose and stop words.
```markdown
# Kamera und Ansichtsfenster
Der Kamera-Controller klemmt das sichtbare Fenster ein, sodass keine Ränder entstehen.

### 🧭 Projekt-Status & Orientierung
**Aktueller Status:** Keiner
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-003-C-01 | Verify all markdown files under docs/ contain exclusively English text outside code blocks and inline code. | Test | tests/compliance/document/test_language_policy.py |
| DOC-GEN-003-C-02 | Verify all markdown files under .agents/skills/ contain exclusively English text outside code blocks, inline code, and trigger phrase quotes. | Test | tests/compliance/document/test_language_policy.py |

