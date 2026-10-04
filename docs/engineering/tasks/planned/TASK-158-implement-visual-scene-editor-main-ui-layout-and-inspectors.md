---
id: TASK-158
title: Implement Visual Scene Editor Main UI Shell, Docked Component Tree, and Property Inspector Layout
type: task
status: UNDER_REVIEW
task_type: FEATURE_IMPLEMENTATION
description: Establish the production arcade.gui main UI shell for the Visual Scene Editor, featuring a top action toolbar, a left docked hierarchical SceneTreeWidget with expandable/collapsible nodes, a right docked PropertyInspectorPanel showing read-only selection details, and a responsive central viewport canvas layout.
tags: [task, editor, scene-editor, arcade-gui, ui-shell, component-tree, property-inspector, ui-layout]
conversation_id: "9e09a8ce-578f-4281-9243-19921168c8e6"
references:
  requirement: docs/product/requirements/REQ-EDT-scene-editor-phase4a-ui-frame.md
  bug_report: null
  adr: null
---

# TASK-158: Implement Visual Scene Editor Main UI Shell, Docked Component Tree, and Property Inspector Layout

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: [docs/product/requirements/REQ-EDT-scene-editor-phase4a-ui-frame.md](../../../product/requirements/REQ-EDT-scene-editor-phase4a-ui-frame.md)
  - UI Subsystem Specification: [docs/product/architecture/subsystems/editor_ui.md](../../../product/architecture/subsystems/editor_ui.md)
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Editor Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../../../product/architecture/subsystems/editor.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `9e09a8ce-578f-4281-9243-19921168c8e6`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** null

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).
- 📏 **Module Size Limits (CDE-PYT-018 / CDE-TST-011):** Source files under `src/` and test files under `tests/` must strictly remain $\le 400$ LOC. Proactively decompose into dedicated submodules.

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish the complete, production-ready `arcade.gui` application UI shell for the Visual Scene Editor (`pacframework.editor`) complying with [editor_ui.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/editor_ui.md). The editor interface will feature:
1. A top-docked action toolbar with buttons for saving, undo/redo, launching debug simulation (`F5`), opening scenes (`Ctrl+O`), and toggling overlay filters.
2. A left-docked hierarchical scene component tree (`SceneTreeWidget`) presenting a 3-level hierarchy (scene root, scenery objects, player/walkbox navigation, hotspots with action items) with expandable/collapsible branch nodes, click-selection, and panel collapse toggle.
3. A right-docked property inspector (`PropertyInspectorPanel`) presenting structured read-only cards for the currently selected element (type, ID, coordinates, action list bindings, vertices) with panel collapse toggle.
4. Full bidirectional selection synchronization between viewport canvas gizmos and tree/inspector.
5. A maximized, responsive central canvas viewport with proper event isolation (UI clicks do not trigger canvas panning or gizmo dragging) and window resizing support.
6. Decomposing `scene_editor_view.py` (currently 397 LOC) to remain strictly $\le 300$ LOC while delegating UI shell coordination cleanly.

### 2. User Stories & Acceptance Criteria
- **US-1: Top Action Toolbar**
  - Developer can click top toolbar buttons to trigger save, undo, redo, debug simulation, scene switching dialog, and overlay toggles.
  - *AC-1:* Top toolbar renders at the top of the editor window using `arcade.gui`.
  - *AC-2:* Button events dispatch cleanly to the editor view and context without crashing.
- **US-2: Left Scene Component Tree with Collapse Toggle**
  - Developer can inspect the scene's hierarchy in a left-docked panel, expand/collapse 3-level branches, click nodes to select elements, and toggle panel collapse.
  - *AC-1:* Renders 3-level hierarchical tree with scene root, scenery, walkbox, and hotspots with action lists.
  - *AC-2:* Clicking nodes updates `context.selection` and highlights active node.
  - *AC-3:* Expand/collapse toggles show/hide branch children.
  - *AC-4:* Collapse toggle hides/shows panel, updating central canvas bounds.
