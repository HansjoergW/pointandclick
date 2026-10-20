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
  - Specification: [SPEC-DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-001`, `F-DSN-CANVAS-007`)
  - Specification: [SPEC-DSN-HIERARCHY](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001`, `F-DSN-HIERARCHY-003`)
  - SpecSession: [SPEC-SESSION-004](../../specs/active/SPEC-SESSION-004-designer-canvas-and-hierarchy-guide-visibility.md)
  - PRD: [PRD: Standalone Visual Scene Editor](../../../product/prd/scene-editor.md) (`PRD-EDT-005A`, `PRD-EDT-008`)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (Always linked, applies implicitly)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `85a485a7-8eac-4963-ab2f-7ad5d2d130e4`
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
Overhaul canvas guide visualization and interactive editing mechanics in `pacdesigner` by introducing:
1. **Granular Hierarchy Visibility Toggles:** Individual checkboxes in Scene Tree Hierarchy for every scene element (drawings, walkboxes, hotspots, entrances, player start), plus Foreground layer disabled by default on load.
2. **5-Layer Canvas Stacking Architecture:** Strict Z-plane separation between Background (`Z=0`), Object Plane (`Z=100..999`), Foreground (`Z=1000`, hidden by default), Passive Guide Lines (`Z=2000`, mouse-transparent), and active Edit Plane (`Z=3000`).
3. **Tree-Exclusive Selection & Single Active Edit Plane:** Entity selection occurs strictly via the Scene Tree Hierarchy. The selected entity renders its interactive manipulation handles (waypoints, vertex handles, pins) on the Edit Plane; all other items remain passive in their respective layers with zero mouse hit-testing.
4. **Global Guide Lines Toggle:** A single toolbar and menu action allowing quick toggling of all passive guide lines across all scene objects simultaneously.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Default FG Hidden):** When loading a scene into `pacdesigner`, the foreground layer is hidden (`visible=False`) by default, and its hierarchy checkbox is unchecked.
- [ ] **AC-2 (Granular Tree Checkboxes):** Every item node in `SceneTreeModel` (drawings, walkboxes, hotspots, entrances, player spawn) provides an independent checkbox (`Qt.ItemDataRole.CheckStateRole`) that immediately toggles its graphics item visibility on canvas.
- [ ] **AC-3 (5-Layer Stacking Parity):** All canvas graphics items adhere strictly to the 5 Z-order layers (`Z=0` BG, `Z=100..999` Objects depth-sorted by anchor Y, `Z=1000` FG, `Z=2000` Guide Lines, `Z=3000` Edit Plane).
- [ ] **AC-4 (Global Guide Lines Toggle):** A toolbar action and view menu item toggles visibility of the entire Guide Lines layer (`Z=2000`) without affecting object visuals or the active Edit Plane.
- [ ] **AC-5 (Tree-Exclusive Selection & Passive Fall-Through Elimination):** Clicking anywhere on passive canvas objects never selects or alters the active entity. Entity selection happens strictly in `SceneTreeView` via `SingleSelection` mode.
- [ ] **AC-6 (Selection-Exclusive Edit Handles):** Only the currently selected entity in `DocumentContext` renders interactive, draggable handles on the `Z=3000` Edit Plane. Deselecting or selecting another entity removes or updates the edit plane items cleanly.
- [ ] **AC-7 (Selected Entity Guide Preservation):** Turning OFF the global Guide Lines toggle (`Z=2000`) preserves active interactive handles and trajectory guides for the single selected entity on the Edit Plane (`Z=3000`).
- [ ] **AC-8 (Auto-Activate Visibility on Selection):** Selecting an entity whose canvas visibility is currently disabled (unchecked) in the tree automatically enables its visibility checkbox and displays it on canvas.
- [ ] **AC-9 (Tree-Space Deselection):** Clicking on empty space in `SceneTreeView` clears the selection (`selected_item_id = None`), cleanly removing all handles from the Edit Plane. Clicking on empty canvas space does not deselect.
- [ ] **AC-10 (Tree Node Dimmed Styling):** Tree node text is visually dimmed or marked with an eye indicator when unchecked/hidden to provide instant visual clarity.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **`DocumentContext` Extensions:**
  - Add `guide_lines_visible: bool = True` property and `set_guide_lines_visible(*, visible: bool) -> None` emitting `guide_lines_visibility_changed`.
  - Default `get_layer_visible(layer="foreground")` to `False` on scene load.
  - Track individual entity visibility overrides via `set_entity_visible(*, entity_id: str, visible: bool)` / `get_entity_visible(*, entity_id: str) -> bool`.
  - When `set_selection(item_id)` is invoked with an item whose visibility is `False`, automatically set `set_entity_visible(item_id, True)` so it is shown.
- **`SceneTreeModel` & `SceneTreeView` Enhancements:**
  - Configure `SceneTreeView` with `SelectionMode.SingleSelection`.
  - Override `mousePressEvent` in `SceneTreeView` so clicking on empty viewport space clears selection.
  - Implement `flags()`, `data()` (`CheckStateRole`, `ForegroundRole` for dimming font color), and `setData()` (`CheckStateRole`) for all leaf nodes and category headers.
  - Bind individual checkbox toggles to `DocumentContext.set_entity_visible()` and layer checkboxes to `DocumentContext.set_layer_visible()`.
- **`SceneGraphicsScene` & Canvas Layers:**
  - Establish explicit Z-value constants: `Z_BACKGROUND = 0.0`, `Z_OBJECT_BASE = 100.0`, `Z_FOREGROUND = 1000.0`, `Z_GUIDES = 2000.0`, `Z_EDIT_PLANE = 3000.0`.
  - Update `SceneDrawingManager`, `WalkboxItem`, `HotspotItem`, and movement gizmos:
    - Passive guide lines items reside in `Z_GUIDES` and set `setAcceptedMouseButtons(Qt.MouseButton.NoButton)`.
    - Active edit handles (pins, vertices, rotation gizmos) are instantiated or displayed only for `DocumentContext.selected_item_id` at `Z_EDIT_PLANE`.
    - Ghost representations remain in Layer 2 / Layer 4 during dragging while active handles update in the Edit Plane.
  - Disable item-click selection listeners in `SceneCanvasView` that bypass `SceneTreeView`.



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
