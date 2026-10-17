---
id: TASK-199
title: specification-process-foundation-and-compliance
type: task
status: in_progress
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-199: Implement specification document standard, templates, guidelines, and compliance tests."
tags: [task, harness_optimization, specification, compliance, guidelines]
---

# TASK-199: Specification Process Foundation and Compliance

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Backlog: [spec_process_introduction_backlog.md](../../backlogs/spec_process_introduction_backlog.md) (WP-1 & WP-2)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a31f0145-9dee-4320-910c-ffb108fbfe57`
  - **Implementation Conversation ID:** `a31f0145-9dee-4320-910c-ffb108fbfe57`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-199-logs.zip](./TASK-199-logs.zip)
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Targeted Quality Gate:** Fast static pre-flight (`poetry run python run_qa.py --preflight`) and compliance test verification (`poetry run pytest tests/compliance/`).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish the foundational standard and automated compliance framework for context-bounded **Specification Documents** (`docs/product/specs/`):
1. **Specification Directories & Template:** Provision domain directories `docs/product/specs/dsn/`, `docs/product/specs/fw/`, and `docs/product/specs/game/`. Store the reusable specification template in skill resources (`.agents/skills/create-spec-doc/resources/spec_template.md`), keeping `docs/product/specs/` clean for active specifications only.
2. **Engineering Guideline:** Author guideline rule(s) under `docs/engineering/guidelines/documentation/specification_guideline.md` specifying document layout, uppercase ContextID conventions (`DSN-`, `FW-`, `GAME-`), optional Constraints tables, and status/tested rules.
3. **Automated Compliance Verification:** Create `tests/compliance/test_specification_documents.py` to validate frontmatter, ContextID conventions, ascending sequence (with allowed gaps), reference anchors, consistent context matching, and that any `IMPLEMENTED` item strictly has `tested: true`.
4. **Pytest Markers for Traceability:** Register `@pytest.mark.feature(id)` and `@pytest.mark.constraint(id)` in `pyproject.toml` and implement automated verification ensuring that every item with `tested: true` is matched by at least one test marker in `tests/`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Directory structure `docs/product/specs/dsn/`, `docs/product/specs/fw/`, and `docs/product/specs/game/` exists with `.gitkeep` files.
- [ ] Specification template is placed in `.agents/skills/create-spec-doc/resources/spec_template.md` with complete reference structure (YAML frontmatter, Context section, Feature chapters, Constraints markdown table, and References section).
- [ ] Guideline document `docs/engineering/guidelines/documentation/specification_guideline.md` is registered and conforms to guideline formatting standards.
- [ ] `tests/compliance/test_specification_documents.py` is implemented, marked with `@pytest.mark.compliance`, and validates all specification documents under `docs/product/specs/`.
- [ ] Compliance enforces that `status: IMPLEMENTED` implies `tested: true`, while `DRAFT` and `DEFINED` with `tested: false` are permitted.
- [ ] Compliance enforces that every item marked `tested: true` is backed by at least one matching `@pytest.mark.feature(id)` or `@pytest.mark.constraint(id)` in `tests/`.
- [ ] `pyproject.toml` registers `feature` and `constraint` markers under `[tool.pytest.ini_options].markers`.
- [ ] The targeted compliance suite passes cleanly: `poetry run pytest tests/compliance/test_specification_documents.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages
- **WP1 (Spec Directories & Template):**
  - Create directories: `docs/product/specs/dsn/` and `docs/product/specs/fw/`.
  - Create template: `docs/product/specs/_template.md`.
- **WP2 (Guideline Definition):**
  - Create `docs/engineering/guidelines/documentation/specification_guideline.md` with rule IDs (e.g. `DOC-SPC-001`, `DOC-SPC-002`).
- **WP3 (Pytest Marker Registration):**
  - Register `feature` and `constraint` in `pyproject.toml`.
- **WP4 (Compliance Test Suite):**
  - Implement `tests/compliance/test_specification_documents.py` covering:
    - Frontmatter validation (`id`, `context_id`, `status`).
    - File path and uppercase ContextID matching (`<DOMAIN>/<CONTEXT_ID>.md`).
    - All features within a document sharing the document's `context_id`.
    - Constraints table structure and ascending numbering.
    - Reference links resolving to anchors or files.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| File Path | Current LOC | Estimated Change | Projected LOC | Status |
| :--- | :--- | :--- | :--- | :--- |
| `tests/compliance/test_specification_documents.py` | 0 (New) | +150 | 150 | OK (< 400 LOC) |
| `pyproject.toml` | 134 | +4 | 138 | OK (< 400 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed
- [x] **WP1: Spec Directories & Template**
  - Created `docs/product/specs/dsn/.gitkeep`
  - Created `docs/product/specs/fw/.gitkeep`
  - Created `docs/product/specs/game/.gitkeep`
  - Created reusable template `.agents/skills/create-spec-doc/resources/spec_template.md` (clean directory principle: templates outside `docs/product/specs/`)
- [x] **WP2: Guideline Definition**
  - Created `docs/engineering/guidelines/document/specification_guideline.md`
  - Registered rules:
    - `DOC-SPC-001`: Specification Document Location, Structure, and Domain Separation
    - `DOC-SPC-002`: Feature and Constraint Hierarchy & ID Formatting
    - `DOC-SPC-003`: Traceability and Implementation Integrity
- [x] **WP3: Pytest Marker Registration**
  - Registered `@pytest.mark.feature` in `pyproject.toml`
  - Registered `@pytest.mark.constraint` in `pyproject.toml`
- [ ] **WP4: Compliance Test Suite**

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification (Optimized Harness Gate)
*Note: Since this task modifies documentation, schemas, and test compliance harness without touching engine/runtime code, the quality gate focuses on preflight linting and targeted compliance testing.*
- [ ] **Static Analysis & Pre-Flight:** `poetry run python run_qa.py --preflight`
- [ ] **Targeted Compliance Tests:** `poetry run pytest tests/compliance/test_specification_documents.py`
- [ ] **Full Compliance Suite:** `poetry run pytest tests/compliance/`

---

## IV. Retrospective & Efficiency Analysis
*(Populated during task closing via finalize-task)*

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-199-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit and merge.
