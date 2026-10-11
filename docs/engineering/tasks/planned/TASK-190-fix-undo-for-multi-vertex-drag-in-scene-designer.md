---
id: TASK-190
title: fix-undo-for-multi-vertex-drag-in-scene-designer
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-190: Fix undo for multi-vertex drag manipulation in scene designer so all selected vertices revert simultaneously."
tags: [task, bug_fix, pacdesigner, undo_redo, vertex_manipulation, canvas]
---

# TASK-190: Fix Undo for Multi-Vertex Drag in Scene Designer

## metadata
- **Status:** PLANNED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: None
  - Bug Report: User reported defect: When multiple vertices of a walkbox or hotspot are selected and one is dragged, all vertices move correctly, but executing undo only reverts the single dragged vertex instead of all selected vertices.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/code/python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md), [docs/engineering/guidelines/code/test_structure_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `6aae51bf-6e47-4ea4-becd-1fb402fe925a`
  - **Design & Thought Log:** [TASK-190-thoughts.md](../../../scratch/TASK-190-thoughts.md)
  - **Execution Logs Archive:** [TASK-190-logs.zip](./TASK-190-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production and testing code must never use dynamic existence checks (`hasattr`, `getattr`).
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly fix the root event handling mechanism without introducing unused fallbacks.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST-based tooling or precise symbol relocations.
- 🔒 **Zero Positional Arguments Policy:** Public methods, runner functions, and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When multiple vertices of a walkbox or hotspot polygon are selected in `pacdesigner` and one vertex handle is grabbed and dragged, Qt translates all selected handles in parallel. However, when the mouse button is released, only the explicitly clicked handle receives `mousePressEvent` / `mouseReleaseEvent`, meaning non-clicked selected handles never populated `_drag_start_pos`. Consequently, `scene_graphics_scene.py` falls back to pushing a single-vertex command (`MoveWalkboxVertexCommand` or `MoveHotspotVertexCommand`) instead of `MoveMultipleVerticesCommand`. Undoing then reverts only the single clicked vertex. The goal of this task is to ensure start positions of all currently selected vertex handles are captured simultaneously upon drag initiation, ensuring `MoveMultipleVerticesCommand` is dispatched with all displacements upon release, so `undo()` atomically restores every moved vertex while preserving the selection.

### 2. Functional & Technical Acceptance Criteria
- [ ] When multiple walkbox vertex handles are selected and one is dragged with the mouse, releasing the mouse pushes a `MoveMultipleVerticesCommand` containing displacements for **all** moved selected handles.
- [ ] Executing `undo()` reverts **all** moved walkbox vertices back to their respective pre-drag coordinates in a single undo step.
- [ ] Executing `redo()` reapplies the translation to **all** displaced vertices.
- [ ] The exact same multi-vertex drag undo/redo behavior functions correctly for hotspot polygon vertices.
- [ ] Single-vertex drag operations continue to dispatch and undo correctly without regression.
- [ ] Arrow-key nudging of multiple vertices (`select_tool.py`) remains functional and properly atomic.
- [ ] Vertex handle selection remains intact after drag and after undo/redo.
- [ ] Headless unit/integration tests in `tests/functional/unit/pacdesigner/` verify multi-vertex drag, release, undo, and redo for both walkbox and hotspot items.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Root Cause Analysis:**
  1. In `VertexHandleItem` (`walkbox_item.py`), `_drag_start_pos` is only recorded in `mousePressEvent` on the single item that received the press.
  2. When Qt moves a multi-selection (`ItemIsMovable`), Qt translates all selected items internally, but does **not** invoke `mousePressEvent` on the other selected items.
  3. On `mouseReleaseEvent`, `scene._on_walkbox_vertex_committed` checks:
     `moved_handles = [h for h in selected_handles if h._drag_start_pos is not None and h.pos() != h._drag_start_pos]`
     Because only the clicked handle has `_drag_start_pos != None`, `len(moved_handles)` is `1`.
     Thus, the multi-vertex branch is skipped and a single `MoveWalkboxVertexCommand` is pushed!
- **Fix Architecture:**
  - When `mousePressEvent` occurs on any `VertexHandleItem`:
    - If `self.isSelected()`: query the scene for all currently selected `VertexHandleItem`s belonging to the same parent polygon, and record `_drag_start_pos = h.pos()` on **all** of them.
    - If `not self.isSelected()`: only record on `self` (standard single drag).
  - On `mouseReleaseEvent`:
    - All selected handles now have valid `_drag_start_pos` and their current `pos()` reflects the Qt translation.
    - `_on_walkbox_vertex_committed` / `_on_hotspot_vertex_committed` detects `len(moved_handles) > 1` and dispatches `MoveMultipleVerticesCommand` with displacements for every moved vertex.
    - All `_drag_start_pos` entries are reset cleanly.
- **Target Files & Work Packages:**
  - **WP1: Multi-Handle Drag Start Coordination & Release in `walkbox_item.py` & `scene_graphics_scene.py`**
    - Source: `src/pacdesigner/canvas/items/walkbox_item.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_walkbox_item.py`, `tests/functional/unit/pacdesigner/canvas/test_scene_graphics_scene.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Hotspot Multi-Handle Verification and Regression Tests**
    - Source: `src/pacdesigner/canvas/items/hotspot_item.py`, `src/pacdesigner/canvas/scene_graphics_scene.py`
    - Tests: `tests/functional/unit/pacdesigner/canvas/test_hotspot_item.py`
    - Gate: Full `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvas/items/walkbox_item.py` | Source | 189 | +15 | Keep (<210 LOC) |
  | `src/pacdesigner/canvas/items/hotspot_item.py` | Source | 211 | +10 | Keep (<230 LOC) |
  | `src/pacdesigner/canvas/scene_graphics_scene.py` | Source | 338 | +10 | Keep (<350 LOC, $\le 400$) |
  | `tests/functional/unit/pacdesigner/canvas/test_walkbox_item.py` | Test | ~160 | +30 | Keep (<200 LOC) |
  | `tests/functional/unit/pacdesigner/canvas/test_scene_graphics_scene.py` | Test | ~190 | +40 | Keep (<250 LOC) |
- **ADR Reference:** None needed; bug fix in editor canvas interaction layer.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Canvas Vertex Drag & Undo (`pacdesigner/canvas`)**
  - [MODIFY] `src/pacdesigner/canvas/items/walkbox_item.py`
  - [MODIFY] `src/pacdesigner/canvas/items/hotspot_item.py`
  - [MODIFY] `src/pacdesigner/canvas/scene_graphics_scene.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/canvas/test_walkbox_item.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvas/test_scene_graphics_scene.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [ ] **Full Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets threshold requirements (90%+).
- [ ] All modified source and test files strictly remain $\le 400$ LOC.

### 3. Test & Verification Output
```bash
# Terminal output of the successful verification run
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:**
- **Tool Distribution:**
- **Code Churn:**

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:**
- **Inspection Loops:**

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-190-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
