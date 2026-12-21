---
id: GDL-DOCS
title: Docs Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category docs.
tags: [guidelines, compliance, docs]
---

## Built-in Framework Rules

### DOC-AST-003 YAML Flow Coordinate Formatting
**Description:** Coordinate lists in declarative YAML files must use compact flow style [x, y] instead of multi-line sequences.

**Rationale:** Compact flow coordinates keep declarative data files concise and diff-friendly.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-AST-003-C-01 | Coordinate sequence items in configured YAML directories use compact flow style [x, y]. | Static | YamlFlowCoordinateRule |

#### Examples
❌ **Incorrect:**
```python
waypoints:
  - 100
  - 200
```
✅ **Correct:**
```python
waypoints:
  - [100, 200]
```

---

### DOC-GDL-001 Generated Guidelines Freshness
**Description:** Generated markdown files in docs/engineering/guidelines/ must stay synchronized with ase_compliance docs output.

**Rationale:** Stale generated guidelines hide newly added or renamed compliance rules from developers and AI agents.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GDL-001-C-01 | Every active compliance rule category has a generated guideline markdown file. | Static | GuidelineFreshnessRule |
| DOC-GDL-001-C-02 | Each generated guideline markdown file matches rendered ase_compliance docs output. | Static | GuidelineFreshnessRule |
| DOC-GDL-001-C-03 | No orphaned category guideline markdown files exist without an active rule category. | Static | GuidelineFreshnessRule |

#### Examples
❌ **Incorrect:**
```python
Adding a new compliance rule without regenerating docs/engineering/guidelines/*.md.
```
✅ **Correct:**
```python
Running `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories` after adding or modifying compliance rules.
```

---

### DOC-GEN-001 Markdown SVG Embedding Policy
**Description:** Verify SVG graphics in Markdown are directly embedded without code-block wrapping or blank lines.

**Rationale:** Markdown renderers fail to display SVGs if wrapped in code blocks or disrupted by blank lines.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-001-C-01 | SVGs must be directly embedded without code blocks or internal blank lines. | Static | MarkdownSvgProhibitionRule |

#### Examples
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

### DOC-GEN-002 Markdown YAML Frontmatter Standardization
**Description:** All markdown documentation files in docs/ must have valid YAML frontmatter with id, title, type, and status.

**Rationale:** Guarantees that documentation, requirements, and tasks are machine-parseable.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-002-C-01 | Markdown files in docs/ have valid frontmatter (id, title, type, status). | Static | MarkdownFrontmatterRule |
| DOC-TSK-002-C-01 | Task documents define standardized task_type. | Static | MarkdownFrontmatterRule |

#### Examples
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

### DOC-GEN-003 Mandatory English Language Policy
**Description:** All project documentation, specifications, guidelines, and task files must strictly be written in English.

**Rationale:** A uniform language guarantees accessible international collaboration, prevents cognitive switching overhead, and optimizes LLM tokens.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-003-C-01 | Zero German conversational stopwords in documentation and task prose. | Static | LanguagePolicyRule |

#### Examples
❌ **Incorrect:**
```python
Dieser Task wurde erstellt für das neue Feature und muss getestet werden.
```
✅ **Correct:**
```python
This task was created for the new feature and must be tested.
```

---

### DOC-GEN-004 Relative Markdown Link Integrity
**Description:** Relative internal Markdown links in README.md and living docs/ files must resolve to existing files or directories.

**Rationale:** Catches broken relative path depths (such as ../../ vs ../../../) and stale file references deterministically during preflight.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-GEN-004-C-01 | Relative Markdown links in README.md and living docs/**/*.md resolve to existing targets. | Static | MarkdownRelativeLinkRule |

#### Examples
❌ **Incorrect:**
```python
See [Framework Spec](../product/specs/fw/FW-CLI.md) from docs/user/framework/cli.md
```
✅ **Correct:**
```python
See [Framework Spec](../../product/specs/fw/FW-CLI.md) from docs/user/framework/cli.md
```