- **US-3: Right Property Inspector Panel with Collapse Toggle**
  - Developer can view all properties of the selected component in a structured right-docked panel and toggle panel collapse.
  - *AC-1:* Displays a clear placeholder when no element is selected.
  - *AC-2:* Displays ID, type, position/walk_to, action summaries, or polygon vertex lists when an element is selected.
  - *AC-3:* Collapse toggle hides/shows panel, updating central canvas bounds.
- **US-4: Viewport Bounding & Bidirectional Selection Sync**
  - Developer has maximum canvas space in the center, UI interactions do not leak into canvas dragging, and selections sync both ways.
  - *AC-1:* Canvas panning and gizmo clicks only occur when the cursor is in the center viewport outside UI panels.
  - *AC-2:* Canvas clicks on gizmos select corresponding tree nodes and update inspector; tree node clicks highlight canvas gizmos.
  - *AC-3:* Window resize events adjust the panel dock layouts and canvas camera viewport smoothly.

### 3. Scope & Work Packages

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
- `src/pacframework/editor/views/scene_editor_view.py`: Currently **397 LOC** (critical threshold!).
  - *Pre-flight action:* We must proactively extract UI event coordination, camera setup, and dock integration into dedicated submodules (`src/pacframework/editor/ui/shell/`, `src/pacframework/editor/ui/tree/`, `src/pacframework/editor/ui/inspector/`, `src/pacframework/editor/ui/toolbar/`). `scene_editor_view.py` will be streamlined to $\approx 200$ LOC.

#### Work Packages:
- **WP1: UI Shell Infrastructure & Top Action Toolbar**
  - `src/pacframework/editor/ui/toolbar/editor_toolbar.py` (New): Toolbar widget layout with buttons and action callbacks.
  - `src/pacframework/editor/ui/toolbar/toolbar_styles.py` (New): Clean dark theme styling tokens.
  - `tests/functional/editor/test_editor_toolbar.py` (New): Headless test for toolbar button events.
- **WP2: Hierarchical Scene Component Tree Widget**
  - `src/pacframework/editor/ui/tree/tree_node.py` (New): Node model supporting 3-level parent-child hierarchy, expand/collapse, and selection metadata.
  - `src/pacframework/editor/ui/tree/scene_tree_widget.py` (New): `arcade.gui` composite widget rendering tree nodes with indentation, icons, click handling, and collapse button.
  - `src/pacframework/editor/ui/tree/tree_builder.py` (New): Constructs tree hierarchy from `SceneModel`.
  - `tests/functional/editor/test_scene_tree_widget.py` (New): Headless tests for tree construction, expansion, and node clicks.
- **WP3: Right-Docked Property Inspector Panel**
  - `src/pacframework/editor/ui/inspector/property_inspector_panel.py` (New): Formats and renders properties for hotspots, walkboxes, entrances, and scenery with collapse button.
  - `tests/functional/editor/test_property_inspector_panel.py` (New): Tests formatting for all element types.
- **WP4: UI Shell Coordinator & SceneEditorView Integration**
  - `src/pacframework/editor/ui/shell/editor_ui_shell.py` (New): Composite layout manager tying toolbar, left tree dock, right inspector dock, and central viewport bounds together with bidirectional selection sync.
  - `src/pacframework/editor/views/scene_editor_view.py`: Refactor to integrate `EditorUIShell`, update input routing so UI events take precedence, and reduce line count to $<300$ LOC.
  - `tests/functional/editor/test_scene_editor_view.py`: Update/extend tests for UI shell and mouse hit-testing isolation.

---

## II. HOW (Design & Implementation Notes)
*(To be populated during implementation)*

---

## III. QA (Verification & Quality Gate)
*(To be populated during verification)*

---

## IV. Archiving
*(To be populated upon task completion)*
