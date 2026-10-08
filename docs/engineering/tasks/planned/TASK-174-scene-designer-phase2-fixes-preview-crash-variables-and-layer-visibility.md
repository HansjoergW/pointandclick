---
id: TASK-174
title: scene-designer-phase2-fixes-preview-crash-variables-and-layer-visibility
type: task
status: planned
task_type: BUG_FIX
description: "Fix engine preview window crash, scan ink story variables and items for preview configuration, complete scene tree hierarchy (foreground, drawings) with layer visibility toggles, and fix canvas z-ordering."
tags: [task, bug_fix, pacdesigner, preview, ink, hierarchy, canvas, z-order]
---

# TASK-174: Scene Designer Phase 2 Fixes: Preview Crash, Variables/Items Extraction, Layer Visibility & Z-Ordering

## metadata
- **Status:** PLANNED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [docs/product/requirements/REQ-007-scene-designer-mvp.md](../../../product/requirements/REQ-007-scene-designer-mvp.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-004`, `LL-IMP-005`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
  - **Design & Thought Log:** [TASK-174-thoughts.md](../../../scratch/TASK-174-thoughts.md)
  - **Execution Logs Archive:** [TASK-174-logs.zip](./TASK-174-logs.zip)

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
Address and fix several critical defects and functional gaps discovered during Scene Designer Phase 2 interactive testing:
1. **Preview Crash on Startup:** `pac preview` / `SubprocessPreviewRunner` crashes on window draw because `PACGameplayView` in `PreviewWindow` does not have its `_background_color` initialized (`AttributeError: 'PACGameplayView' object has no attribute '_background_color'`).
2. **Item Checklist Population:** The initial inventory list in `RunConfigurationDialog` remains empty when project root is configured differently or items file isn't loaded properly; it should display all available items from `items.json` as checkable entries.
3. **Ink Story Variable Extraction:** Automatically discover and populate story variables in `RunConfigurationDialog` by inspecting compiled Ink story JSON (`main_story.json`) and scene knot/action references, instead of starting with an empty table.
4. **Complete Scene Tree Hierarchy:** Represent all scene YAML components (Scenery Background, Foreground, Drawings/Sprites, Player/Walkbox, Hotspots) in `SceneTreeModel`.
5. **Layer Visibility Toggles in Hierarchy Tree:** Support toggling visibility (Background, Foreground, Walkbox, Hotspots) directly in the tree hierarchy (e.g. eye icon / checkable state or action) with immediate canvas updates.
6. **Canvas Z-Ordering Fix:** Walkbox lines and Hotspot debug overlays must render on top of the Foreground image layer so they remain visible when the foreground is enabled.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Preview Window Stability):** `launch_preview_window` runs without `AttributeError` on `_background_color`. The Arcade preview window remains open and playable until manually closed by user.
- [ ] **AC2 (Item Catalog Discovery):** `RunConfigurationDialog` locates items database (`assets/data/items.json`) through `DocumentContext.project_root` and presents all items with checkboxes.
- [ ] **AC3 (Relevant Story Variables Extraction):** `RunConfigurationDialog` automatically scans `assets/story/*.json` (and `.ink` if present) to extract story variables (e.g. `global decl` in compiled JSON or knots used by the active scene) and pre-populates the narrative table with current/default values.
- [ ] **AC4 (Complete Scene Tree Representation):** `SceneTreeModel` displays nodes for:
  - Scenery: Background, Foreground (or "(None)"), Drawings / Animated Sprites.
  - Player: Start Point, Walkbox, Entrances.
  - Hotspots: All hotspot entities with IDs and names.
- [ ] **AC5 (Layer Visibility Toggles):** Background, Foreground, Walkbox, and Hotspot layers can be toggled visible/invisible directly in the tree view (using Qt CheckState / Eye status) and immediately hide/show corresponding `QGraphicsItem`s in `SceneGraphicsScene`.
- [ ] **AC6 (Overlay Z-Ordering):** Walkbox and Hotspots have higher Z-values than the Foreground pixmap (`_fg_item.zValue() < walkbox/hotspots`), ensuring guide lines and polygons are fully visible when foreground is active.
- [ ] **AC7 (Verification):** All existing and new tests pass `run_qa.py` (100% green).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Work Packages:**
  - **WP1: Preview Engine Window Initialization Fix**
    - Source: `src/pacframework/presentation/preview_bootstrap.py`
    - Tests: `tests/functional/presentation/test_preview_bootstrap.py`
    - Design: Initialize `gameplay_view.background_color = arcade.color.BLACK` (or pass to view constructor / initialize window attachment) so `PACGameplayView.clear()` succeeds without `AttributeError`.
  - **WP2: Canvas Z-Ordering and Layer Visibility Support**
    - Source: 
      - `src/pacdesigner/canvas/scene_graphics_scene.py`
      - `src/pacdesigner/canvas/items/walkbox_item.py`
      - `src/pacdesigner/canvas/items/hotspot_item.py`
    - Tests: `tests/functional/designer/test_canvas_layers.py` (or existing `test_scene_graphics_scene.py`)
    - Design: 
      - Z-Values: Background = 0.0, Drawings = 10.0, Foreground = 20.0, Walkbox = 30.0, Hotspots = 40.0, Vertex Handles = 50.0.
      - Add visibility methods: `set_layer_visible(layer_name, visible: bool)`.
  - **WP3: Scene Tree Model Completion and In-Tree Visibility Toggles**
    - Source:
      - `src/pacdesigner/hierarchy/scene_tree_model.py`
      - `src/pacdesigner/hierarchy/scene_tree_view.py`
    - Tests: `tests/functional/designer/test_scene_tree.py`
    - Design:
      - Add tree nodes for Foreground and Drawings.
      - Implement `Qt.ItemFlag.ItemIsUserCheckable` in `data()` / `setData()` for layer root nodes (Background, Foreground, Walkbox, Hotspots).
      - On check state change, emit signal or notify `DocumentContext` / `SceneGraphicsScene` to update layer visibility.
  - **WP4: Item Catalog & Ink Story Variable Discovery**
    - Source:
      - `src/pacdesigner/preview/variable_extractor.py` (new helper module, $<150$ LOC)
      - `src/pacdesigner/preview/run_dialog.py`
    - Tests: `tests/functional/designer/test_variable_extractor.py`, `tests/functional/designer/test_run_dialog.py`
    - Design:
      - Extract story variables from compiled Ink JSON (`"global decl"`) or `.ink` `VAR` declarations.
      - Identify variables referenced in scene hotspot actions (e.g. knots in `actions.use: ink:<knot_name>`).
      - Populate `_vars_table` in `RunConfigurationDialog` with detected variables and boolean toggles/values.
      - Ensure `_populate_items` reliably resolves `items.json` via `project_root`.
  - **WP5: Full Verification & QA Gate**
    - Command: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacframework preview**
  - [MODIFY] `src/pacframework/presentation/preview_bootstrap.py`
- [ ] **Component: pacdesigner canvas**
  - [MODIFY] `src/pacdesigner/canvas/scene_graphics_scene.py`
  - [MODIFY] `src/pacdesigner/canvas/items/walkbox_item.py`
  - [MODIFY] `src/pacdesigner/canvas/items/hotspot_item.py`
- [ ] **Component: pacdesigner hierarchy**
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_model.py`
  - [MODIFY] `src/pacdesigner/hierarchy/scene_tree_view.py`
- [ ] **Component: pacdesigner preview**
  - [NEW] `src/pacdesigner/preview/variable_extractor.py`
  - [MODIFY] `src/pacdesigner/preview/run_dialog.py`

#### Test Code Changes
- [ ] **Unit & Functional Tests**
  - [NEW/MODIFY] `tests/functional/presentation/test_preview_bootstrap.py`
  - [NEW/MODIFY] `tests/functional/designer/test_canvas_layers.py`
  - [NEW/MODIFY] `tests/functional/designer/test_scene_tree.py`
  - [NEW/MODIFY] `tests/functional/designer/test_variable_extractor.py`
  - [NEW/MODIFY] `tests/functional/designer/test_run_dialog.py`

### 3. Execution Log / Notes
*(To be populated during task execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets framework threshold (>90%).

### 3. Test & Verification Output
```bash
# Output from run_qa.py will be placed here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-174-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] Commit completed task markdown file and zipped logs.