---

### DOC-SPC-005 Specification Implemented Test Coverage
**Description:** Every IMPLEMENTED feature or constraint in docs/product/specs/ must have Tested: true.

**Rationale:** Ensures every implemented specification requirement is backed by at least one automated test.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-005-C-01 | IMPLEMENTED spec features and constraints must not have Tested: false. | Static | SpecTestCoverageRule |

#### Examples
❌ **Incorrect:**
```python
- **Status:** IMPLEMENTED
- **Tested:** false
```
✅ **Correct:**
```python
- **Status:** IMPLEMENTED
- **Tested:** true
```

---

### DOC-TSK-001 Task Lifecycle and Workflow Integrity
**Description:** Verify task templates, single active task limit, feature branch matching, and type-specific workflow contracts (HRN-TSK-001).

**Rationale:** Guarantees clean traceability between task definitions, git branches, specs, and execution logs.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-001-C-01 | Active task and branch name matching. | Static | TaskWorkflowIntegrityRule |
| DOC-TSK-001-C-02 | Task template structure integrity. | Static | TaskWorkflowIntegrityRule |
| DOC-TSK-001-C-03 | Bugfix tasks require reproduction test workpackage. | Static | TaskWorkflowIntegrityRule |
| DOC-TSK-001-C-04 | Stage-aware type-specific task workflow contracts (draft/ready). | Static | TaskWorkflowIntegrityRule |

#### Examples
❌ **Incorrect:**
```python
Working on main with multiple active tasks or missing type-specific workflow sections
```
✅ **Correct:**
```python
feat/task-266 branch with 1 active task passing validator --stage ready
```

---

## Project-Specific Rules

### P-DOC-SPC-001 Specification Document Location, Structure, and Domain Separation
**Description:** Specifications must reside under docs/product/specs/<domain>/<CONTEXT_ID>.md and carry matching frontmatter.

**Rationale:** Guarantees strict domain separation and predictable machine referencing of specifications.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-001-C-01 | Specification files reside in flat allowed domain subfolders (dsn, fw, game) with uppercase stem. | Static | SpecificationDocumentRule |
| P-DOC-SPC-001-C-02 | Specification frontmatter matches SPEC-<CONTEXT_ID> and context_id matches uppercase stem. | Static | SpecificationDocumentRule |

#### Examples
❌ **Incorrect:**
```python
docs/product/specs/my_spec.md
```
✅ **Correct:**
```python
docs/product/specs/dsn/DSN-CANVAS.md with id: SPEC-DSN-CANVAS
```

---

### P-DOC-SPC-003 Specification Feature Hash Presence and Integrity
**Description:** Every Feature block in a specification document must have a non-pending Hash matching its text.

**Rationale:** Prevents unhashed or stale specification entries from silently bypassing drift detection.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-003-C-01 | Feature block defines a non-pending Hash field. | Static | SpecHashIntegrityRule |
| P-DOC-SPC-003-C-02 | Recorded Feature Hash matches compute_spec_hash of the Feature description. | Static | SpecHashIntegrityRule |

#### Examples
❌ **Incorrect:**
```python
- **Hash:** `pending`
```
✅ **Correct:**
```python
- **Hash:** `a1b2c`
```

---

### P-DOC-SPC-004 Specification Feature Plain Prose Description
**Description:** Every Feature block must provide a non-empty plain prose description below its metadata bullets and must not use a '- **Description:**' metadata bullet.

**Rationale:** Ensures consistent feature formatting and prevents empty-string hashes (e3b0c).

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-004-C-01 | Feature block does not use a '- **Description:**' metadata bullet. | Static | SpecFeatureDescriptionRule |
| P-DOC-SPC-004-C-02 | Feature block has a non-empty plain prose description. | Static | SpecFeatureDescriptionRule |

#### Examples
❌ **Incorrect:**
```python
- **Description:** Some feature description.
```
✅ **Correct:**
```python
Some feature description.
```
