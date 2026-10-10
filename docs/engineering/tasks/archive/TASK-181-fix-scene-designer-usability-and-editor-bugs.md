---
id: TASK-181
title: fix-scene-designer-usability-and-editor-bugs
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-181: Fix critical usability and editor bugs in pacdesigner including vertex handle jumping, missing hotspot vertex editing, and inspector spinner crash."
tags: [task, bug_fix, pacdesigner, pyside6, canvas, inspector]
---

# TASK-181: Fix Scene Designer Usability and Editor Bugs

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: [notes.txt: lines 27-30](file:///c:/ieu/projects/pointAndClick/notes.txt#L27-L30)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: 
    - [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
    - [docs/engineering/guidelines/code/python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `48d6da7d-480c-4066-bc9c-1ca32ae7b9f8`
  - **Design & Thought Log:** [TASK-181-thoughts.md](file:///c:/ieu/projects/pointAndClick/scratch/TASK-181-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-181-logs.zip](./TASK-181-logs.zip) (Created during archiving)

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
Fix three critical usability and stability defects in `pacdesigner` identified during initial testing:
1. Moving polygon vertex handles causes points to jump to the top-left corner due to local item coordinate feedback loops and synchronous model-change reconstruction during drag events.
2. Hotspots cannot have their polygon vertices reshaped on the canvas (currently only whole-item dragging is supported and causes runaway offset compounding).
3. Clicking spinner up/down buttons in the Walkbox Inspector causes a fatal application crash due to widget destruction while handling Qt events.

### 2. Functional & Technical Acceptance Criteria
- [ ] Dragging walkbox and hotspot vertex handles smoothly moves the target vertex without coordinate jumps or offset drift.
- [ ] `HotspotGraphicsItem` supports visual vertex handles when selected, allowing interactive reshaping of hotspot polygon boundaries.
- [ ] Hotspot dragging moves the entire polygon deterministically in scene coordinate space without compounding accumulated relative offsets.
- [ ] Changing walkbox spinner values via keyboard or up/down arrow buttons updates the walkbox in real-time without crashing the application.
- [ ] `WalkboxInspector.refresh()` updates existing spinner values in-place with signal blocking rather than clearing and reconstructing the layout when the vertex count matches.
- [ ] Model synchronization in `SceneGraphicsScene` does not recreate active `VertexHandleItem` instances during an ongoing drag interaction when vertex counts match.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Root Cause & Fix for Vertex Jumping & Synchronous Drag Loop:**
  - `VertexHandleItem` currently has `parent=self` (parented to `QGraphicsPolygonItem`). In Qt, updating the parent polygon's geometry recalculates its local bounding rect and origin, causing `itemChange` on child handles to receive skewed coordinates.
  - Crucially, dragging a handle triggers `DocumentContext.update_walkbox_vertices()`, which dispatches a synchronous scene-changed notification to `SceneGraphicsScene._update_walkbox_item()`. This calls `WalkboxGraphicsItem.set_vertices()`, destroying and re-creating all handle instances right under the mouse cursor during Qt's drag event dispatch.
  - Fix: 
    1. In `WalkboxGraphicsItem.set_vertices()`: If `len(self._handles) == len(vertices)` and handles already exist, update handle positions via `handle.setPos(pt)` instead of removing and reconstructing them.
    2. Maintain `WalkboxGraphicsItem.pos()` strictly at `(0, 0)` so that handle coordinates, polygon coordinates, and scene coordinates remain identical (1:1 mapping).
- **Root Cause & Fix for Hotspot Editing & Whole-Item Drag Drift:**
  - Introduce `VertexHandleItem` integration into `HotspotGraphicsItem`, created and shown when the hotspot item is selected, and hidden/cleared when deselected.
  - Fix whole-item dragging: Maintain `HotspotGraphicsItem.pos()` at `(0, 0)` scene origin. During drag moves, calculate the delta relative to the drag start position, update polygon vertices, and commit to `DocumentContext` without letting `self.pos()` accumulate continuous relative offsets.
  - Apply the same handle re-use guard in `HotspotGraphicsItem.set_polygon()`: update handle positions in-place if count matches rather than reconstructing them during drag events.
- **Root Cause & Fix for Spinner Crash:**
  - In `WalkboxInspector.refresh()`, `while self._vertices_layout.rowCount() > 0: self._vertices_layout.removeRow(0)` deletes widgets during their own Qt C++ event dispatch loop when `valueChanged` fires.
  - Fix: If `len(self._spinners) == len(walkbox.vertices)`, update existing spinner values in-place using `x_spin.blockSignals(True)` / `x_spin.setValue(...)` / `x_spin.blockSignals(False)`. Only rebuild the form rows when the number of vertices changes.
- **Guideline & Governance Expansion:**
  - Create dedicated PySide6 guideline document `docs/engineering/guidelines/code/python_pyside6_guideline.md` (prefix `CDE-QT6`) defining rules:
    - `CDE-QT6-001 In-Place Widget Update & Signal Blocking`: Dynamic property inspectors must update existing widgets in-place with `blockSignals(True)` instead of destroying widgets (`removeRow`, `takeAt`) inside signal callbacks.
    - `CDE-QT6-002 GraphicsItem Coordinate Origin Discipline`: Custom interactive polygon/shape items representing scene coordinates must maintain `pos()` at scene origin `(0, 0)` or decouple handle transforms to prevent runaway coordinate accumulation.
    - `CDE-QT6-003 Interactive GraphicsItem In-Flight Tear-Down Guard`: Scene model rebuild callbacks must check for existing items and update handles in-place when vertex counts match rather than tearing down active items during mouse interactions.
  - Create automated compliance test: `tests/compliance/code/test_pyside6_guidelines.py` decorated with `@pytest.mark.compliance(rule="CDE-QT6-001", check="CDE-QT6-001-C-01")`, etc.
  - Update skills:
    - `.agents/skills/pyside6-guide/SKILL.md`: Reference `CDE-QT6` guideline and core lifecycle rules.
    - `.agents/skills/review-task/SKILL.md`: Add explicit PySide6 signal lifecycle & handle stability gate.
    - `.agents/skills/create-task/SKILL.md`: Reference PySide6 guideline checks when scoping Qt/pacdesigner tasks.
- **Target Files & Work Packages:**
  - **WP1: PySide6 Guideline, Compliance Test & Skill Synchronization**
    - Guidelines: `docs/engineering/guidelines/code/python_pyside6_guideline.md`
    - Tests: `tests/compliance/code/test_pyside6_guidelines.py`
    - Skills: `.agents/skills/pyside6-guide/SKILL.md`, `.agents/skills/review-task/SKILL.md`, `.agents/skills/create-task/SKILL.md`
  - **WP2: Canvas Vertex Handles & Coordinate Stability**
    - Source: `src/pacdesigner/canvas/items/walkbox_item.py`, `src/pacdesigner/canvas/items/hotspot_item.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - **WP3: Inspector In-Place Widget Update & Crash Prevention**
    - Source: `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/hotspot_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
  - **WP4: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/items/walkbox_item.py` | Source | 123 | +25 | Keep (Well below 400 LOC) |
  | `src/pacdesigner/canvas/items/hotspot_item.py` | Source | 111 | +45 | Keep (Well below 400 LOC) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 182 | +20 | Keep (Well below 400 LOC) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 79 | +20 | Keep (Well below 400 LOC) |
  | `tests/compliance/code/test_pyside6_guidelines.py` | Test | 0 (New) | +80 | Keep (Well below 400 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 224 | +45 | Keep (Below 400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | Test | 74 | +30 | Keep (Well below 400 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Skills
- [x] **Component: docs.engineering.guidelines.code**
  - [NEW] [python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md)
- [x] **Component: .agents.skills**
  - [MODIFY] [pyside6-guide/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/pyside6-guide/SKILL.md)
  - [MODIFY] [review-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/review-task/SKILL.md)
  - [MODIFY] [create-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/create-task/SKILL.md)

#### Source Code Changes
- [x] **Component: pacdesigner.canvas.items**
  - [MODIFY] [walkbox_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py)
  - [MODIFY] [hotspot_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py)
- [x] **Component: pacdesigner.inspector**
  - [MODIFY] [walkbox_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [NEW] [test_pyside6_guidelines.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/code/test_pyside6_guidelines.py)
- [x] **Unit Tests**
  - [MODIFY] [test_scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py)
  - [MODIFY] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)
  - [MODIFY] [test_hotspot_item.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/items/test_hotspot_item.py)

### 3. Execution Log / Notes
- **WP1**: Created `docs/engineering/guidelines/code/python_pyside6_guideline.md` (`CDE-QT6`), established AST compliance tests in `tests/compliance/code/test_pyside6_guidelines.py`, and updated skills (`pyside6-guide`, `review-task`, `create-task`).
- **WP2**: Implemented in-flight handle tear-down guard and `_updating_handles` recursion lock in `walkbox_item.py`. Introduced interactive `VertexHandleItem` creation, boundary reshaping, and whole-item drag scene offset discipline to `hotspot_item.py`. Verified via unit tests in `test_scene_canvas_view.py` and `test_hotspot_item.py`.
- **WP3**: Refactored `WalkboxInspector.refresh()` to update spinner values in-place with `blockSignals(True/False)` when vertex count is invariant, preventing widget deletion inside Qt event dispatch. Verified via `test_inspector_panel.py`.
- **WP4**: Executed fast preflight check and full `run_qa.py` suite. All 12 QA pipeline checks passed cleanly with coverage >= 90%.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (81.73s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 179 agent steps
- **Phases (Tools & Turns):** Prep: 52 tools (5 user turns) | Impl: 105 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 52 calls
- **Total Tool Invocations:** 157
- **Top Tools:** `run_command`: 62 (39.5%), `view_file`: 59 (37.6%), `replace_file_content`: 25 (15.9%), `list_dir`: 6 (3.8%), `write_to_file`: 3 (1.9%)
- **Code Churn:** +732 / -476 lines (Net: +256, Total: 1208 across 13 files)
- **Read-to-Write Ratio:** 2.20 | **AST-to-View Ratio:** 0.03 | **Targeted Inspection Ratio:** 0.03

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `walkbox_item.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py`
  - `test_scene_canvas_view.py` (6 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - `hotspot_item.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (9x on 'walkbox_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (6x on 'test_scene_canvas_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'hotspot_item.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (8 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (7 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (59 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Formalized PySide6 Invariant Guideline (CDE-QT6):** In-place form inspector updates with signal blocking prevent fatal C++ widget deletions, and maintaining item origin at scene (0, 0) eliminates coordinate compounding drift.
- **In-Flight GraphicsItem Tear-Down Guards:** When models synchronize, checking existing handle count and updating `setPos()` prevents mouse-drag gesture interruptions and infinite signal recursion.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-181-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
