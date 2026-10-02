---
id: TASK-146
title: Implement Visual Scene Editor Phase 2 (Debug Simulation Mode, Undo/Redo & Layer Visibility)
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Extend the Visual Scene Editor subsystem with In-Engine Debug Simulation Mode (F5 Play/Edit switcher, headless HUD, state injection), multi-level Undo/Redo command history, layer visibility filters, and hotkey legend overlay.
tags: [task, editor, scene-editor, arcade, debug-mode, undo-redo, layers, hotkeys, compliance]
conversation_id: "b55ca924-d224-49c5-bdc6-28ae800101c1"
references:
  requirement: "docs/product/requirements/REQ-EDT-scene-editor-phase2.md"
  bug_report: null
  adr: null
---

# TASK-146: Implement Visual Scene Editor Phase 2 (Debug Simulation Mode, Undo/Redo & Layer Visibility)

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-EDT-scene-editor-phase2.md](../../../product/requirements/REQ-EDT-scene-editor-phase2.md)
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../../../product/architecture/subsystems/editor.md)
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b55ca924-d224-49c5-bdc6-28ae800101c1`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-146-logs.zip](./TASK-146-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).
- 🎮 **Arcade 3.3.3 API Verification:** Always consult `.agents/skills/arcade-guide/SKILL.md` and use `poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py <symbol>` before generating Arcade rendering, shapes, cameras, or events.

---

## I. WHAT (Definition & Scope)

### 1. Goal
Following the delivery of the Phase 1 Visual Scene Editor MVP (TASK-143), developers need rapid in-engine testing capability, safeguard mechanisms against accidental modifications, and inspection ergonomics.
This task delivers Phase 2 of the Scene Editor:
1. **In-Engine Debug Simulation Mode (`SceneDebugView`):** Seamless transition (`F5`) from editor to playable gameplay using the active scene and an optional spawn/inventory/flag injection config (`DebugLaunchConfig`) with headless HUD (suppressed menus/inventory bar). Pressing `Esc` returns directly to the editor.
2. **Undo / Redo Command History:** Action stack (`CommandHistory`) supporting `Ctrl+Z` and `Ctrl+Y` across vertex manipulations and additions/removals.
3. **Layer Visibility & Filter Controls:** Toggling background (`B`), foreground (`F`), walkbox (`W`), hotspots (`H`), and grid (`G`), automatically disabling gizmo hit-testing on hidden layers.
4. **Hotkey Legend Overlay (`F1` / `?`):** Built-in semi-transparent shortcut cheat sheet.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Debug Simulation & Headless HUD (REQ-EDT2-001, REQ-EDT2-002, REQ-EDT2-003):**
  - Pressing `F5` in `SceneEditorView` launches `SceneDebugView` within the same Arcade window.
  - Standard main menus and persistent inventory bars are hidden in headless mode; a lightweight editor debug bar displays scene metadata and "Return (Esc)".
  - Pressing `Esc` in `SceneDebugView` cleanly returns to `SceneEditorView` with exact camera position and zoom preserved.
  - Supports `DebugLaunchConfig` (spawn position, injected inventory items, initial ink story flags).
- [ ] **Undo / Redo System (REQ-EDT2-004):**
  - Moving walkbox vertices, adding vertices, deleting vertices, and moving hotspot vertices record undoable commands in `CommandHistory`.
  - Pressing `Ctrl+Z` reverts the most recent action; `Ctrl+Y` re-executes it.
  - Canvas updates immediately upon undo/redo.
  - The dirty indicator reflects whether uncommitted modifications remain.
- [ ] **Layer Visibility Toggles (REQ-EDT2-005):**
  - Toggling keys (`B`, `F`, `W`, `H`, `G`) show/hide respective canvas elements.
  - Hidden layers do not capture mouse hover or click drag events.
  - Status bar displays active layer status.
- [ ] **Hotkey Help Overlay (REQ-EDT2-006):**
  - Pressing `F1` or `?` toggles a cleanly styled overlay listing keyboard shortcuts and mouse bindings.
- [ ] **Quality & Architecture Gate:**
  - Automated tests cover `CommandHistory`, `DebugLaunchConfig`, `SceneDebugView` transitions, and layer filter toggles.
  - All tests pass via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Component Structure under `src/pacframework/editor/`
- **`state/commands.py` (New):**
  - `EditorCommand` (Protocol with `execute() -> None` and `undo() -> None`).
  - Concrete commands: `MoveWalkboxVertexCommand`, `InsertWalkboxVertexCommand`, `RemoveWalkboxVertexCommand`, `MoveHotspotVertexCommand`.
  - `CommandHistory`: Stack with `undo()`, `redo()`, `push()`, and `can_undo`/`can_redo`.
- **`state/debug_config.py` (New):**
  - `DebugLaunchConfig`: Dataclass holding `spawn_point: tuple[float, float] | None`, `initial_items: list[str]`, `active_item: str | None`, `story_flags: dict[str, Any]`.
- **`views/scene_debug_view.py` (New):**
  - Subclasses `arcade.View` (or wraps `PACGameplayView`) configuring `headless_hud=True`.
  - Renders minimal top/bottom debug banner with FPS, world coordinate of player, and Return button.
  - Intercepts `on_key_press` for `arcade.key.ESCAPE` or `arcade.key.F5` to return to `parent_editor_view`.
- **`canvas/overlays/hotkey_overlay.py` (New):**
  - Renders the `F1` help cheat sheet overlay using Arcade drawing primitives or `arcade.Text`.
- **`canvas/overlays/layer_filters.py` (New):**
  - `LayerVisibility`: Dataclass with booleans `show_background`, `show_foreground`, `show_walkbox`, `show_hotspots`, `show_grid`.

#### B. Work Packages
- **WP1: Undo/Redo Action Architecture (`CommandHistory`)**
  - Targets:
    - `src/pacframework/editor/state/commands.py`
    - `src/pacframework/editor/state/editor_context.py`
    - `tests/functional/editor/test_commands.py`
- **WP2: Layer Filters & Hotkey Help Overlay**
  - Targets:
    - `src/pacframework/editor/canvas/overlays/layer_filters.py`
    - `src/pacframework/editor/canvas/overlays/hotkey_overlay.py`
    - `src/pacframework/editor/views/scene_editor_view.py`
    - `tests/functional/editor/test_layer_filters.py`
- **WP3: In-Engine Debug Simulation Mode & Headless HUD (`SceneDebugView`)**
  - Targets:
    - `src/pacframework/editor/state/debug_config.py`
    - `src/pacframework/editor/views/scene_debug_view.py`
    - `src/pacframework/editor/views/scene_editor_view.py`
    - `tests/functional/editor/test_debug_simulation.py`
- **WP4: QA Gate & Compliance Verification**
  - Run full test suite and compliance checks: `poetry run python run_qa.py`.

---

## II. HOW (Execution & Implementation Log)

### 1. Pre-Flight Verification
- Clean workspace check: `git status --porcelain`
- Branch: `feat/task-146-scene-editor-phase2`

### 2. Implementation Steps
- [ ] WP1: Implement Undo/Redo commands and integrate with `EditorContext`.
- [ ] WP2: Implement Layer Visibility filters and Hotkey Help overlay.
- [ ] WP3: Implement `SceneDebugView`, `DebugLaunchConfig`, and `F5` / `Esc` view transitions.
- [ ] WP4: Run full QA verification gate.

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run pytest tests/functional/editor/ -v`
- [ ] `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Editor layer isolation test passes (`test_editor_layer_isolation`).
- [ ] Coverage remains >90%.

### 3. Test & Verification Output
*(To be recorded upon QA gate execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip execution log to `TASK-146-logs.zip`.
- [ ] Finalize task and update index.
