---
id: TASK-199
title: specification-process-foundation-and-compliance
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-199: Implement specification document standard, templates, guidelines, and compliance tests."
tags: [task, harness_optimization, specification, compliance, guidelines]
---

# TASK-199: Specification Process Foundation and Compliance

## metadata
- **Status:** COMPLETED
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
- [x] Directory structure `docs/product/specs/dsn/`, `docs/product/specs/fw/`, and `docs/product/specs/game/` exists with `.gitkeep` files.
- [x] Specification template is placed in `.agents/skills/create-spec-doc/resources/spec_template.md` with complete reference structure (YAML frontmatter, Context section, Feature chapters, Constraints markdown table, and References section).
- [x] Guideline document `docs/engineering/guidelines/document/specification_guideline.md` is registered and conforms to guideline formatting standards.
- [x] `tests/compliance/document/test_specification_documents.py` is implemented, marked with `@pytest.mark.compliance`, and validates all specification documents under `docs/product/specs/`.
- [x] Compliance enforces that `status: IMPLEMENTED` implies `tested: true`, while `DRAFT` and `DEFINED` with `tested: false` are permitted.
- [x] Compliance enforces that every item marked `tested: true` is backed by at least one matching `@pytest.mark.feature(id)` or `@pytest.mark.constraint(id)` in `tests/`.
- [x] `pyproject.toml` registers `feature` and `constraint` markers under `[tool.pytest.ini_options].markers`.
- [x] The targeted compliance suite passes cleanly: `poetry run pytest tests/compliance/document/test_specification_documents.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages
- **WP1 (Spec Directories & Template):**
  - Create directories: `docs/product/specs/dsn/`, `docs/product/specs/fw/`, and `docs/product/specs/game/`.
  - Create template: `.agents/skills/create-spec-doc/resources/spec_template.md`.
- **WP2 (Guideline Definition):**
  - Create `docs/engineering/guidelines/document/specification_guideline.md` with rules `DOC-SPC-001`, `DOC-SPC-002`, `DOC-SPC-003`.
- **WP3 (Pytest Marker Registration):**
  - Register `feature` and `constraint` in `pyproject.toml`.
- **WP4 (Compliance Test Suite):**
  - Implement `tests/compliance/document/test_specification_documents.py` covering all DOC-SPC checklist items.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| File Path | Current LOC | Estimated Change | Projected LOC | Status |
| :--- | :--- | :--- | :--- | :--- |
| `tests/compliance/document/test_specification_documents.py` | 0 (New) | +256 | 256 | OK (< 400 LOC) |
| `pyproject.toml` | 134 | +4 | 138 | OK (< 400 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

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
- [x] **WP4: Compliance Test Suite**
  - Created `tests/compliance/document/test_specification_documents.py` covering:
    - `DOC-SPC-001-C-01`: Placement and uppercase filename
    - `DOC-SPC-001-C-02`: YAML Frontmatter validation
    - `DOC-SPC-002-C-01`: Feature context ID and ascending sequence
    - `DOC-SPC-002-C-02`: Valid statuses (`DRAFT`, `DEFINED`, `IMPLEMENTED`, `RETIRED`)
    - `DOC-SPC-003-C-01`: `IMPLEMENTED` requires `tested: true`
    - `DOC-SPC-003-C-02`: `tested: true` items verified against `@pytest.mark.feature/constraint` in `tests/`
    - `DOC-SPC-003-C-03`: Anchor and file reference resolution

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification (Optimized Harness Gate)
- [x] **Static Analysis & Pre-Flight:** `poetry run python run_qa.py --preflight` (PASSED: Ruff Format, Ruff Lint, Pyright Type Check across framework and demo_game)
- [x] **Targeted Compliance Tests:** `poetry run pytest tests/compliance/document/test_specification_documents.py` (7 passed in 0.16s)
- [x] **Full Compliance Suite:** `poetry run pytest tests/compliance/` (106 passed in 30.40s)

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 21 user turns / 259 agent steps
- **Phases (Tools & Turns):** Prep: 9 tools (2 user turns) | Impl: 224 tools (19 user turns)
- **Orientation Overhead:** Impl Orient: 119 calls (before first code edit) | Prep Orient: 9 calls
- **Total Tool Invocations:** 233
- **Top Tools:** `run_command`: 104 (44.6%), `view_file`: 58 (24.9%), `replace_file_content`: 25 (10.7%), `write_to_file`: 16 (6.9%), `list_dir`: 11 (4.7%)
- **Code Churn:** +897 / -354 lines (Net: +543, Total: 1251 across 20 files)
- **Read-to-Write Ratio:** 1.90 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `spec_process_introduction_backlog.md` (12 views): `c:/ieu/projects/pointAndClick/docs/engineering/backlogs/spec_process_introduction_backlog.md`
  - `TASK-199-specification-process-foundation-and-compliance.md` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-199-specification-process-foundation-and-compliance.md`
  - `pyproject.toml` (4 views): `c:/ieu/projects/pointAndClick/pyproject.toml`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (12x on 'spec_process_introduction_backlog.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'TASK-199-specification-process-foundation-and-compliance.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'pyproject.toml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (119 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (6 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (58 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Specification Clean Directory Principle:** Storing specification templates inside skill resources (`.agents/skills/create-spec-doc/resources/spec_template.md`) rather than in `docs/product/specs/` cleanly prevents template placeholders from triggering compliance test false-positives.
- **Pragmatic Quality Gates in Solo Projects:** Focusing compliance rules on structural integrity (uppercase ContextID matching filename, ascending sequence with allowed gaps, and verified `tested: true` markers) rather than micro-policing (like rigid sentence length regexes) delivers high maintainability with zero developer friction.
- **Automated SpecSession Archiving:** Providing `finalize_spec_session.py` with an automated pre-flight test gate ensures that closing a specification session is as deterministic and traceably archived as closing an implementation task.


## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-199-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit and merge.
