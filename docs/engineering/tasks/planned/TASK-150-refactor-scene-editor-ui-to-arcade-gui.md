---
id: TASK-150
title: Refactor Visual Scene Editor UI to arcade.gui System
type: task
status: planned
task_type: REFACTORING
description: Migrate Visual Scene Editor modal dialogs and future editor UI components to standard arcade.gui (UIManager, UIAnchorLayout, UIBoxLayout, UIInputText, UIFlatButton).
tags: [task, editor, arcade-gui, ui-manager, scene-picker-dialog]
conversation_id: "e2b69930-655c-4ca3-b278-9516fd4870ac"
references:
  requirement: docs/product/requirements/REQ-EDT-scene-editor-phase3.md
  bug_report: null
  adr: null
---

# TASK-150: Refactor Visual Scene Editor UI to arcade.gui System

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: [`docs/product/requirements/REQ-EDT-scene-editor-phase3.md`](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/REQ-EDT-scene-editor-phase3.md)
  - Concept: [`docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md`](file:///c:/ieu/projects/pointAndClick/docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Active Guidelines: [`docs/engineering/guidelines/`](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e2b69930-655c-4ca3-b278-9516fd4870ac`
  - **Execution Logs Archive:** [TASK-150-logs.zip](./TASK-150-logs.zip) (Created during archiving)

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
Refactor the Visual Scene Editor's UI elements from low-level custom Arcade drawing primitives (`arcade.draw_rect_filled`, manual bounding box hit testing) to standard **`arcade.gui`** (`UIManager`, `UIAnchorLayout`, `UIBoxLayout`, `UIInputText`, `UIFlatButton`). Unlike the in-game retro adventure HUD (which adheres to stylized 320x180/640x360 pixel art conventions), the Scene Editor is a developer tool requiring modern, interactive desktop GUI features: native text caret, text selection, real-time widget hover states, automatic layouts, and extensible container hierarchies for upcoming panels (inspectors, component trees, asset browsers).

### 2. Functional & Technical Acceptance Criteria
- [ ] AC-1: `ScenePickerDialog` is refactored to use `arcade.gui.UIManager` and composite widgets (`UIAnchorLayout`, `UIBoxLayout`, `UIInputText`, `UIFlatButton`).
- [ ] AC-2: The search filter input field operates as an `arcade.gui.UIInputText` supporting interactive text editing, caret navigation, and backspace.
- [ ] AC-3: Discovered scene items are rendered via Arcade GUI buttons supporting mouse hover, mouse selection, and click-to-open.
- [ ] AC-4: Keyboard navigation (`Up`, `Down`, `Enter`, `Esc`) remains fully functional alongside mouse interaction.
- [ ] AC-5: `SceneEditorView` manages the lifecycle of the dialog's `UIManager` (`enable()` / `disable()`) cleanly, ensuring canvas mouse dragging and panning are unobstructed when the dialog is hidden.
- [ ] AC-6: All unit tests for `ScenePickerDialog` and `SceneEditorView` pass and maintain >=80% module coverage.
- [ ] AC-7: Full QA verification suite (`poetry run python run_qa.py`) passes without errors or linting/typing warnings.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Design (`src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`):**
  - Encapsulate an internal `arcade.gui.UIManager` (or integrate with an editor-level `UIManager`).
  - Construct a modal `UIAnchorLayout` centered on screen with dark semi-transparent styling.
  - Header: Title `arcade.gui.UILabel`.
  - Search: `arcade.gui.UIInputText` with on-change listener rebuilding or filtering the scene button list.
  - List: Vertical `arcade.gui.UIBoxLayout` displaying filtered scenes as `arcade.gui.UIFlatButton` items.
  - Actions: Footer layout with "Open" and "Cancel" buttons.
  - Lifecycle: `show()` enables the `UIManager` and focuses the search input; `hide()` disables the `UIManager`.
- **View Integration (`src/pacframework/editor/views/scene_editor_view.py`):**
  - When the picker dialog is opened (`open_scene_switcher()`), activate the dialog and its UI manager.
  - In `on_draw()`, invoke `self._scene_picker_dialog.draw()` which dispatches to `ui_manager.draw()`.
  - Ensure `on_resize()` updates the dialog's UI manager dimensions.
- **Target Files & Symbol Contracts:**
  - **WP1: Refactor `ScenePickerDialog` to `arcade.gui`**
    - Source: `src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`
    - Tests: `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`
  - **WP2: Integrate `arcade.gui` Lifecycle in `SceneEditorView`**
    - Source: `src/pacframework/editor/views/scene_editor_view.py`
    - Tests: `tests/functional/unit/pacframework/editor/views/test_scene_editor_view.py`
  - **WP3: Documentation & Verification Gate**
    - Verification: `poetry run python run_qa.py`
    - Docs: Synchronize `docs/product/architecture/code_index.json` and `test_index.json`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene Picker Dialog**
  - [MODIFY] `src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`
- [ ] **Component: Scene Editor View**
  - [MODIFY] `src/pacframework/editor/views/scene_editor_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`
  - [MODIFY] `tests/functional/unit/pacframework/editor/views/test_scene_editor_view.py`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/editor/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements.

### 3. Test & Verification Output
```bash
# Output will be added upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-150-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
