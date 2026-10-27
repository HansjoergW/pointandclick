---
id: TASK-218
title: Scene Hierarchy Display Cleanup and Column Layout Fine-Tuning
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Fine-tune SceneTreeView column layout with fixed minimal widths for Game/Guide columns, remove noisy property details and redundant prefixes from tree node labels, and conditionally display drawing component sub-nodes only when defined."
tags: [task, feature_implementation, designer, hierarchy, tree_view]
---

# TASK-218: Scene Hierarchy Display Cleanup and Column Layout Fine-Tuning

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001-C-006`, `F-DSN-HIERARCHY-001-C-008`, `F-DSN-HIERARCHY-001-C-009`, `F-DSN-HIERARCHY-003-C-008`)
  - Follow-up of: [TASK-217-restructure-scene-hierarchy-tree-and-visibility-toggles.md](../archive/TASK-217-restructure-scene-hierarchy-tree-and-visibility-toggles.md)
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `4e942251-5b2f-4328-a128-35f42672e9b2`
  - **Implementation Conversation ID:** `4e942251-5b2f-4328-a128-35f42672e9b2`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-218-preparation-logs.zip](./TASK-218-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-218-logs.zip](./TASK-218-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-218-retro-logs.zip](./TASK-218-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fine-tune the Scene Hierarchy Tree representation (`SceneTreeView`, `SceneTreeModel`, `TreeBuilder`) following TASK-217. The Game and Guide toggle columns in `SceneTreeView` must have fixed, minimal widths (`ResizeMode.Fixed` at 50px each) while the primary label column stretches dynamically. Node labels must be cleaned of redundant technical details (e.g. background filename, player start position, entrance coordinates, obstacle dimension info), stripped of item count badges on folder groups (`Drawings`, `Entrances`, `Scenery Hotspots`), and stripped of superfluous prefixes (`Drawing:`, `Entrance:`). Furthermore, composite drawing nodes must only display component sub-nodes that are actually configured (e.g., stationary objects without dynamic movement controllers must not display a Movement node).

### 2. Functional & Technical Acceptance Criteria
- [x] **Fixed Toggle Column Widths:** In `SceneTreeView`, the `[🎮 Game]` and `[🧭 Guide]` columns have fixed, locked widths (50px each, `QHeaderView.ResizeMode.Fixed`) so they do not expand; only the primary `COL_LABEL` column stretches with tree view resize (`QHeaderView.ResizeMode.Stretch`).
- [x] **Clean Group Folder Labels Without Count Badges:**
  - Group folders are strictly named `Environment`, `Player & Navigation`, `Scenery Hotspots`, `Entrances`, and `Drawings` (count badges like `(3)` are completely stripped).
- [x] **Clean Node Labels Without Technical Details:**
  - `Background` and `Foreground` display simply `Background` and `Foreground` without appending file paths.
  - `Audio` displays `Audio` without raw file paths.
  - `Player` displays `Player` without appending start coordinates (`(Start [x, y])`).
  - `Walkbox` displays `Walkbox` without appending vertex counts.
  - `Obstacle` sub-nodes display `Obstacle` without dimension parameters (`(w=..., d=...)`).
  - Scenery hotspots display strictly their identifier (`hs.id`) without appending name, polygon coordinates, or prefix.
- [x] **No Redundant Prefixes:**
  - Drawing parent nodes display strictly their clean entity ID (e.g. `desk`, `cat`) without `Drawing:` prefix.
  - Entrance nodes display strictly their entrance ID (e.g. `street_east`, `door_tavern`) without `Entrance:` prefix or coordinate tuples.
- [x] **Defined Components Only on Drawings:**
  - Component sub-nodes under drawing items appear strictly if defined on the drawing entity:
    - `Visual` remains present for all visual drawings.
    - `Movement` is only included if the drawing has an active dynamic movement controller (e.g. `patrol`, `ellipse`, `random_walk`); it is omitted for `StaticImageDrawingModel` and drawings with no movement controller or `stationary` mode.
    - `Hotspot` displays as `Hotspot` (or `Hotspot (<id>)` if multiple bound hotspots exist on the same entity).
    - `Obstacle` appears strictly if `blocks_movement: true`.
    - `Perspective Scaling` appears strictly if `perspective_scaling is not None`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (uses existing `SceneModel`, `DrawingBaseModel` subclasses, and `TreeNode`).
- **Interface & API Changes:**
  - `TreeBuilder` label generation methods streamlined to return concise, clean titles without noise or badges.
  - `SceneTreeView.__init__` header configuration updated to assign `QHeaderView.ResizeMode.Fixed` with section width `50` to columns `COL_GAME` (1) and `COL_GUIDE` (2).
- **Design Decisions & Patterns:**
  - `TreeBuilder._populate_drawing_components` inspects drawing capabilities before creating child nodes:
    - Checks whether drawing is dynamic (`MovingImageDrawingModel` or `AnimatedSpriteDrawingModel`) AND has a non-stationary movement controller (`mc is not None and getattr(mc, "type", "") != "stationary"` or equivalent enum/model check).
    - Checks bound hotspots length to format `Hotspot` vs `Hotspot ({hs.id})`.
  - Header column resizing sets:
    ```python
    header.setSectionResizeMode(SceneTreeModel.COL_LABEL, QHeaderView.ResizeMode.Stretch)
    for col in (SceneTreeModel.COL_GAME, SceneTreeModel.COL_GUIDE):
        header.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(col, 50)
    ```
- **Target Files & Work Packages:**
  - **WP1: Hierarchy TreeBuilder Clean Labels & Conditional Components**
    - Source: `src/pacdesigner/hierarchy/tree_builder.py`
    - Tests: `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: SceneTreeView Column Width Configuration & Header Layout**
    - Source: `src/pacdesigner/hierarchy/scene_tree_view.py`
    - Tests: `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Full Quality Gate & Test Alignment**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 282 | -20 | Keep (net reduction from simplifying label formatting) |
  | `src/pacdesigner/hierarchy/scene_tree_view.py` | Source | 97 | +10 | Keep (<200 LOC) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 388 | 0 | Keep unchanged (near 400 LOC ceiling, do not bloat) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 246 | +30 | Keep (<300 LOC) |
- **ADR Reference:** None required (pure UX/display polish conforming to `DSN-HIERARCHY`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacdesigner/hierarchy**
  - [x] [MODIFY] `src/pacdesigner/hierarchy/tree_builder.py`
  - [x] [MODIFY] `src/pacdesigner/hierarchy/scene_tree_view.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [MODIFY] `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Refactored `TreeBuilder` label generation methods in `src/pacdesigner/hierarchy/tree_builder.py` to remove technical details (files, start coords, vertex counts, obstacle dimensions), strip group folder count badges (`Drawings`, `Entrances`, `Scenery Hotspots`), and strip redundant prefixes (`Drawing:`, `Entrance:`).
  - Conditioned drawing component creation: `Movement` is now omitted for static or stationary drawings and only created for dynamic non-stationary movements; `Hotspot`, `Obstacle`, and `Perspective Scaling` are strictly created when configured.
  - Updated `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` to assert clean labels and conditional drawing components. All 6 tests pass.
- **WP2 Completed:**
  - Configured `SceneTreeView` in `src/pacdesigner/hierarchy/scene_tree_view.py` to disable `stretchLastSection` and assign `QHeaderView.ResizeMode.Fixed` (50px each) to `COL_GAME` (col 1) and `COL_GUIDE` (col 2), while `COL_LABEL` (col 0) stretches with `QHeaderView.ResizeMode.Stretch`.
  - Added unit test assertion in `test_scene_tree_view_sync_and_deselection` verifying column resize modes and 50px fixed section sizes for Game and Guide columns (`F-DSN-HIERARCHY-003-C-008`). All 6 tests pass.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` (6 passed in 1.04s)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Full QA suite passed in 135.57s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (135.57s elapsed)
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
- **User Turns / Agent Steps:** 9 user turns / 207 agent steps
- **Phases (Tools & Turns):** Prep: 14 tools (1 user turns) | Impl: 180 tools (8 user turns)
- **Orientation Overhead:** Impl Orient: 85 calls (before first code edit) | Prep Orient: 14 calls
- **Total Tool Invocations:** 194
- **Top Tools:** `run_command`: 94 (48.5%), `view_file`: 46 (23.7%), `replace_file_content`: 21 (10.8%), `manage_task`: 12 (6.2%), `list_dir`: 9 (4.6%)
- **Code Churn:** +331 / -256 lines (Net: +75, Total: 587 across 8 files)
- **Read-to-Write Ratio:** 3.80 | **AST-to-View Ratio:** 0.59 | **Targeted Inspection Ratio:** 0.59

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-218-scene-hierarchy-display-cleanup-and-column-layout.md` (11 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-218-scene-hierarchy-display-cleanup-and-column-layout.md`
  - `test_scene_tree_model.py` (9 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
  - `DSN-HIERARCHY.md` (4 views): `c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (11x on 'TASK-218-scene-hierarchy-display-cleanup-and-column-layout.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'test_scene_tree_model.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'DSN-HIERARCHY.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (85 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (8 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (46 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **`LL-IMP-018` (Disable stretchLastSection for Fixed Trailing Columns in Qt TreeViews):** In `QTreeView` / `QHeaderView`, `stretchLastSection` defaults to `True`, which forces the last column (`COL_GUIDE`) to expand and ignore `setSectionResizeMode(Fixed)` / `resizeSection()` unless `header.setStretchLastSection(False)` is called explicitly. Recorded in `docs/engineering/lessons_learned.md`.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-218-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
