---
id: TASK-294
title: Implement Designer Cutscene Authoring and Choreography Preview
type: task
status: active
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-294: Implement Designer Cutscene Authoring and Choreography Preview."
tags: [task, feature_implementation]
---

# TASK-294: Implement Designer Cutscene Authoring and Choreography Preview

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Target Specifications: [DSN-CUTSCENE-EDITOR.md](../../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) (`F-DSN-CUTSCENE-EDITOR-001` through `005`; **`F-DSN-CUTSCENE-EDITOR-006` explicitly out of scope**), [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) (`F-FW-NARRATIVE-CUTSCENES-005-C-005`, `F-FW-NARRATIVE-CUTSCENES-005-C-006`)
  - SpecSession: [SPEC-SESSION-016-designer-cutscene-authoring.md](../../specs/archive/SPEC-SESSION-016-designer-cutscene-authoring.md)
  - Active Guidelines: [designer.md](../../guidelines/designer.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md), [tests.md](../../guidelines/tests.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `9671dea9-b241-4fba-8c8b-48e0cfa43dcd`
  - **Implementation Conversation ID:** `e36c96d7-4023-45c7-ba60-811b9a3a617c`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-294-thoughts.md](../../../scratch/TASK-294-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-294-preparation-logs.zip](./TASK-294-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-294-logs.zip](./TASK-294-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-294-retro-logs.zip](./TASK-294-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Implement framework cutscene step extensions (`play_animation` and `wait` in `FW-NARRATIVE-CUTSCENES`) and full scene-scoped cutscene authoring in `pacdesigner` (`DSN-CUTSCENE-EDITOR` features `001`–`005`): `Cutscenes` Hierarchy integration, dockable Cutscene Sequencer with arbitrary `parallel`/`sequential` nesting, contextual step parameter Inspector with dynamic pickers, `GuidePane`/`EditorPane` choreography visualization and spatial picking, and lightweight in-editor choreography preview + `DSN-PREVIEW-RUNNER` launch support. Generic key-value/YAML fallback editing for unrecognized custom steps (`F-DSN-CUTSCENE-EDITOR-006`) is explicitly deferred out of scope.

### 2. Functional & Technical Acceptance Criteria
- [x] **Framework `play_animation` & `wait` (`F-FW-NARRATIVE-CUTSCENES-005-C-005`, `C-006`):** `CutsceneRunner` executes `play_animation` (`entity_id`, `animation`, `loop=False`, `wait=True`; rejects `loop=True` with `wait=True`) and `wait` (`duration >= 0`) headlessly.
- [x] **Hierarchy & Scene Cutscene Management (`F-DSN-CUTSCENE-EDITOR-001`):** `DSN-HIERARCHY` displays a `Cutscenes` node supporting create, rename (atomically updating `initial_cutscene` and hotspot `cutscene:<id>` references), duplicate, and delete via `QUndoCommand`s; `PlayerInspector` exposes `initial_cutscene` dropdown; `HotspotInspector` suggests `cutscene:<id>` actions.
- [x] **Cutscene Sequencer Dock (`F-DSN-CUTSCENE-EDITOR-002`):** Selecting a cutscene opens the dockable Cutscene Sequencer with arbitrary `parallel`/`sequential` nesting, categorized action insertion, reordering, duplication, deletion, empty-state prompt, and inline validation badges (missing entity, `walk_to` outside `Walkbox`, `play_animation` `loop=True & wait=True`).
- [ ] **Contextual Step Inspector (`F-DSN-CUTSCENE-EDITOR-003`):** Selecting a step populates `DSN-INSPECTOR` with dynamic entity/animation dropdowns, `walk_to` `absolute`/`relative_entity` + `store_origin` switching, `start_dialog`, `camera_zoom`/`camera_reset` (`zoom`, `duration`, `target_entity_id`, `wait`), and `wait` (`duration`).
- [ ] **Canvas Choreography & Spatial Picking (`F-DSN-CUTSCENE-EDITOR-004`):** `GuidePane` renders chained, numbered `walk_to` paths and target ghosts for the selected cutscene; `EditorPane` provides draggable handles and click-to-pick for `walk_to` targets (`QUndoCommand` backed) and bidirectional step selection.
- [ ] **In-Editor & Runtime Preview (`F-DSN-CUTSCENE-EDITOR-005`):** Sequencer transport controls (`Play`, `Pause`, `Stop`, `Step`, `Reset`) animate choreography on the Designer canvas using `Walkbox` A* pathfinding, highlight active steps, show auto-advancing `start_dialog` callouts, and restore clean scene state without dirtying `DocumentContext`; `DSN-PREVIEW-RUNNER` can launch a full runtime preview at a selected cutscene.
- [ ] **QA & Spec Sync:** `poetry run python run_qa.py` passes with >90% coverage and `F-FW-NARRATIVE-CUTSCENES-005-C-005`/`C-006` + `F-DSN-CUTSCENE-EDITOR-001`..`005` are synced to `IMPLEMENTED` / `tested: true` upon completion.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-NARRATIVE-CUTSCENES-005-C-005` | Constraint | Built-in `play_animation` step model & handler (`entity_id`, `animation`, `loop`, `wait`) | [x] | [x] | [ ] |
| `F-FW-NARRATIVE-CUTSCENES-005-C-006` | Constraint | Built-in `wait` step model & handler (`duration: float >= 0`) | [x] | [x] | [ ] |
| `F-DSN-CUTSCENE-EDITOR-001` | Feature | Scene Cutscene Discovery, Hierarchy Integration & Initial Cutscene (`C-001`..`C-004`) | [x] | [x] | [ ] |
| `F-DSN-CUTSCENE-EDITOR-002` | Feature | Cutscene Sequencer Dock & Arbitrary Nested ActionList Editing (`C-001`..`C-004`) | [x] | [x] | [ ] |
| `F-DSN-CUTSCENE-EDITOR-003` | Feature | Contextual Step Parameter Inspector & Dynamic Scene Pickers (`C-001`..`C-004`) | [ ] | [ ] | [ ] |
| `F-DSN-CUTSCENE-EDITOR-004` | Feature | Canvas Visualization, Spatial Picking & Interactive Gizmos (`C-001`..`C-002`) | [ ] | [ ] | [ ] |
| `F-DSN-CUTSCENE-EDITOR-005` | Feature | In-Editor Choreography Preview & Runtime Preview Integration (`C-001`..`C-004`) | [ ] | [ ] | [ ] |

- **Data Model Changes:**
  - `src/pacframework/core/narrative/cutscenes/models.py`: Add `CutsceneStepPlayAnimation` (`action: Literal["play_animation"]`, `entity_id: str`, `animation: str`, `loop: bool = False`, `should_wait: bool = Field(default=True, alias="wait")`, `@model_validator` rejecting `loop=True and should_wait=True`) and `CutsceneStepWait` (`action: Literal["wait"]`, `duration: float = Field(ge=0.0)`); extend `CutsceneStepModel` union.
  - `src/pacdesigner/preview/models.py`: Add `initial_cutscene_override: str | None = None` to `PreviewConfigModel`.
- **Interface & API Changes:**
  - `src/pacframework/core/registries/cutscene.py` & `src/pacframework/core/narrative/cutscene_runner.py`: Extend `CutsceneContext` with `elapsed_time: float` (updated deterministically by `CutsceneRunner.update(delta_time=...)`) so `handle_wait` advances purely on simulated `delta_time` without wall-clock flakiness.
  - `src/pacframework/core/scene/entities.py`: Add `play_animation(*, animation: str, loop: bool = False, on_complete: Callable[[], None] | None = None) -> None` to `Entity` / `MovingEntity` (updating active animation sequence and invoking `on_complete` when a non-looping animation finishes).
  - `src/pacframework/core/registries/cutscene_handlers.py`: Add `handle_play_animation(*, step: CutsceneStepPlayAnimation, context: CutsceneContext) -> StepExecutionResultModel` and `handle_wait(*, step: CutsceneStepWait, context: CutsceneContext) -> StepExecutionResultModel`; register both in `register_default_cutscene_handlers`.
  - `src/pacframework/presentation/preview_bootstrap.py`: Extend `_inject_preview_state` to read `state_payload.custom_data.get("initial_cutscene_override")` and publish `CutsceneStartRequestedEvent` when the target cutscene exists in the loaded scene.
  - `src/pacdesigner/state/cutscene_mutator.py`: Pure functions/class `CutsceneMutator` operating on `SceneModel` + step index paths (`StepPath = tuple[int, ...]`) for `create_cutscene`, `rename_cutscene` (with `initial_cutscene` & hotspot `cutscene:<id>` sync), `duplicate_cutscene`, `delete_cutscene`, `insert_step`, `remove_step`, `move_step`, `update_step`.
  - `src/pacdesigner/cutscene/sequencer_panel.py`: `CutsceneSequencerPanel(QWidget)` exposing `step_selected(str, tuple[int, ...])`, `play_requested(str)`, `pause_requested()`, `stop_requested()`, `step_forward_requested()`, `reset_requested()`.
  - `src/pacdesigner/inspector/cutscene_step_inspector.py`: `CutsceneStepInspector(QWidget)` with decomposed private helpers (`_build_movement_section`, `_build_animation_section`, `_build_camera_section`, `_build_dialog_section`, `_build_timing_section`) and `blockSignals(True)` in-place updates (`CDE-QT6-001`).
- **Design Decisions & Patterns:**
  - **Path-Addressed Immutable Step Mutations:** Nested `parallel`/`sequential` trees are addressed by `tuple[int, ...]` index paths; every mutation clones and replaces the cutscene step list inside an atomic `QUndoCommand` (`UpdateCutsceneStepsCommand`).
  - **Decomposed `pacdesigner.cutscene` Subpackage:** Isolate `sequencer_model.py`, `sequencer_panel.py`, and `preview_player.py` in a dedicated `src/pacdesigner/cutscene/` package to keep `main_window.py` (currently 586 LOC) under 610 LOC and avoid monolithic widgets (`CDE-PYT-021`).
  - **Non-Mutating Preview Snapshot:** `CutscenePreviewPlayer` snapshots entity positions, facing directions, animations, and camera zoom before playback and restores them on `Stop`/`Reset` without touching `DocumentContext` dirty state.
  - **PySide6 Handle Stability (`CDE-QT6-002`, `CDE-QT6-003`):** `CutsceneGizmo` keeps `pos()` at `(0, 0)` and updates target handle positions in-place during drag.
- **Target Files & Work Packages:**
  - [x] **WP1: Framework `play_animation` & `wait` Cutscene Steps**
    - Source: `src/pacframework/core/narrative/cutscenes/models.py`, `src/pacframework/core/registries/cutscene.py`, `src/pacframework/core/narrative/cutscene_runner.py`, `src/pacframework/core/scene/entities.py`, `src/pacframework/core/registries/cutscene_handlers.py`
    - Tests: `tests/functional/unit/pacframework/core/narrative/cutscenes/test_models.py`, `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`, `tests/functional/unit/pacframework/core/narrative/test_cutscene_runner.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Designer Cutscene Mutator, Undo Commands & Hierarchy Integration**
    - Source: `src/pacdesigner/state/cutscene_mutator.py`, `src/pacdesigner/commands/cutscene_commands.py`, `src/pacdesigner/hierarchy/tree_builder.py`, `src/pacdesigner/hierarchy/scene_tree_model.py`, `src/pacdesigner/inspector/player/player_inspector.py`, `src/pacdesigner/inspector/hotspot_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_cutscene_mutator.py`, `tests/functional/unit/pacdesigner/commands/test_cutscene_commands.py`, `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py`, `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`, `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Cutscene Sequencer Dock & Nested ActionList Editor**
    - Source: `src/pacdesigner/cutscene/__init__.py`, `src/pacdesigner/cutscene/sequencer_model.py`, `src/pacdesigner/cutscene/sequencer_panel.py`, `src/pacdesigner/app/layout_manager.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/cutscene/test_sequencer_model.py`, `tests/functional/unit/pacdesigner/cutscene/test_sequencer_panel.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP4: Contextual Step Parameter Inspector & Dynamic Scene Pickers**
    - Source: `src/pacdesigner/inspector/cutscene_step_inspector.py`, `src/pacdesigner/inspector/inspector_panel.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_cutscene_step_inspector.py`, `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP5: Canvas Choreography Visualization & Interactive Spatial Picking**
    - Source: `src/pacdesigner/canvaspane/cutscene_overlay.py`, `src/pacdesigner/canvaspane/cutscene_gizmo.py`, `src/pacdesigner/canvaspane/projection_builder.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_cutscene_overlay.py`, `tests/functional/unit/pacdesigner/canvaspane/test_cutscene_gizmo.py`, `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [ ] **WP6: In-Editor Choreography Preview, Runtime Preview Runner & E2E**
    - Source: `src/pacdesigner/cutscene/preview_player.py`, `src/pacdesigner/preview/models.py`, `src/pacdesigner/preview/run_dialog.py`, `src/pacdesigner/preview/state_builder.py`, `src/pacframework/presentation/preview_bootstrap.py`
    - Docs / E2E SSOT: `docs/product/usecases/dsn/UC-DSN-015-cutscene-authoring-and-choreography-preview.md`, `docs/product/usecases/dsn/e2e_coverage.yaml`
    - Tests: `tests/functional/unit/pacdesigner/cutscene/test_preview_player.py`, `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`, `tests/functional/unit/pacdesigner/preview/test_state_builder.py`, `tests/functional/e2e/pacdesigner/test_e2e_cutscene_editor.py`
    - Gate: `poetry run python run_qa.py` -> `git commit`

#### Module Size Pre-Flight Check (`CDE-PYT-018` / `CDE-TST-011`)
| File Path | Current LOC | Est. Added LOC | Projected LOC | Status |
| :--- | :---: | :---: | :---: | :--- |
| `src/pacframework/core/narrative/cutscenes/models.py` | 128 | +25 | 153 | Normal (<=500) |
| `src/pacframework/core/registries/cutscene.py` | 282 | +15 | 297 | Normal (<=500) |
| `src/pacframework/core/narrative/cutscene_runner.py` | 274 | +20 | 294 | Normal (<=500) |
| `src/pacframework/core/scene/entities.py` | 399 | +35 | 434 | Normal (<=500) |
| `src/pacframework/core/registries/cutscene_handlers.py` | 316 | +55 | 371 | Normal (<=500) |
| `src/pacframework/presentation/preview_bootstrap.py` | 152 | +18 | 170 | Normal (<=500) |
| `src/pacdesigner/state/cutscene_mutator.py` | 0 (New) | +140 | 140 | Normal (<=500) |
| `src/pacdesigner/commands/cutscene_commands.py` | 0 (New) | +180 | 180 | Normal (<=500) |
| `src/pacdesigner/hierarchy/tree_builder.py` | 329 | +35 | 364 | Normal (<=500) |
| `src/pacdesigner/hierarchy/scene_tree_model.py` | 331 | +35 | 366 | Normal (<=500) |
| `src/pacdesigner/inspector/player/player_inspector.py` | 178 | +30 | 208 | Normal (<=500) |
| `src/pacdesigner/inspector/hotspot_inspector.py` | 165 | +30 | 195 | Normal (<=500) |
| `src/pacdesigner/cutscene/sequencer_model.py` | 0 (New) | +150 | 150 | Normal (<=500) |
| `src/pacdesigner/cutscene/sequencer_panel.py` | 0 (New) | +240 | 240 | Normal (<=500) |
| `src/pacdesigner/app/layout_manager.py` | 41 | +25 | 66 | Normal (<=500) |
| `src/pacdesigner/app/main_window.py` | 586 | +20 | 606 | Soft Advisory (500-800) |
| `src/pacdesigner/inspector/cutscene_step_inspector.py` | 0 (New) | +280 | 280 | Normal (<=500) |
| `src/pacdesigner/inspector/inspector_panel.py` | 120 | +25 | 145 | Normal (<=500) |
| `src/pacdesigner/canvaspane/cutscene_overlay.py` | 0 (New) | +180 | 180 | Normal (<=500) |
| `src/pacdesigner/canvaspane/cutscene_gizmo.py` | 0 (New) | +180 | 180 | Normal (<=500) |
| `src/pacdesigner/canvaspane/projection_builder.py` | 355 | +30 | 385 | Normal (<=500) |
| `src/pacdesigner/cutscene/preview_player.py` | 0 (New) | +240 | 240 | Normal (<=500) |
| `src/pacdesigner/preview/models.py` | 43 | +12 | 55 | Normal (<=500) |
| `src/pacdesigner/preview/run_dialog.py` | 292 | +25 | 317 | Normal (<=500) |
| `src/pacdesigner/preview/state_builder.py` | 85 | +15 | 100 | Normal (<=500) |
| `tests/functional/unit/pacframework/core/narrative/cutscenes/test_models.py` | 74 | +80 | 154 | Normal (<=500) |
| `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py` | 173 | +100 | 273 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/state/test_cutscene_mutator.py` | 0 (New) | +160 | 160 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/commands/test_cutscene_commands.py` | 0 (New) | +180 | 180 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/cutscene/test_sequencer_model.py` | 0 (New) | +160 | 160 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/cutscene/test_sequencer_panel.py` | 0 (New) | +200 | 200 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/inspector/test_cutscene_step_inspector.py` | 0 (New) | +240 | 240 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/canvaspane/test_cutscene_overlay.py` | 0 (New) | +150 | 150 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/canvaspane/test_cutscene_gizmo.py` | 0 (New) | +160 | 160 | Normal (<=500) |
| `tests/functional/unit/pacdesigner/cutscene/test_preview_player.py` | 0 (New) | +220 | 220 | Normal (<=500) |
| `tests/functional/e2e/pacdesigner/test_e2e_cutscene_editor.py` | 0 (New) | +180 | 180 | Normal (<=500) |

- **ADR Reference:** None (uses existing `CutsceneStepRegistry`, `QUndoCommand`, 3-pane `CanvasPane`, and `PreviewStateBuilder` architectures).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: [Component Name]**
  - [NEW/MODIFY/DELETE] [filename.py](file:///absolute/path/to/file.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW/MODIFY/DELETE] [test_filename.py](file:///absolute/path/to/test_filename.py)
- [ ] **Integration & Smoke Tests**
  - [NEW/MODIFY/DELETE] [test_it_filename.py](file:///absolute/path/to/test_it_filename.py)

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [ ] **Unit Tests:** [Description & Command] -> `poetry run pytest tests/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis
<!--
Automatically populated by finalize-task or filled out during task closing.
Captures quantitative efficiency metrics, detected hotspots/loops, and actionable learnings.
-->

### 1. Quantitative Metrics
<!-- Rendered from TaskEfficiencyReport (Steps, Turns, Tool Breakdown, Ratios) -->
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- [Known operational friction patterns cross-referenced against docs/engineering/lessons_learned.md]

### 4. Actionable Lessons Learned for Repository
<!-- Candidate learnings to be synchronized with docs/engineering/lessons_learned.md -->
- None

---

## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-294-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

