---
id: TASK-250
title: Fix PacDesigner Data Integrity, Viewport Reset, and Selection/Refresh Bugs
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-250: Fix Priority 1 bugs from pacdesigner_architecture_review.md: decouple scene_loaded from commands, fix embedded hotspot detached copy mutation, and fix hierarchy/inspector/canvas selection & refresh bugs."
tags: [task, bug_fix, pacdesigner, undo-redo, inspector, hierarchy, canvaspane]
---

# TASK-250: Fix PacDesigner Data Integrity, Viewport Reset, and Selection/Refresh Bugs

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Bug Report / Review: [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md) (Section 4.2, Section 5.1, Section 5.2, Section 5.4, Priority 1)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `217b6633-d3cd-4e7b-a2df-5894d06dee56`
  - **Implementation Conversation ID:** `10eefa36-eb69-4181-b5f7-6b40c3f6598b`
  - **Retrospective Conversation ID:** `10eefa36-eb69-4181-b5f7-6b40c3f6598b`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-250-preparation-logs.zip](./TASK-250-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-250-logs.zip](./TASK-250-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-250-retro-logs.zip](./TASK-250-retro-logs.zip) (Optional)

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
Resolve all Priority 1 functional and data-integrity bugs identified in [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md):
1. Prevent Undo/Redo commands from emitting `scene_loaded`, which resets viewport zoom/pan and overwrites unsaved visibility settings.
2. Fix the detached `to_hotspot_model()` copy bug in `SceneIO.find_hotspot()` so edits to embedded drawing hotspots persist in the scene model.
3. Fix selection, refresh, tree-label, and asset-picker dispatch bugs across `hierarchy`, `inspector`, and `canvaspane`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Executing or undoing/redoing `UpdateEnvironmentPropertyCommand`, `UpdatePlayerPropertyCommand`, `SetEntranceCommand`, `RemoveEntranceCommand`, `AddDrawingCommand`, `DeleteDrawingCommand`, `AddHotspotCommand`, and `RemoveHotspotCommand` does NOT emit `DocumentContext.scene_loaded` and preserves current canvas zoom/pan and tree visibility checkboxes.
- [ ] Editing properties or `walk_to` geometry of an embedded drawing hotspot (`EmbeddedHotspotModel`) mutates `d.hotspot` directly on the parent drawing and persists across Undo/Redo and scene save.
- [ ] Selecting an individual entrance in the Hierarchy Tree or Canvas mounts `EntranceDetailInspector` (unified `entrance:` / `entrance_` ID convention).
- [ ] Selecting `player:perspective`, `<drawing_id>:perspective`, or `<drawing_id>:hotspot` in the Hierarchy Tree mounts the correct inspector and preserves canvas selection.
- [ ] `InspectorPanel._refresh_current_inspector()` refreshes all inspector types (including `EnvironmentInspector`, `AudioInspector`, `PlayerInspector`, `EntrancesInspector`, `EntranceDetailInspector`) via a structural `InspectorWidgetProtocol`.
- [ ] `DrawingInspector._update_movement_section()` recreates `_movement_subwidget` when the movement type changes and refreshes all `MovementSectionWidgetProtocol` implementations (including `StationaryMovementSection`).
- [ ] `SceneTreeModel._on_drawing_changed()` preserves bare drawing IDs without prepending `"Drawing: "`.
- [ ] `AddDrawingDialog._on_browse_asset()` opens `SpriteSheetPicker` when `"animated_sprite"` is selected.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `DocumentContext` (`src/pacdesigner/state/document_context.py`): Add granular signals (`environment_changed`, `player_changed`, `entrances_changed`, `scene_structure_changed`) so commands notify `SceneTreeModel`, `SceneProjectionBuilder`, and `InspectorPanel` without triggering `scene_loaded`.
  - `SceneIO` (`src/pacdesigner/state/scene_io.py`): Provide a clean lookup returning either `(HotspotModel, None)` or `(EmbeddedHotspotModel, parent_drawing)` (or dedicated `find_hotspot_target`) instead of mutating a detached `to_hotspot_model()` copy.
  - `InspectorWidgetProtocol` (`src/pacdesigner/inspector/inspector_panel.py`): Define `refresh(self) -> None` protocol for uniform inspector refresh.
