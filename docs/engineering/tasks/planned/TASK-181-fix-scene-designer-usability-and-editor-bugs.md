---
id: TASK-181
title: fix-scene-designer-usability-and-editor-bugs
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-181: Fix critical usability and editor bugs in pacdesigner including vertex handle jumping, missing hotspot vertex editing, and inspector spinner crash."
tags: [task, bug_fix, pacdesigner, pyside6, canvas, inspector]
---

# TASK-181: Fix Scene Designer Usability and Editor Bugs

## metadata
- **Status:** PLANNED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: [notes.txt: lines 27-30](file:///c:/ieu/projects/pointAndClick/notes.txt#L27-L30)
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `0b9c6be2-ca6f-42ea-a9ca-52cdee1e393e`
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
1. Moving polygon vertex handles causes points to jump to the top-left corner due to local item coordinate feedback loops.
2. Hotspots cannot have their polygon vertices reshaped on the canvas (currently only whole-item dragging is supported and causes runaway offset compounding).
3. Clicking spinner up/down buttons in the Walkbox Inspector causes a fatal application crash due to widget destruction while handling Qt events.

### 2. Functional & Technical Acceptance Criteria
- [ ] Dragging walkbox and hotspot vertex handles smoothly moves the target vertex without coordinate jumps or offset drift.
- [ ] `HotspotGraphicsItem` supports visual vertex handles when selected, allowing interactive reshaping of hotspot polygon boundaries.
- [ ] Hotspot dragging moves the entire polygon deterministically in scene coordinate space without compounding accumulated relative offsets.
- [ ] Changing walkbox spinner values via keyboard or up/down arrow buttons updates the walkbox in real-time without crashing the application.
- [ ] `WalkboxInspector.refresh()` updates existing spinner values in-place rather than clearing and reconstructing the layout when the count of vertices matches.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Root Cause & Fix for Vertex Jumping:**
  - `VertexHandleItem` currently has `parent=self` (parented to `QGraphicsPolygonItem`). In Qt, updating the parent polygon's geometry recalculates its local bounding rect and origin, causing `itemChange` on child handles to receive skewed coordinates.
  - Fix: Decouple handle coordinates by converting to scene coordinates or parenting handles directly to `SceneGraphicsScene`, updating the polygon geometry without shifting the handle reference frame.
- **Root Cause & Fix for Hotspot Editing:**
  - Introduce `VertexHandleItem` integration into `HotspotGraphicsItem` active when selected.
  - Fix whole-item dragging: store original polygon vertices on drag press, apply net offset, and reset local item position to `(0, 0)` so coordinates do not continuously accumulate exponentially.
- **Root Cause & Fix for Spinner Crash:**
  - In `WalkboxInspector.refresh()`, currently `while self._vertices_layout.rowCount() > 0: self._vertices_layout.removeRow(0)` deletes widgets during their own Qt C++ event dispatch loop.
  - Fix: If `len(self._spinners) == len(walkbox.vertices)`, update spinner values with `blockSignals(True)` / `setValue()` / `blockSignals(False)` in-place instead of destroying and recreating widgets.
- **Target Files & Work Packages:**
  - **WP1: Canvas Vertex Handles & Coordinate Stability**
    - Source: `src/pacdesigner/canvas/items/walkbox_item.py`, `src/pacdesigner/canvas/items/hotspot_item.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py`
  - **WP2: Inspector In-Place Widget Update & Crash Prevention**
    - Source: `src/pacdesigner/inspector/walkbox_inspector.py`, `src/pacdesigner/inspector/hotspot_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
  - **WP3: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/items/walkbox_item.py` | Source | 122 | +25 | Keep (Well below 400 LOC) |
  | `src/pacdesigner/canvas/items/hotspot_item.py` | Source | 110 | +40 | Keep (Well below 400 LOC) |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 78 | +20 | Keep (Well below 400 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py` | Test | 223 | +40 | Keep (Below 400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | Test | 74 | +30 | Keep (Well below 400 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacdesigner.canvas.items**
  - [MODIFY] [walkbox_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/walkbox_item.py)
  - [MODIFY] [hotspot_item.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvas/items/hotspot_item.py)
- [ ] **Component: pacdesigner.inspector**
  - [MODIFY] [walkbox_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_scene_canvas_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvas/test_scene_canvas_view.py)
  - [MODIFY] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)

### 3. Execution Log / Notes
*(To be recorded during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task completion
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-181-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
