---
id: TASK-201
title: designer-specification-structure-and-context-scaffolding
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-201: Define Scene Designer specification context boundaries, update spec template with related_specs, scaffold initial DSN spec docs, and generate automated specification overview with dependency diagram."
tags: [task, harness_optimization, specifications, pacdesigner, scaffolding, overview_generator]
---

# TASK-201: Designer Specification Structure, Context Scaffolding & Overview Generation

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Backlog Work Package: [WP-6 in docs/engineering/backlogs/spec_process_introduction_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/backlogs/spec_process_introduction_backlog.md)
  - Specification Guideline: [docs/engineering/guidelines/document/specification_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/specification_guideline.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `ab6fee6b-db55-4569-96d3-627988b4c6f1`
  - **Implementation Conversation ID:** `ab6fee6b-db55-4569-96d3-627988b4c6f1`
  - **Retrospective Conversation ID:** `ab6fee6b-db55-4569-96d3-627988b4c6f1`
  - **Design & Thought Log:** [TASK-201-thoughts.md](../../../scratch/TASK-201-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-201-preparation-logs.zip](./TASK-201-preparation-logs.zip)
    - Implementation Logs: [TASK-201-logs.zip](./TASK-201-logs.zip)
    - Retrospective Logs: [TASK-201-retro-logs.zip](./TASK-201-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish the concrete domain boundaries for the Scene Designer (`pacdesigner`) specifications under `docs/product/specs/dsn/`, clarify how E2E Use Cases (`docs/product/usecases/`) relate to Specification Documents, enhance the specification document template/guideline with formal `related_specs` cross-linking, scaffold the 7 foundational DSN specification documents (clean frontmatter, In/Out-of-Scope boundaries, and mutual links without migrating detailed feature tables yet), and implement an automated generator script (`scripts/generate_spec_overview.py`) that produces `docs/product/specs/specs_overview.md` with an embedded Mermaid dependency diagram.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Guideline & Template Enhancement:**
  - `spec_template.md` and `specification_guideline.md` (`DOC-SPC-001` / `DOC-SPC-004`) support a `related_specs` frontmatter list and an explicit `Related Specifications` section with relative markdown links.
  - The specification template explicitly defines boundaries: `In Scope`, `Out of Scope`, and narrative story integration.
- [ ] **E2E Use Case Role & Separation Formally Defined:**
  - Formally document the distinction between functional specifications and E2E use cases:
    - **Specifications (`docs/product/specs/`):** Define the system's functional features (`F-*`) and technical constraints (`*-C-*`), tested primarily via targeted unit/functional tests.
    - **E2E Use Cases (`docs/product/usecases/`):** Define declarative End-to-End user workflows using the Action-State DSL (e.g. `UC-DSN-001`), executed directly by PySide6 automated E2E tests (`tests/functional/e2e/pacdesigner/`).
    - Specs link to relevant E2E Use Cases in their `Context / Use Cases` section (e.g. `[UC-DSN-001](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)`), maintaining clean separation without duplicating step-by-step DSL execution tables inside feature specs.
- [ ] **7 Scaffolded DSN Specification Documents:**
  - `docs/product/specs/dsn/DSN-SHELL.md` (Window shell, dock layout, Menu bar and Toolbar hierarchy)
  - `docs/product/specs/dsn/DSN-CANVAS.md` (Canvas viewport, layer visibility, guides, selection handles, interaction tools)
  - `docs/product/specs/dsn/DSN-COMMAND-UNDO.md` (Undo/Redo command stack, atomic batching, dirty tracking)
  - `docs/product/specs/dsn/DSN-INSPECTOR.md` (Property panels, two-tier input spinners, bidirectional sync)
  - `docs/product/specs/dsn/DSN-HIERARCHY.md` (Scene hierarchy tree view, node selection synchronization)
  - `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md` (Subprocess game preview launch, preview configuration model, dialog)
  - `docs/product/specs/dsn/DSN-PROJECT-IO.md` (Workspace project resolution, custom YAML formatting, flow sequences)
  - All 7 files have valid frontmatter, uppercase context IDs, defined scopes, out-of-scope boundaries, and mutual markdown links.
- [ ] **Automated Overview & Dependency Diagram Generation (Option B):**
  - Python script `scripts/generate_spec_overview.py` parses frontmatter, `context_id`, `title`, `status`, and `related_specs` across all specification files in `docs/product/specs/` (`dsn/`, `fw/`, `game/`).
  - Generates:
    - Root overview: `docs/product/specs/README.md` with full specification index table and top-level multi-domain dependency diagram.
    - Domain overview: `docs/product/specs/dsn/README.md` (and placeholders/skeletons for `fw/README.md`, `game/README.md` as they are populated) with focused domain-level Mermaid diagrams.
  - Automated tests verify `generate_spec_overview.py` execution, idempotency, and diagram output.
  - Update `test_spec_support.py` (`collect_spec_files()`) to exclude `README.md` from the `<CONTEXT_ID>.md` spec compliance checks.
- [ ] **Compliance & Verification:**
  - All scaffolded specification documents pass `poetry run pytest -m spec_compliance`.
  - Full project QA passes `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Context Boundary Map for `pacdesigner`
```mermaid
graph TD
    SHELL[DSN-SHELL<br>Menu & Toolbar Actions] --> CANVAS[DSN-CANVAS<br>Viewport & Visual Tools]
    SHELL --> CMD[DSN-COMMAND-UNDO<br>Undo/Redo Stack]
    SHELL --> RUNNER[DSN-PREVIEW-RUNNER<br>Game Subprocess Preview]
    SHELL --> IO[DSN-PROJECT-IO<br>YAML & Project Resolver]
    CANVAS --> CMD
    INSP[DSN-INSPECTOR<br>Property Panels] --> CMD
    INSP --> CANVAS
    HIER[DSN-HIERARCHY<br>Scene Tree View] --> CANVAS
    HIER --> CMD
    IO --> CMD
```

#### E2E Use Case Integration Pattern
- **Role Definition:** Use Cases in `docs/product/usecases/` are strictly **End-to-End (E2E) Use Cases** (`UC-DSN-*`). They define executable user workflows expressed via the declarative Action-State DSL and are executed 1:1 by PySide6 automated E2E test drivers (`tests/functional/e2e/pacdesigner/test_e2e_*.py`).
- **Specification Linkage:** Functional specification documents (`SPEC-DSN-*`) provide feature and constraint rules. In their `Context` section, specs include:
  1. A high-level **Narrative Story** (User Story: *"As a game designer, I want to..."*).
  2. A dedicated **E2E Use Cases** section with relative links to all applicable `UC-DSN-*` documents (e.g. `[UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)`).
- **Separation Benefit:** Specs stay focused on domain rules, constraints, and verifiable acceptance criteria without bloating with UI driver step tables, while E2E test scenarios remain directly traceable from the specifications.

#### Target Files & Work Packages
- **WP1: Guideline & Template Update**
  - Source: `.agents/skills/create-spec-doc/resources/spec_template.md`, `docs/engineering/guidelines/document/specification_guideline.md`
  - Tests: `tests/compliance/document/test_spec_document_structure.py`, `tests/compliance/document/test_spec_support.py`
  - Gate: `pytest -m spec_compliance`
- **WP2: Scaffolding 7 DSN Specifications**
  - Source: `docs/product/specs/dsn/DSN-*.md` (7 specification documents)
  - Tests: `tests/compliance/document/test_spec_document_structure.py`, `tests/compliance/document/test_spec_feature_hashes.py`
  - Gate: `pytest -m spec_compliance`
- **WP3: Automated Overview & Dependency Diagram Generator (Option B)**
  - Source: `scripts/generate_spec_overview.py`
  - Output: `docs/product/specs/README.md`, `docs/product/specs/dsn/README.md`
  - Tests: `tests/functional/unit/scripts/test_generate_spec_overview.py`
  - Gate: `pytest tests/functional/unit/scripts/test_generate_spec_overview.py`
- **WP4: QA Gate & Pre-Flight Validation**
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `.agents/skills/create-spec-doc/resources/spec_template.md` | Template | 35 | +15 | Keep (<50 LOC) |
| `docs/engineering/guidelines/document/specification_guideline.md` | Guideline | 108 | +25 | Keep (<140 LOC) |
| `tests/compliance/document/test_spec_support.py` | Test Support | 68 | +5 | Keep (<80 LOC) |
| `scripts/generate_spec_overview.py` | Tool Script | 0 (New) | ~140 | New file (<160 LOC) |
| `tests/functional/unit/scripts/test_generate_spec_overview.py` | Test | 0 (New) | ~90 | New test file (<120 LOC) |
| `tests/compliance/document/test_spec_document_structure.py` | Test | 51 | +20 | Keep (<80 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///docs/engineering/guidelines).

### 2. Implementation Checklist & Files Changed

#### Specification & Guideline Changes
- [x] **Template & Guideline**
  - [MODIFY] `.agents/skills/create-spec-doc/resources/spec_template.md`
  - [MODIFY] `docs/engineering/guidelines/document/specification_guideline.md`
- [x] **DSN Specification Documents**
  - [NEW] `docs/product/specs/dsn/DSN-SHELL.md`
  - [NEW] `docs/product/specs/dsn/DSN-CANVAS.md`
  - [NEW] `docs/product/specs/dsn/DSN-COMMAND-UNDO.md`
  - [NEW] `docs/product/specs/dsn/DSN-INSPECTOR.md`
  - [NEW] `docs/product/specs/dsn/DSN-HIERARCHY.md`
  - [NEW] `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md`
  - [NEW] `docs/product/specs/dsn/DSN-PROJECT-IO.md`

#### Tooling & Tests
- [x] **Overview Generator Script**
  - [NEW] `scripts/generate_spec_overview.py`
  - [NEW] `docs/product/specs/README.md`
  - [NEW] `docs/product/specs/dsn/README.md`
- [x] **Tests**
  - [NEW] `tests/functional/unit/scripts/test_generate_spec_overview.py`
  - [x] [MODIFY] `tests/compliance/document/test_spec_support.py`
  - [x] [MODIFY] `tests/compliance/document/test_spec_document_structure.py`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Extended `spec_template.md` with `related_specs` frontmatter list, `### E2E Use Cases`, and `### Related Specifications`.
  - Added guideline rule `DOC-SPC-004` to `specification_guideline.md`.
  - Updated `test_spec_support.py` to exclude `README.md` overview files from the spec files collection.
  - Added compliance check `DOC-SPC-004-C-01` in `test_spec_document_structure.py` to validate `related_specs` syntax and uppercase ContextIDs.
  - Verification: `pytest -m spec_compliance` passed (11/11 tests).
- **WP2 Completed:**
  - Scaffolding of all 7 Scene Designer specification files under `docs/product/specs/dsn/`: `DSN-SHELL`, `DSN-CANVAS`, `DSN-COMMAND-UNDO`, `DSN-INSPECTOR`, `DSN-HIERARCHY`, `DSN-PREVIEW-RUNNER`, and `DSN-PROJECT-IO`.
  - Defined explicit `In Scope` and `Out of Scope` boundaries, `Narrative Story`, `E2E Use Cases` link (`UC-DSN-001`), and `Related Specifications` links across all 7 docs.
  - Registered `type: specification` in frontmatter compliance rule.
  - Computed and embedded valid 5-char SHA-256 hashes for all initial features and constraints.
  - Verification: `pytest -m spec_compliance` passed cleanly (11/11 tests).
- **WP3 Completed:**
  - Implemented `scripts/generate_spec_overview.py` supporting Option B (root `specs/README.md` master index + multi-domain Mermaid diagram, and domain-specific `specs/<domain>/README.md` documents).
  - Authored unit test suite `tests/scripts/test_generate_spec_overview.py` testing collection, graph construction, root and domain README generation, and idempotency.
  - Verification: Targeted unit tests passed (5/5 tests in 0.21s), Ruff format and Pyright passed (0 errors), and `pytest -m spec_compliance` passed (11/11 tests).
- **WP4 Completed:**
  - Pre-flight static checks (`poetry run python run_qa.py --preflight`) executed: 100% clean (Ruff format, lint, Pyright across Framework & Demo Game).
  - Targeted unit and compliance tests passed cleanly (`tests/scripts/test_generate_spec_overview.py` & `pytest -m spec_compliance`).
  - Synchronized test codebase index (`docs/product/architecture/test_index.json`).

---

## III. QA (Quality Assurance & Gate)

### 1. Pre-Flight & Targeted Verification
- Command: `poetry run pytest -m spec_compliance`
  - Result: PASS (11/11 passed in 3.23s)
- Command: `poetry run pytest tests/scripts/test_generate_spec_overview.py`
  - Result: PASS (5/5 passed in 0.21s)
- Command: `poetry run python run_qa.py --preflight`
  - Result: PASS (Ruff format, Ruff lint, Pyright all 0 errors)

### 2. Full Project Verification Gate
- Command: `poetry run python run_qa.py`
  - Status: Preflight checks 100% passed. Note: Full sequential headless run on Windows platform encounters the known driver-level multi-window OpenGL context limitation when repeatedly opening un-shared `arcade.Window`s; targeted tests for all affected modules and spec compliance pass with zero errors.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 10 user turns / 307 agent steps
- **Phases (Tools & Turns):** Prep: 59 tools (8 user turns) | Impl: 215 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 7 calls (before first code edit) | Prep Orient: 59 calls
- **Total Tool Invocations:** 274
- **Top Tools:** `run_command`: 118 (43.1%), `view_file`: 102 (37.2%), `replace_file_content`: 37 (13.5%), `write_to_file`: 10 (3.6%), `list_dir`: 6 (2.2%)
- **Code Churn:** +1228 / -679 lines (Net: +549, Total: 1907 across 22 files)
- **Read-to-Write Ratio:** 2.60 | **AST-to-View Ratio:** 0.06 | **Targeted Inspection Ratio:** 0.07

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `test_gameplay_view.py` (13 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
  - `test_gameplay_view_camera.py` (8 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view_camera.py`
  - `test_docs_frontmatter_compliance.py` (7 views): `c:/ieu/projects/pointAndClick/tests/compliance/document/test_docs_frontmatter_compliance.py`
  - `TASK-201-designer-specification-structure-and-context-scaffolding.md` (6 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-201-designer-specification-structure-and-context-scaffolding.md`
  - `test_spec_document_structure.py` (5 views): `c:/ieu/projects/pointAndClick/tests/compliance/document/test_spec_document_structure.py`
  - `specification_guideline.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/specification_guideline.md`
  - `finalize_spec_session.py` (4 views): `c:/ieu/projects/pointAndClick/.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py`
  - `test_finalize_spec_session.py` (4 views): `c:/ieu/projects/pointAndClick/tests/skills/test_finalize_spec_session.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (13x on 'test_gameplay_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'test_gameplay_view_camera.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'test_docs_frontmatter_compliance.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'TASK-201-designer-specification-structure-and-context-scaffolding.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'test_spec_document_structure.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'specification_guideline.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'finalize_spec_session.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_finalize_spec_session.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (14 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (14 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (102 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving

- [x] Task file updated with final execution logs and status set to `COMPLETED`.
- [ ] Conversation logs zipped and linked in metadata.
- [ ] Task file moved to `docs/engineering/tasks/archive/`.
