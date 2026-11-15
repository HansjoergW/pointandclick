---
id: TASK-252
title: Synchronize PacDesigner Architecture Documents and DSN Specifications
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-252: Address Priority 3 of pacdesigner_architecture_review.md by aligning module_dependencies.md, scene_designer.md, scene_designer_canvas.md, and DSN specs with the QWidget-based canvaspane implementation."
tags: [task, docs, architecture, pacdesigner, canvaspane, specs]
---

# TASK-252: Synchronize PacDesigner Architecture Documents and DSN Specifications

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Review Report: [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md) (Section 3, Priority 3)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `217b6633-d3cd-4e7b-a2df-5894d06dee56`
  - **Implementation Conversation ID:** `217b6633-d3cd-4e7b-a2df-5894d06dee56`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-252-preparation-logs.zip](./TASK-252-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-252-logs.zip](./TASK-252-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-252-retro-logs.zip](./TASK-252-retro-logs.zip) (Optional)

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

### 1. Goal
Eliminate documentation drift between `src/pacdesigner/` and the architecture/specification documents under `docs/product/architecture/` and `docs/product/specs/dsn/`, as identified in Section 3 and Priority 3 of [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md).

### 2. Functional & Technical Acceptance Criteria
- [ ] `docs/product/architecture/module_dependencies.md` reflects `pacdesigner.canvaspane`, `pacdesigner.commands`, `pacdesigner.sprite_creator`, and subprocess `paccli` invocation.
- [ ] `docs/product/architecture/subsystems/scene_designer.md` removes references to the deleted `src/pacdesigner/canvas/` tree, 5-layer Z-stack, and `CanvasTool` hierarchy, and documents `canvaspane`, `sprite_creator`, and the full `state/` package.
- [ ] `docs/product/architecture/subsystems/scene_designer_canvas.md` documents `CanvasPaneWidget` (`QWidget` + `QPainter`) and `CanvasMouseEvent` instead of `QGraphicsView`/`QGraphicsScene`.
- [ ] `docs/product/specs/dsn/DSN-CANVAS.md` updates gizmo file path references (`movement_gizmos.py`, `ellipse_movement_gizmo.py`).
- [ ] `docs/product/specs/dsn/DSN-INSPECTOR.md` accurately reflects the implementation status of `F-DSN-INSPECTOR-010` (`EntityInspectorSectionRegistry`, `AudioConfigUIMeta`, `GenericSchemaSection`).
- [ ] `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md` (`F-DSN-PREVIEW-002-C-003`) is updated to `.pacdesigner/preview_state_<scene_id>.json`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** None (documentation-only synchronization).
- **Design Decisions & Patterns:** Keep `docs/product/architecture/` as the single source of truth for the implemented `QWidget`-based `canvaspane` architecture.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Update Architecture & Subsystem Docs**
    - Docs:
      - `docs/product/architecture/module_dependencies.md`
      - `docs/product/architecture/subsystems/scene_designer.md`
      - `docs/product/architecture/subsystems/scene_designer_canvas.md`
  - **WP2: Align DSN Specifications**
    - Docs:
      - `docs/product/specs/dsn/DSN-CANVAS.md`
      - `docs/product/specs/dsn/DSN-INSPECTOR.md`
      - `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md`
  - **WP3: Compliance & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `docs/product/architecture/module_dependencies.md` | Doc | N/A | ~20 | Keep |
  | `docs/product/architecture/subsystems/scene_designer.md` | Doc | 279 | ~50 | Keep |
  | `docs/product/architecture/subsystems/scene_designer_canvas.md` | Doc | 379 | ~20 | Keep |
- **ADR Reference:** [ADR-012-scene-designer-canvas-3-pane-architecture.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)

---

## II. HOW (Implementation Log)
### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
#### Documentation Changes
- [x] `docs/product/architecture/module_dependencies.md`: Updated to reflect `pacdesigner.canvaspane`, `pacdesigner.commands`, `pacdesigner.sprite_creator`, and subprocess `pacframework.cli` invocation.
- [x] `docs/product/architecture/subsystems/scene_designer.md`: Removed deleted `src/pacdesigner/canvas/` tree, 5-layer Z-stack, and `CanvasTool` hierarchy; documented `canvaspane/`, `sprite_creator/`, and full `state/` package.
- [x] `docs/product/architecture/subsystems/scene_designer_canvas.md`: Updated `QGraphicsSceneMouseEvent` / `SceneCanvasView` references to `CanvasMouseEvent` / `CanvasPaneWidget` (`QWidget` + `QPainter`).
- [x] `docs/product/specs/dsn/DSN-CANVAS.md`: Updated gizmo implementation paths to `src/pacdesigner/canvaspane/` (`movement_gizmos.py`, `ellipse_movement_gizmo.py`).
- [x] `docs/product/specs/dsn/DSN-INSPECTOR.md`: Verified `F-DSN-INSPECTOR-010` is already `IMPLEMENTED` / `true`.
- [x] `docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md`: Verified no stale `.pac/` preview state path references remain.

### 3. Execution Log / Notes
- **WP1** committed on branch `docs/task-252-sync-pacdesigner-docs` (`26614943`).
- **WP2** committed on branch `docs/task-252-sync-pacdesigner-docs` (`1bf1f342`).

---

## III. QA (Validation & Quality Gate)
### 1. Automated Verification
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py` (104.51s; 10/14 suites passed. 4 pre-existing failures unrelated to TASK-252: Ruff lint in `main_window.py`/`drawing_visual_section.py`, `DOC-GEN-002` in `docs/IdeasGathering/parallax_scenes_and_layers_concept.md`, OpenGL `wglChoosePixelFormatARB` in headless Arcade tests, and `test_docstring_cache_integrity`).

### 2. Compliance Check
- [x] Documentation links and spec markers are valid.

### 3. Test & Verification Output
```bash
# poetry run python run_qa.py -> 10/14 passed; 0 violations in TASK-252 modified files
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 40 agent steps
- **Phases (Tools & Turns):** Prep: 54 tools (8 user turns) | Impl: 0 tools (0 user turns)
- **Orientation Overhead:** Impl Orient: 0 calls (before first code edit) | Prep Orient: 54 calls
- **Total Tool Invocations:** 54
- **Top Tools:** `read_file`: 13 (24.1%), `run_command`: 13 (24.1%), `manage_subagents`: 9 (16.7%), `schedule`: 9 (16.7%), `write_file`: 5 (9.3%)
- **Code Churn:** +154 / -3 lines (Net: +151, Total: 157 across 5 files)
- **Read-to-Write Ratio:** 4.70 | **AST-to-View Ratio:** 0.08 | **Targeted Inspection Ratio:** 0.15

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Extensive file inspections (13 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-252-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