- **Design Decisions & Patterns:**
  - `scene_loaded` is reserved strictly for `load_scene()` and `new_scene()`.
  - Standardize entrance node IDs to `entrance:<id>` across `tree_builder.py`, `geometry_projection.py`, and `inspector_panel.py`.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests:
      - `tests/functional/unit/pacdesigner/commands/test_hotspot_commands.py` (embedded hotspot mutation test)
      - `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` (verify `scene_loaded` is not emitted)
      - `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` (entrance selection, `player:perspective`, refresh protocol)
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` (movement type switch & `StationaryMovementSection` refresh)
      - `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` (bare drawing ID on `drawing_changed`)
    - Gate: Targeted pytest (confirming new tests fail/reproduce bugs)
  - **WP2: Decouple `scene_loaded` & Fix Embedded Hotspot Mutation**
    - Source:
      - `src/pacdesigner/state/document_context.py`
      - `src/pacdesigner/state/scene_io.py`
      - `src/pacdesigner/commands/drawing_commands.py`
      - `src/pacdesigner/commands/hotspot_commands.py`
      - `src/pacdesigner/commands/scene_property_commands.py`
      - `src/pacdesigner/hierarchy/scene_tree_model.py`
      - `src/pacdesigner/canvaspane/projection_builder.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Fix Selection, Inspector Refresh, Tree Label & AddDrawingDialog Bugs**
    - Source:
      - `src/pacdesigner/hierarchy/tree_builder.py`
      - `src/pacdesigner/hierarchy/scene_tree_model.py`
      - `src/pacdesigner/hierarchy/add_drawing_dialog.py`
      - `src/pacdesigner/canvaspane/projection/geometry_projection.py`
      - `src/pacdesigner/canvaspane/projection_builder.py`
      - `src/pacdesigner/inspector/inspector_panel.py`
      - `src/pacdesigner/inspector/drawing_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Full Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacdesigner/state/document_context.py` | Source | 332 | +15 | Keep |
  | `src/pacdesigner/state/scene_io.py` | Source | 174 | +20 | Keep |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 268 | +5 | Keep |
  | `src/pacdesigner/commands/hotspot_commands.py` | Source | 190 | +25 | Keep |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 191 | +10 | Keep |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 269 | +5 | Keep |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 275 | +15 | Keep |
  | `src/pacdesigner/hierarchy/add_drawing_dialog.py` | Source | 112 | +10 | Keep |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 247 | +15 | Keep |
  | `src/pacdesigner/canvaspane/projection/geometry_projection.py` | Source | 175 | +5 | Keep |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 77 | +20 | Keep |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 308 | +20 | Keep |
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)
### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
#### Source Code Changes
- [ ] Pending

#### Test Code Changes (New & Modified Tests)
- [ ] Pending

### 3. Execution Log / Notes
[To be populated during implementation]

---

## III. QA (Validation & Quality Gate)
### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/ -q`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# To be populated during QA
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 70 agent steps
- **Phases (Tools & Turns):** Prep: 19 tools (6 user turns) | Impl: 106 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 12 calls (before first code edit) | Prep Orient: 19 calls
- **Total Tool Invocations:** 125
- **Top Tools:** `run_command`: 54 (43.2%), `edit_file`: 51 (40.8%), `read_file`: 19 (15.2%), `write_file`: 1 (0.8%)
- **Code Churn:** +407 / -155 lines (Net: +252, Total: 562 across 20 files)
- **Read-to-Write Ratio:** 2.20 | **AST-to-View Ratio:** 0.53 | **Targeted Inspection Ratio:** 0.58

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (19 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-250-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
