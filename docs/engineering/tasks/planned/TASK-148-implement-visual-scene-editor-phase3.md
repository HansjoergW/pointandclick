---
id: TASK-148
title: Implement Visual Scene Editor Phase 3 (Project Root Context, Asset Alignment & Scene Switcher)
type: task
status: under_review
task_type: FEATURE_IMPLEMENTATION
description: Extend the Visual Scene Editor with project root context resolution (--project CLI option), asset and manifest path alignment for F5 debug simulation, project scene discovery with a ScenePickerDialog, and dynamic in-editor scene switching (Ctrl+O).
tags: [task, editor, scene-editor, arcade, project-root, scene-picker, scene-switching, asset-alignment]
conversation_id: "e2b69930-655c-4ca3-b278-9516fd4870ac"
references:
  requirement: "docs/product/requirements/REQ-EDT-scene-editor-phase3.md"
  bug_report: null
  adr: null
---

# TASK-148: Implement Visual Scene Editor Phase 3 (Project Root Context, Asset Alignment & Scene Switcher)

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-EDT-scene-editor-phase3.md](../../../product/requirements/REQ-EDT-scene-editor-phase3.md)
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Subsystem Specification: [docs/product/architecture/subsystems/editor.md](../../../product/architecture/subsystems/editor.md)
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e2b69930-655c-4ca3-b278-9516fd4870ac`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-148-logs.zip](./TASK-148-logs.zip)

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
Currently, launching the scene editor from the repository root (e.g. `pac editor scene -p ./demo_game/assets/data/scenes/room_street.yaml`) causes asset and sound resolution failures during F5 debug simulation because asset paths and manifest locations are resolved relative to the scene file parent or working directory rather than the target game project root. Furthermore, switching scenes requires closing and re-invoking the CLI. This task resolves the project root context (via `--project` / `-d` option and auto-detection), aligns `DebugSimulationLauncher` with the project's game configuration and asset directories, provides an interactive `ScenePickerDialog` with live search, and enables in-editor scene switching (`Ctrl+O`).

### 2. Functional & Technical Acceptance Criteria
- [ ] **CLI Project Root Option (`--project / -d`):** `pac editor scene` accepts an optional `--project / -d` parameter (defaulting to current directory or auto-inferred from scene path).
- [ ] **Project Context Resolution:** Project configuration (`game_config.yaml`), asset directory, items database, and scene directory are resolved through a dedicated `ProjectRootContext` / `EditorContext`.
- [ ] **F5 Debug Simulation Alignment:** `DebugSimulationLauncher` configures `PACGameConfig` using the target project's `AssetConfig`, ensuring audio files, sprite manifests (e.g. `smoke.yaml`), and player sheets load seamlessly without FileNotFoundError.
- [ ] **Scene Discovery & `ScenePickerDialog`:** A searchable Arcade UI dialog discovers and lists all scene YAML/JSON files in the project. If `pac editor scene` is started without a path, the dialog opens automatically.
- [ ] **In-Editor Scene Switching (`Ctrl+O`):** Pressing `Ctrl+O` opens the Scene Picker Dialog. Confirming a new scene cleanly reloads the editor context, resets gizmos and camera, and updates window title/status bar. If changes are unsaved, the user is warned.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Architecture & Layer Alignment:**
  - In accordance with `RULE-EDT-001` and `RULE-EDT-002`, all new components reside exclusively within `pacframework.editor` (subpackages: `state/`, `views/`, `ui/dialogs/`).
  - No module outside of `pacframework.editor` or `pacframework.cli` imports editor code.
  - Runtime game execution continues to rely on `PACGameplayView` via `GameEnvironmentBuilder` and `GameContextBuilder` without modifying core engine interfaces.

- **Data Model & State Specification (`pacframework.editor.state`):**
  - **`ProjectRootContext`** (`src/pacframework/editor/state/project_context.py`):
    - `root_path: Path`
    - `game_config: PACGameConfig | None`
    - `assets_dir: Path`
    - `scenes_dir: Path`
    - `items_path: Path | None`
    - Methods:
      - `detect_project_root(*, search_start: Path | str) -> Path` (looks upward for `game_config.yaml`, `assets/`, `pyproject.toml`)
      - `from_path(*, path: Path | str | None = None) -> ProjectRootContext`
      - `discover_scenes() -> list[tuple[str, Path]]` (scans `scenes_dir` for `*.yaml` and `*.json` scene files, returning `(scene_id, file_path)`)
  - **`EditorContext` Extensions** (`src/pacframework/editor/state/editor_context.py`):
    - Add attribute `project_context: ProjectRootContext` (initialized via optional parameter `project_context: ProjectRootContext | None = None` in `__init__`, `from_file`, and `create_new`).
    - Add method `load_new_scene(*, scene: SceneModel, file_path: Path | None) -> None`: updates `self._scene`, `self._file_path`, resets selection, clears dirty flag, and resets command history.

- **Simulation Launcher Alignment (`pacframework.editor.views.simulation_launcher`):**
  - Update `DebugSimulationLauncher.launch(*, editor_view: SceneEditorView) -> None`:
    - Instead of assembling a synthetic `AssetConfig` pointing only to `file_dir`, read `editor_view.context.project_context`.
    - If `project_context.game_config` exists, use its `AssetConfig` (with `assets_dir`, `player_spritesheet`, `items_file`, etc.) combined with the editor window dimensions.
    - Fallback gracefully to standalone synthetic paths if no project config is discovered.

- **Scene Picker Modal Dialog (`pacframework.editor.ui.dialogs`):**
  - Create `ScenePickerDialog` (`src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`):
    - Implemented as an overlay dialog rendered on screen space.
    - Holds:
      - `scenes: list[tuple[str, Path]]`
      - `filter_query: str`
      - `selected_index: int`
      - `is_visible: bool`
    - Methods:
      - `show(*, scenes: list[tuple[str, Path]]) -> None`
      - `hide() -> None`
      - `on_text(*, text: str) -> None`
      - `on_key_press(*, symbol: int, modifiers: int) -> bool` (Up/Down navigation, Enter to confirm, Escape to cancel, Backspace to delete search text)
      - `draw(*, screen_width: float, screen_height: float) -> None`
      - Callback `on_scene_selected: Callable[[Path], None] | None`

- **Scene Editor View & CLI Integration:**
  - `SceneEditorView` (`src/pacframework/editor/views/scene_editor_view.py`):
    - Add `_scene_picker_dialog: ScenePickerDialog`
    - Add method `open_scene_switcher() -> None`: checks `self._context.is_dirty`; if dirty, logs/displays warning or saves, then opens `ScenePickerDialog`.
    - Keybinding `Ctrl+O`: invokes `open_scene_switcher()`.
    - Method `switch_to_scene(*, scene_path: Path) -> None`: loads the new scene, re-initializes `self._scenery_renderer`, resets `self._camera`, and updates `self.window.set_caption(...)`.
  - CLI `scene_cmd` (`src/pacframework/cli/commands/editor.py`):
    - Add click option `-d` / `--project`: `project_path: str | None = None`
    - Resolves `project_context = ProjectRootContext.from_path(path=project_path or scene_path)`.
    - If neither `scene_path` nor `starting_scene` is provided, discovers scenes from `project_context`: if scenes found, loads the first scene (or game config `starting_scene`) and opens editor with `ScenePickerDialog` visible.

- **Work Package Decomposition:**
  - **WP1: Project Context & Scene Discovery (`pacframework.editor.state.project_context`)**
    - Source: `src/pacframework/editor/state/project_context.py`
    - Target Symbols: `ProjectRootContext` (`detect_project_root`, `from_path`, `discover_scenes`)
    - Tests: `tests/functional/unit/pacframework/editor/state/test_project_context.py`
  - **WP2: Debug Simulation Launcher Alignment**
    - Source: `src/pacframework/editor/views/simulation_launcher.py`
    - Target Symbols: `DebugSimulationLauncher.launch`
    - Tests: `tests/functional/unit/pacframework/editor/views/test_simulation_launcher.py`
  - **WP3: Scene Picker UI Dialog (`ScenePickerDialog`)**
    - Source: `src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`
    - Target Symbols: `ScenePickerDialog` (`show`, `hide`, `on_text`, `on_key_press`, `draw`)
    - Tests: `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`
  - **WP4: In-Editor Scene Switching & CLI Integration**
    - Source: `src/pacframework/editor/views/scene_editor_view.py`, `src/pacframework/editor/state/editor_context.py`, `src/pacframework/cli/commands/editor.py`
    - Target Symbols: `EditorContext.load_new_scene`, `SceneEditorView.open_scene_switcher`, `SceneEditorView.switch_to_scene`, `scene_cmd`
    - Tests: `tests/functional/unit/pacframework/editor/views/test_scene_editor_view.py`, `tests/functional/unit/pacframework/cli/test_editor_cli.py`
  - **WP5: Verification & Quality Gate**
    - Run full QA suite: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Project Context & Resolution**
  - [NEW] `src/pacframework/editor/state/project_context.py`
  - [MODIFY] `src/pacframework/editor/state/editor_context.py`
- [ ] **Component: Simulation Launcher**
  - [MODIFY] `src/pacframework/editor/views/simulation_launcher.py`
- [ ] **Component: Scene Picker Dialog**
  - [NEW] `src/pacframework/editor/ui/dialogs/scene_picker_dialog.py`
- [ ] **Component: Scene Editor View & CLI**
  - [MODIFY] `src/pacframework/editor/views/scene_editor_view.py`
  - [MODIFY] `src/pacframework/cli/commands/editor.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/editor/state/test_project_context.py`
  - [MODIFY] `tests/functional/unit/pacframework/editor/views/test_simulation_launcher.py`
  - [NEW] `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`
  - [MODIFY] `tests/functional/unit/pacframework/editor/views/test_scene_editor_view.py`
  - [MODIFY] `tests/functional/unit/pacframework/cli/test_editor_cli.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/editor/`
- [ ] **Static Code Analysis & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (no upstream leak from `pacframework.editor` into core/presentation).
- [ ] Test coverage meets the framework's threshold requirements (>90%).

### 3. Test & Verification Output
```bash
# Output will be added upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-148-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
