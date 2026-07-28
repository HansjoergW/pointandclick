---
description: "General Documentation Guidelines"
prefix: "DOC-GEN"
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
