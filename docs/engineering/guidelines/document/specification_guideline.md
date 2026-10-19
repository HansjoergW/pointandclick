---
id: GDL-SPECIFICATION
title: Guidelines for Context-Bounded Specification Documents
type: guideline
status: approved
description: Guidelines for Context-Bounded Specification Documents under docs/product/specs/
tags: [guidelines, product, specification, requirements]
enforcement: [tool, test, agent]
prefix: DOC-SPC
---

# Context-Bounded Specification Documents

## DOC-SPC-001 Specification Document Location, Structure, and Domain Separation
**Description:** All specification documents must be placed under `docs/product/specs/` inside dedicated domain subfolders: `dsn/` (Scene Designer), `fw/` (Framework & Core Engine), or `game/` (Demo Game narrative/puzzles). The filename must strictly match the uppercase `context_id` declared in frontmatter followed by `.md` (e.g. `docs/product/specs/dsn/DSN-CANVAS.md`). The document must have valid YAML frontmatter containing `id` (`SPEC-<CONTEXT_ID>`), `context_id`, `title`, and `status`.

### Examples
#### Good
> [!TIP]
> Correct placement, filename, and frontmatter.
```yaml
---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas System"
status: ACTIVE
last_updated: 2026-10-17
tags: [specification, designer, canvas]
---
```
Path: `docs/product/specs/dsn/DSN-CANVAS.md`

#### Bad
> [!WARNING]
> Placing specification files directly in root `specs/` or using mismatched lowercase filenames.
```bash
# Error: docs/product/specs/canvas.md (Missing domain subfolder, lowercase filename)
# Error: context_id in frontmatter ('DSN-CANVAS') does not match filename ('DSN-INSPECTOR.md')
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-001-C-01 | All spec files are located in `dsn/`, `fw/`, or `game/` and filename matches uppercase `<CONTEXT_ID>.md`. | Test | tests/compliance/test_specification_documents.py |
| DOC-SPC-001-C-02 | Frontmatter contains valid `id` (`SPEC-<CONTEXT_ID>`), `context_id`, `title`, and allowed status. | Test | tests/compliance/test_specification_documents.py |

---

## DOC-SPC-002 Feature and Constraint Hierarchy, ID Formatting, and Content Hashing
**Description:** Every Feature inside a specification document must start with a heading `### F-<ContextID>-<Seq:000>: <Title>` where `<ContextID>` exactly matches the document's `context_id`. Sequential numbering must be strictly ascending (gaps are permitted to avoid cascading renumberings upon feature retirement). Features must declare a `- **Hash:** \`<hash>\`` attribute containing the deterministic 5-character SHA-256 hash of its normalized description text. Features may optionally contain a Constraints markdown table with IDs formatted as `<FeatureID>-C-<Seq:000>` and a mandatory `Hash` column containing the 5-character SHA-256 hash of the constraint's description. Allowed status values for features and constraints are strictly `DRAFT`, `DEFINED`, `IMPLEMENTED`, and `RETIRED`.

### Examples
#### Good
> [!TIP]
> Matching ContextID, ascending sequence, optional constraint table, and matching 5-char content hashes.
```markdown
### F-DSN-CANVAS-001: Foreground Layer Visibility Toggle
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `01046`
- **References:** [Ref: Canvas Layers](#ref-canvas-layers)

Allows users to toggle foreground visibility or reduce its opacity during editing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CANVAS-001-C-001` | Default state on new scene load is foreground disabled. | `DEFINED` | `false` | `7be26` |
```

#### Bad
> [!WARNING]
> Mismatched context ID, invalid status, or missing/mismatched content hash.
```markdown
### F-INSPECTOR-001: Gizmo Display
# Error: Context ID 'INSPECTOR' does not match document context 'DSN-CANVAS'.
- **Status:** WIP
# Error: Status 'WIP' is invalid. Must be DRAFT, DEFINED, IMPLEMENTED, or RETIRED.
- **Hash:** `abcde`
# Error: Hash 'abcde' does not match normalized text hash.
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-002-C-01 | All Features match the document's `context_id` and have strictly ascending 3-digit IDs. | Test | tests/compliance/document/test_spec_feature_hashes.py |
| DOC-SPC-002-C-02 | Feature and constraint status values are restricted to `DRAFT`, `DEFINED`, `IMPLEMENTED`, `RETIRED`. | Test | tests/compliance/document/test_spec_feature_hashes.py |
| DOC-SPC-002-C-05 | Feature and constraint hashes match the computed 5-char SHA-256 of their normalized description text. | Test | tests/compliance/document/test_spec_feature_hashes.py |

