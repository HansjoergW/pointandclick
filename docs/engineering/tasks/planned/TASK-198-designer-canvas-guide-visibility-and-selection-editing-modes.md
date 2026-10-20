---
id: TASK-198
title: designer-canvas-guide-visibility-and-selection-editing-modes
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-198: Implement 3-mode canvas guide visibility, foreground layer toggling, and selection-exclusive interactive handles in pacdesigner."
tags: [task, feature_implementation, designer, canvas, gizmo, visibility, layers]
---

# TASK-198: Designer Canvas Guide Visibility and Selection-Exclusive Editing Modes

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [SPEC-DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-002`, `F-DSN-CANVAS-003`)
  - PRD: [PRD: Standalone Visual Scene Editor](../../../product/prd/scene-editor.md) (`PRD-EDT-005A`, `PRD-EDT-008`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (Always linked, applies implicitly)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `f8acadd2-76cd-4bf5-9d00-e5f9724abf25`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-198-logs.zip](./TASK-198-logs.zip)
    - Retrospective Logs: None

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
Overhaul canvas guide visualization and interactive editing mechanics in `pacdesigner` by introducing layer visibility controls and a three-tier guide interaction model:
1. **Foreground (FG) & Layer Visibility Toggles:** Allow users to toggle FG visibility/opacity so scene items, waypoints, and guides are visible and unoccluded during authoring.
2. **Three-Tier Visualization & Interaction Modes:**
   - **Mode 1 (Off / Clean Preview):** Trajectory gizmos, altitude indicators, and vertex handles are hidden for an authentic in-game visual preview.
   - **Mode 2 (Visible / Passive Guides):** Neutral, thin visual guides (e.g. trajectory paths and walkbox outlines) are rendered passively without interactive handles, preventing accidental clicks and visual clutter.
   - **Mode 3 (Active / Selection-Exclusive Editing):** Full interactive handles (numbered waypoints, vertex handles, altitude/drift pins) appear and accept drag events **strictly for the currently selected entity**, completely eliminating event fall-through to background scenery items.

### 2. Functional & Technical Acceptance Criteria
- [ ] *(Details to be elaborated during task refinement session)*

### 3. Architecture & Design Specification (The "Design-Freeze")
- *(Details to be elaborated during task refinement session)*

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed
- *(To be populated upon implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight`
- [ ] **Full Project Quality Gate:** `poetry run python run_qa.py`

---

## IV. Retrospective & Efficiency Analysis
*(Populated during task closing via finalize-task)*

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-198-logs.zip`.
- [ ] Update `Execution Logs Archive` link.
- [ ] Commit and merge.
