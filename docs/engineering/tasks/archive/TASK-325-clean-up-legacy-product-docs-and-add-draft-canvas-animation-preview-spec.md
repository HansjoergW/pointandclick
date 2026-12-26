---
id: TASK-325
title: Clean Up Legacy Product Docs and Add Draft Canvas Animation Preview Spec
type: task
status: validating
task_type: GENERAL
description: "Task TASK-325: Clean Up Legacy Product Docs and Add Draft Canvas Animation Preview Spec."
tags: [task, general]
---

# TASK-325: Clean Up Legacy Product Docs and Add Draft Canvas Animation Preview Spec

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Specification: [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-018`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `20ee7a8f-836c-4f7e-8747-f90f6a5e52cd`
  - **Implementation Conversation ID:** `20ee7a8f-836c-4f7e-8747-f90f6a5e52cd`
  - **Retrospective Conversation ID:** `20ee7a8f-836c-4f7e-8747-f90f6a5e52cd`
  - **Design & Thought Log:** [TASK-325-thoughts.md](../../../scratch/TASK-325-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-325-preparation-logs.zip](./TASK-325-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-325-logs.zip](./TASK-325-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-325-retro-logs.zip](./TASK-325-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Audit and remove obsolete pre-specification documentation folders (`docs/product/requirements/`, `docs/product/prd/`, `docs/product/design/`, `docs/product/feature/`) and their superseded skills (`create-requirement`, `create-prd`), clean up stale references across repository guidelines/skills/scripts, and capture the remaining unmigrated designer canvas live animation & movement preview concept as a `DRAFT` feature (`F-DSN-CANVAS-018`) in `docs/product/specs/dsn/DSN-CANVAS.md`.

### 2. Functional & Technical Acceptance Criteria
- [x] Verify 100% migration of `docs/product/requirements/`, `docs/product/prd/`, `docs/product/design/`, and `docs/product/feature/` into `docs/product/specs/`, then delete those four directories and the obsolete `create-requirement` and `create-prd` skills.
- [x] Remove stale references to the deleted folders and skills in `.agents/AGENTS.md`, `.agents/skills/review-task/SKILL.md`, `.agents/skills/grill-with-docs/SKILL.md`, `docs/engineering/tasks/task_template.md`, and `scripts/migrate_docs_frontmatter.py`.
- [x] Capture the general in-canvas live entity animation & movement preview concept (GamePane playback, EditorPane lock, Z-order & perspective scaling parity, wide/parallax scrollbar scrubbing during playback) as `DRAFT` feature `F-DSN-CANVAS-018` in `docs/product/specs/dsn/DSN-CANVAS.md` with valid spec hashes and regenerated spec overviews.
- [x] Full QA verification (`poetry run python run_qa.py`) passes cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:** Consolidate `docs/product/` strictly around `architecture/`, `specs/`, and `usecases/` as the single source of truth; preserve the in-canvas live entity animation preview concept as a formal `DRAFT` feature (`F-DSN-CANVAS-018`) in `DSN-CANVAS.md`.
- **Target Files & Work Packages:**
  - [x] **WP1: Audit, Delete Legacy Product Folders & Clean Up References**
    - Deleted: `docs/product/requirements/`, `docs/product/prd/`, `docs/product/design/`, `docs/product/feature/`, `.agents/skills/create-requirement/`, `.agents/skills/create-prd/`
    - Updated: `.agents/AGENTS.md`, `.agents/skills/review-task/SKILL.md`, `.agents/skills/grill-with-docs/SKILL.md`, `docs/engineering/tasks/task_template.md`, `scripts/migrate_docs_frontmatter.py`
  - [x] **WP2: Add Draft Feature `F-DSN-CANVAS-018` & Regenerate Spec Overviews**
    - Updated: `docs/product/specs/dsn/DSN-CANVAS.md`, `docs/product/specs/README.md`, `docs/product/specs/dsn/README.md`
  - [x] **WP3: Full QA Gate & Archiving**
    - Verification: `poetry run python run_qa.py` -> commit `75890fe8` -> `finalize_task.py TASK-325`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `scripts/migrate_docs_frontmatter.py` | Script | 288 | -28 | Keep (shrunk) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Documentation, Skills & Script Changes
- [x] **Legacy Product Docs & Obsolete Skills**
  - [DELETE] `docs/product/requirements/` (`REQ-071-parallax-layering.md`, `REQ-072-camera-effects-and-zooming.md`, `requirement_template.md`)
  - [DELETE] `docs/product/prd/scene-editor.md`
  - [DELETE] `docs/product/design/` (`designer_toolbar_menu_proposal.md`, `layout.md`)
  - [DELETE] `docs/product/feature/` (`audio.md`, `cutscenes.md`, `dynamic_entity_navigation.md`, `events_and_extensibility.md`)
  - [DELETE] `.agents/skills/create-requirement/SKILL.md`, `.agents/skills/create-prd/SKILL.md`
- [x] **Reference Cleanup & Spec Update**
  - [MODIFY] `.agents/AGENTS.md`, `.agents/skills/review-task/SKILL.md`, `.agents/skills/grill-with-docs/SKILL.md`, `docs/engineering/tasks/task_template.md`, `scripts/migrate_docs_frontmatter.py`
  - [MODIFY] `docs/product/specs/dsn/DSN-CANVAS.md` (added `F-DSN-CANVAS-018` `DRAFT` with computed hashes `8ddd9`, `5a77f`, `ee321`, `b5488`, `c3342`)
  - [MODIFY] `docs/product/specs/README.md`, `docs/product/specs/dsn/README.md` (regenerated via `tools.ase_compliance.governance.spec.overview`)

### 3. Execution Log / Notes
- Audited every file under `docs/product/requirements/`, `prd/`, `design/`, and `feature/` against `docs/product/specs/` (`FW-*`, `DSN-*`, `GAME-*`) confirming 100% coverage of active features.
- Captured the unmigrated live canvas animation preview concept (`PRD-EDT-005C` + user's GamePane/EditorPane lock, Z-order parity, and wide-scene parallax scrolling design thoughts) as `F-DSN-CANVAS-018` (`DRAFT`) in `DSN-CANVAS.md`.
- Committed cleanup and spec changes cleanly in `75890fe8`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Preflight Static Checks:** `poetry run python run_qa.py --preflight` -> PASS
- [x] **Full QA Suite (Linting/Formatting/Typing/Compliance/Pytest):** `poetry run python run_qa.py` -> PASS

### 2. Compliance Check
- [x] Layer boundaries and specification hash/overview compliance (`P-DOC-SPC-003`) are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (95.68s elapsed)
  [PASS]  Ruff Format Check (Framework) (0.30s)
  [PASS]  Ruff Lint Check (Framework) (0.30s)
  [PASS]  Pyright Type Check (Framework) (47.53s)
  [PASS]  ASE Static Compliance Check (49.14s)
  [PASS]  Pytest Functional (Framework) (60.39s)
  [PASS]  Pytest E2E (Scene Designer) (19.60s)
  [PASS]  Pytest E2E (Framework) (12.38s)
  [PASS]  Pytest Tools (51.07s)
  [PASS]  Pytest Repository Scripts (17.51s)
  [PASS]  Pytest Agent Skills (50.36s)
  [PASS]  Ruff Format Check (Demo Game) (0.26s)
  [PASS]  Ruff Lint Check (Demo Game) (0.26s)
  [PASS]  Pyright Type Check (Demo Game) (7.21s)
  [PASS]  Pytest Functional (Demo Game) (17.86s)
  [PASS]  Pytest Compliance (Demo Game) (13.56s)
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 55 agent steps
- **Phases (Tools & Turns):** Prep: 86 tools (7 user turns) | Impl: 0 tools (0 user turns)
- **Orientation Overhead:** Impl Orient: 0 calls (before first code edit) | Prep Orient: 86 calls
- **Total Tool Invocations:** 86
- **Top Tools:** `read_file`: 36 (41.9%), `run_command`: 29 (33.7%), `edit_file`: 8 (9.3%), `update_steps`: 7 (8.1%), `update_focus`: 5 (5.8%)
- **Code Churn:** +231 / -84 lines (Net: +147, Total: 315 across 7 files)
- **Read-to-Write Ratio:** 5.90 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.03

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- No repetitive friction patterns or rule escalations observed.

### 4. Actionable Lessons Learned for Repository
- None (clean documentation audit, legacy folder removal, and draft spec creation completed with zero regressions).


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-325-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