---

## DOC-SPC-003 Traceability and Implementation Integrity
**Description:** If a Feature or Constraint is marked with `status: IMPLEMENTED`, its `tested` attribute MUST be set to `true`. Furthermore, every item with `tested: true` must be backed by at least one matching automated test decorated with `@pytest.mark.feature("<FeatureID>")` or `@pytest.mark.constraint("<ConstraintID>")`. `DRAFT` and `DEFINED` items with `tested: false` are safely ignored by the test presence check. Direct references in feature headers must resolve to valid anchors in the References section or valid project paths.

### Examples
#### Good
> [!TIP]
> Implemented feature is tested and has a corresponding pytest marker.
```markdown
### F-DSN-CANVAS-001: Foreground Toggle
- **Status:** IMPLEMENTED
- **Tested:** true
```
```python
@pytest.mark.feature("F-DSN-CANVAS-001")
def test_foreground_toggle_behavior():
    ...
```

#### Bad
> [!WARNING]
> Feature marked IMPLEMENTED but tested: false, or marked tested: true without matching test marker.
```markdown
### F-DSN-CANVAS-001: Foreground Toggle
- **Status:** IMPLEMENTED
- **Tested:** false
# Error: An IMPLEMENTED feature must be tested: true and have an automated test.
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-003-C-01 | If `status == IMPLEMENTED`, `tested` must be `true`. | Test | tests/compliance/document/test_spec_traceability.py |
| DOC-SPC-003-C-02 | Every item with `tested: true` has at least one matching pytest marker in `tests/`. | Test | tests/compliance/document/test_spec_traceability.py |
| DOC-SPC-003-C-03 | Feature references resolve to valid `#` anchors in the document or existing repository files. | Test | tests/compliance/document/test_spec_traceability.py |

---

## DOC-SPC-004 Context Boundaries, Related Specifications, and E2E Traceability
**Description:** Specification documents must explicitly document their context boundaries under `## Context` via `### Scope & Boundaries` with distinct `- **In Scope:**` and `- **Out of Scope:**` bullet points. If a specification interacts with or depends on other specifications, these must be listed as a list in frontmatter under `related_specs:` (`SPEC-<CONTEXT_ID>`) and linked under `### Related Specifications`. Specifications that correspond to End-to-End user workflows must reference their associated `UC-DSN-*` documents under `### E2E Use Cases`.

### Examples
#### Good
> [!TIP]
> Frontmatter lists related specs and Context contains explicit boundaries and use case links.
```yaml
---
id: SPEC-DSN-CANVAS
context_id: DSN-CANVAS
title: "Scene Designer Canvas System"
status: ACTIVE
related_specs:
  - SPEC-DSN-COMMAND-UNDO
---
```
```markdown
## Context
### Scope & Boundaries
- **In Scope:** Viewport rendering, coordinate transformation, visual guides, tools.
- **Out of Scope:** Undo/redo command execution, property editing panels.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Dispatches drag commands to undo stack.
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-004-C-01 | When `related_specs` is declared in frontmatter, all referenced IDs must exist or follow `SPEC-<CONTEXT_ID>` convention. | Test | tests/compliance/document/test_spec_document_structure.py |

