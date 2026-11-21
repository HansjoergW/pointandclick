---
id: TASK-262
title: Resolve Open DSN-COMMAND-UNDO and DSN-HIERARCHY Spec Constraints
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-262: Verify and promote remaining DEFINED/DRAFT features in DSN-COMMAND-UNDO.md, DSN-HIERARCHY.md, and DSN-INSPECTOR.md to IMPLEMENTED / Tested: true."
tags: [task, feature_implementation, pacdesigner, hierarchy, command_undo, specs]
---

# TASK-262: Resolve Open DSN-COMMAND-UNDO and DSN-HIERARCHY Spec Constraints

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs:
    - [DSN-COMMAND-UNDO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-COMMAND-UNDO.md)
    - [DSN-HIERARCHY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md)
    - [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d948c3da-0c06-4337-a8f5-964bcfa9f09f`
  - **Implementation Conversation ID:** `d948c3da-0c06-4337-a8f5-964bcfa9f09f`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-262-thoughts.md](../../../scratch/TASK-262-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-262-preparation-logs.zip](./TASK-262-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-262-logs.zip](./TASK-262-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-262-retro-logs.zip](./TASK-262-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Verify and promote all remaining `DEFINED` and `DRAFT` features across `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` to `IMPLEMENTED` / `Tested: true` status.

#### Metadata-Only Promotions (Constraints Already `IMPLEMENTED` / `Tested: true`)
- **`DSN-COMMAND-UNDO.md`:**
  - `F-DSN-COMMAND-UNDO-004` — Window-Level Undo Forwarding from Focused Input Editors (`Status: DEFINED`, `Tested: false`; `C-001` & `C-002` already `IMPLEMENTED` / `true`).
- **`DSN-HIERARCHY.md`:**
  - `F-DSN-HIERARCHY-001` — Scene Element Hierarchy Tree Navigation (`Status: DEFINED`, `Tested: false`; `C-001`..`C-012` already `IMPLEMENTED` / `true`).
  - `F-DSN-HIERARCHY-003` — Layer and Entity Visibility Toggles in Hierarchy (`Status: DEFINED`, `Tested: false`; `C-001`..`C-010` already `IMPLEMENTED` / `true`).
  - `F-DSN-HIERARCHY-005` — Scene Entity Creation and Deletion Lifecycle (`Status: DEFINED`, `Tested: false`; `C-001` & `C-002` already `IMPLEMENTED` / `true`).
  - `F-DSN-HIERARCHY-006` — Parallax Scenery Layers Tree Integration (`Status: DRAFT`, `Tested: false`; `C-001` & `C-002` already `IMPLEMENTED` / `true`).
- **`DSN-INSPECTOR.md`:**
  - `F-DSN-INSPECTOR-011` — Drawing Perspective Scaling & Bidirectional Vertex Selection Sync (`Status: DEFINED`, `Tested: false`; `C-001` & `C-002` already `IMPLEMENTED` / `true`).
  - `F-DSN-INSPECTOR-012` — World Bounds & Parallax Layer Inspector (`Status: DRAFT`, `Tested: false`; `C-001` & `C-002` already `IMPLEMENTED` / `true`).

### 2. Functional & Technical Acceptance Criteria
- [ ] Criterion 1: All features and constraints in `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` have valid, up-to-date hashes (e.g., fixing missing/placeholder `00000` hashes in `F-DSN-INSPECTOR-012` and `F-DSN-HIERARCHY-006`).
- [ ] Criterion 2: All 7 remaining features (`F-DSN-COMMAND-UNDO-004`, `F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-003`, `F-DSN-HIERARCHY-005`, `F-DSN-HIERARCHY-006`, `F-DSN-INSPECTOR-011`, `F-DSN-INSPECTOR-012`) and their constraints have corresponding tests matching the current specifications, with accurate `@pytest.mark.spec(...)` / traceability markers (any missing tests are created).
- [ ] Criterion 3: All features and constraints in `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` are promoted to `IMPLEMENTED` with `Tested: true` and valid hashes.
- [ ] Criterion 4: Full QA suite (`poetry run python run_qa.py`) passes without errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
- **Data Model Changes:** [TBD during elaboration]
- **Interface & API Changes:** [TBD during elaboration]
- **Design Decisions & Patterns:** [TBD during elaboration]
- **Declarative Overrides & Behavior Suppression:** None
- **Target Files & Work Packages:**
  - **WP1: Spec Hash Synchronization**
    - Ensure all features and constraints in `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` have valid, up-to-date hashes (including `F-DSN-INSPECTOR-012` and `F-DSN-HIERARCHY-006`).
    - Gate: Spec hash/drift check (`poetry run python -m tools.spec_governance.drift --json` or hash sync tool).
  - **WP2: Test Coverage & Spec Marker Alignment**
    - Verify that tests exist for all features and constraints in `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` matching the current specifications.
    - Verify that all test markers are accurate; create any missing tests.
    - Ensure all features are tested.
    - Gate: Targeted `poetry run pytest` on affected test files + `poetry run python run_qa.py --preflight`.
  - **WP3: Specification Document Promotion**
    - Explicitly verify that **all** features in `DSN-COMMAND-UNDO.md`, `DSN-HIERARCHY.md`, and `DSN-INSPECTOR.md` are checked and have `Status: IMPLEMENTED`, `Tested: true`, and valid hashes.
    - Check off each verified feature in the checklist under Section II (`HOW (Implementation Log)`).
    - Gate: Spec governance / drift verification.
  - **WP4: Full QA Run**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate).
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | [TBD] | Source | ... | ... | Keep / Split |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Spec Feature Verification Checklist (WP3)
- **DSN-COMMAND-UNDO.md:**
  - [x] `F-DSN-COMMAND-UNDO-001` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-COMMAND-UNDO-002` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-COMMAND-UNDO-003` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-COMMAND-UNDO-004` (`IMPLEMENTED`, `Tested: true`, valid hash)
- **DSN-HIERARCHY.md:**
  - [x] `F-DSN-HIERARCHY-001` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-HIERARCHY-002` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-HIERARCHY-003` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-HIERARCHY-005` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-HIERARCHY-006` (`IMPLEMENTED`, `Tested: true`, valid hash)
- **DSN-INSPECTOR.md:**
  - [x] `F-DSN-INSPECTOR-001`..`010` (`IMPLEMENTED`, `Tested: true`, valid hashes)
  - [x] `F-DSN-INSPECTOR-011` (`IMPLEMENTED`, `Tested: true`, valid hash)
  - [x] `F-DSN-INSPECTOR-012` (`IMPLEMENTED`, `Tested: true`, valid hash)

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/hierarchy/ tests/functional/unit/pacdesigner/commands/ tests/functional/unit/pacdesigner/inspector/ -q` (85 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (14/14 checks passed in 139.82s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
All checks passed! (14/14 checks in 139.82s)
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 16 user turns / 50 agent steps
- **Phases (Tools & Turns):** Prep: 29 tools (10 user turns) | Impl: 40 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 20 calls (before first code edit) | Prep Orient: 29 calls
- **Total Tool Invocations:** 69
- **Top Tools:** `run_command`: 28 (40.6%), `edit_file`: 24 (34.8%), `read_file`: 15 (21.7%), `write_file`: 2 (2.9%)
- **Code Churn:** +207 / -120 lines (Net: +87, Total: 327 across 7 files)
- **Read-to-Write Ratio:** 7.30 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.07

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (20 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Extensive file inspections (15 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-262-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
