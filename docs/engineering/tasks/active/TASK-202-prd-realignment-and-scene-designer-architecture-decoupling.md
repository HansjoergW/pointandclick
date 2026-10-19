---
id: TASK-202
title: prd-realignment-and-scene-designer-architecture-decoupling
type: task
status: IN_PROGRESS
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-202: Refactor docs/product/prd/scene-editor.md to focus strictly on stakeholder vision and product capabilities, decoupling internal PySide6 package trees to docs/product/architecture/subsystems/scene_designer.md."
tags: [task, harness_optimization, prd, architecture, scene-editor, pacdesigner, decoupling]
---

# TASK-202: PRD Realignment & Scene Designer Architecture Decoupling

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Backlog Work Package: [WP-7.1 in docs/engineering/backlogs/spec_process_introduction_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/backlogs/spec_process_introduction_backlog.md)
  - Target PRD: [docs/product/prd/scene-editor.md](file:///c:/ieu/projects/pointAndClick/docs/product/prd/scene-editor.md)
  - Subsystem Architecture: [docs/product/architecture/subsystems/scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md)
  - ADR: [docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `25c359d2-403f-4f25-852c-cfad9dc478ec`
  - **Implementation Conversation ID:** `25c359d2-403f-4f25-852c-cfad9dc478ec`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** [TASK-202-thoughts.md](../../../scratch/TASK-202-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-202-preparation-logs.zip](./TASK-202-preparation-logs.zip)
    - Implementation Logs: [TASK-202-logs.zip](./TASK-202-logs.zip)
    - Retrospective Logs: [TASK-202-retro-logs.zip](./TASK-202-retro-logs.zip)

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
Realign `docs/product/prd/scene-editor.md` to strictly embody the Stakeholder / Product Manager / User perspective by removing low-level code implementation details (e.g. concrete PySide6 package trees like `src/pacdesigner/app`, class structures, internal dispatch plumbing). Synchronize and ensure that `docs/product/architecture/subsystems/scene_designer.md` and `ADR-009` serve as the comprehensive, authoritative technical blueprints for all `pacdesigner` code architecture.

### 2. Functional & Technical Acceptance Criteria
- [ ] **PRD Realignment (`docs/product/prd/scene-editor.md`):**
  - Section "Target Package Architecture (`src/pacdesigner/`)" is removed from the PRD.
  - The PRD focuses purely on User Personas, Authoring Workflows, Business Goals, and high-level Phased Value Delivery.
  - PRD includes clear cross-references to `docs/product/architecture/subsystems/scene_designer.md` for architectural structure and `docs/product/specs/dsn/` for atomic functional specifications.
- [ ] **Subsystem Architecture Completeness (`docs/product/architecture/subsystems/scene_designer.md`):**
  - Package structure diagram and subpackage descriptions in `scene_designer.md` are verified to be complete and accurately reflect the current `src/pacdesigner/` code organization (app, canvas, hierarchy, inspector, state, preview, commands).
  - Explicit architectural dependency rules (one-way dependency from `pacdesigner` to `pacframework.core.scene.models`, strict prohibition of reverse imports) are documented in `scene_designer.md`.
- [ ] **Integrity & Compliance Verification:**
  - Frontmatter compliance and markdown structure pass automated checks via `poetry run pytest tests/compliance/document/test_docs_frontmatter_compliance.py`.
  - Full preflight check passes via `poetry run python run_qa.py --preflight`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:**
  - Strict separation of documentation layers according to the ASE Hierarchy of Truth:
    - `PRD`: Vision, user stories, author personas, phased value delivery (Stakeholder view).
    - `Subsystem Architecture & ADR`: Package organization, component interaction, class design, patterns (Engineer view).
    - `Specifications`: Verifiable feature and constraint contracts with status and test markers (Implementation view).
- **Target Files & Work Packages:**
  - **WP1: PRD Cleanup & Restructuring**
    - Target: `docs/product/prd/scene-editor.md`
    - Action: Remove file tree and code implementation details; refine stakeholder and author personas; link to architecture blueprints.
  - **WP2: Subsystem Architecture Synchronization**
    - Target: `docs/product/architecture/subsystems/scene_designer.md`
    - Action: Incorporate complete package hierarchy and architectural boundary rules from PRD into `scene_designer.md`.
  - **WP3: Quality Gate & Validation**
    - Target: Automated document compliance and pre-flight verification.
    - Gate: `poetry run pytest tests/compliance/document/` and `poetry run python run_qa.py --preflight`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/product/prd/scene-editor.md` | Doc | 249 | -50 (reduction) | Keep |
  | `docs/product/architecture/subsystems/scene_designer.md` | Doc | 166 | +30 | Keep (<250 LOC) |

- **ADR Reference:** [ADR-009](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Documentation Changes
- [x] **PRD Realignment**
  - [MODIFY] `docs/product/prd/scene-editor.md`
- [x] **Architecture Subsystem Update**
  - [MODIFY] `docs/product/architecture/subsystems/scene_designer.md`

#### Test Code Changes
- None (Documentation refactoring validated via compliance tests).

### 3. Execution Log / Notes
- **WP1 Complete:** Refactored `docs/product/prd/scene-editor.md`. Removed low-level code package tree (`src/pacdesigner/app`, `src/pacdesigner/canvas`, etc.) and internal class references. Added explicit "User Personas & Core Workflows" section (Scene Artist & World Designer, Technical Quest & Puzzle Author) and linked directly to `scene_designer.md` and `docs/product/specs/dsn/`. Verified with `pytest tests/compliance/document/test_docs_frontmatter_compliance.py` and preflight checks.
- **WP2 Complete:** Updated `docs/product/architecture/subsystems/scene_designer.md`. Added `pacdesigner.commands` to subpackage list, embedded the detailed canonical package layout tree (`src/pacdesigner/`), and documented the architectural dependency rules (one-way framework dependency, zero reverse imports, tooling package isolation). Passed document compliance and preflight static checks.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Document Compliance:** `poetry run pytest tests/compliance/document/` (18 passed in 6.90s)
- [x] **Full QA Check & Static Analysis:** `poetry run python run_qa.py` (All checks passed in 136.62s)

### 2. Compliance Check
- [x] Frontmatter and markdown formatting conform to project standards.
- [x] Zero code/runtime regressions across all framework and demo game suites.
- [x] 100% pass across Ruff, Pyright, and pytest suites.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (136.62s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-202-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive.
