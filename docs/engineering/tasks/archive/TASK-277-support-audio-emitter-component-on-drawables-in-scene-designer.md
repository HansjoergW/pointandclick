---
id: TASK-277
title: Support Audio Emitter Component on Drawables in Scene Designer
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-277: Support Audio Emitter Component on Drawables in Scene Designer."
tags: [task, feature_implementation]
---

# TASK-277: Support Audio Emitter Component on Drawables in Scene Designer

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specifications:
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-004`, new `F-DSN-INSPECTOR-013`)
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001-C-006`, `F-DSN-HIERARCHY-003-C-003`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-009`, new `F-DSN-CANVAS-009-C-015`)
    - [DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md) (`F-DSN-COMMAND-UNDO-001`)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `46513817-f7c7-495b-80a4-391c5daab3d9`
  - **Implementation Conversation ID:** `46513817-f7c7-495b-80a4-391c5daab3d9`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-277-thoughts.md](../../../scratch/TASK-277-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-277-preparation-logs.zip](./TASK-277-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-277-logs.zip](./TASK-277-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-277-retro-logs.zip](./TASK-277-retro-logs.zip) (Optional)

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
In `pacframework`, a scene drawing can have an attached positional `AudioEmitterModel` in `scene.audio.emitters` bound via `target_entity_id == drawing.id` (evaluated at runtime by `GameplayAudioCoordinator`). However, `pacdesigner` currently provides no UI to view, attach, edit, or detach an audio emitter component on a drawing. This task adds full Audio Emitter component support to the Scene Designer—covering the Hierarchy Tree, `DrawingInspector` (`+ Add Component` / dedicated `DrawingAudioSection`), atomic Undo/Redo commands, and `GuidePane` attenuation radius visualization—while synchronizing the corresponding `DSN-*` specification documents.

### 2. Functional & Technical Acceptance Criteria
- [x] **Specification Synchronization (Spec-First):** `DSN-INSPECTOR.md`, `DSN-HIERARCHY.md`, and `DSN-CANVAS.md` are updated with the Drawing Audio Emitter feature and constraints (`F-DSN-INSPECTOR-013`, updated `F-DSN-INSPECTOR-004-C-007`, updated `F-DSN-HIERARCHY-001-C-006`, and `F-DSN-CANVAS-009-C-015`).
- [x] **Hierarchy Tree Component Node:** Drawings with a bound `AudioEmitterModel` (`target_entity_id == drawing.id`) display an `Audio` child node (`item_id="<drawing_id>:audio"`, `component_type="audio"`) under the drawing in `SceneTreeView`, with a GuidePane-only visibility toggle (`F-DSN-HIERARCHY-003-C-003`).
- [x] **Dynamic Attach / Detach Component:** `DrawingInspector`'s `+ Add Component` menu includes an `Audio Emitter` action (disabled when an emitter is already attached). Adding or removing the component executes via atomic `QUndoCommand` (`AttachEntityComponentCommand` / `DetachEntityComponentCommand`), creating/removing the `AudioEmitterModel` in `scene.audio.emitters` with `target_entity_id=drawing_id`, and supports full undo/redo.
- [x] **Drawing Audio Emitter Inspector Section:** `DrawingInspector` displays a collapsible `DrawingAudioSection` card when an audio emitter is attached, allowing editing of `id`, `file` (via `AudioPreviewPicker`), `bus` (`AudioBus`), `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, and `enable_panning` with two-tier spinner dispatch (`LL-IMP-009`) and atomic `QUndoCommand` undo/redo (`UpdateDrawingAudioCommand`).
- [x] **Hierarchy-to-Inspector Focus:** Selecting `<drawing_id>:audio` in the Hierarchy Tree opens `DrawingInspector` and scrolls/focuses the Audio Emitter card.
- [x] **Delete Drawing Cleanup:** Deleting a drawing via `DeleteDrawingCommand` also removes any bound `AudioEmitterModel` entries (`target_entity_id == drawing_id`) from `scene.audio.emitters` and restores them cleanly on undo.
- [x] **GuidePane Attenuation Visualization:** When a drawing has an attached audio emitter and its `audio` guide toggle is enabled, `GuidePane` renders concentric non-interactive `min_distance` (inner) and `max_distance` (outer dashed) attenuation circles centered on the drawing's anchor position, updating live when emitter radii change.
- [x] **Passive Spec Drift Alignment (`DOC-SPC-002`):** Align the drifted `@pytest.mark.spec` hash for `F-DSN-INSPECTOR-006-C-001` in `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (`d7e8d` -> `1b1d8`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-HIERARCHY-001-C-006` | Constraint | Drawings in tree view display optional `Audio` component child node alongside Visual, Movement, Hotspot, Obstacle, Perspective | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-003-C-003` | Constraint | Drawing `Audio` component sub-node exposes GuidePane-only visibility toggle | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-007` | Constraint | `+ Add Component` / Remove controls support dynamic attach/detach of `audio` component on drawings | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-013-C-001` | Constraint | `DrawingInspector` mounts collapsible `DrawingAudioSection` card for bound `AudioEmitterModel` with undoable attach/detach | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-013-C-002` | Constraint | `DrawingAudioSection` edits emitter `id`, `file` (`AudioPreviewPicker`), `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, `enable_panning` with atomic undo | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-013-C-003` | Constraint | Selecting `<drawing_id>:audio` in Hierarchy Tree focuses and scrolls to the Audio Emitter section | [x] | [x] | [x] |
| `F-DSN-CANVAS-009-C-015` | Constraint | `GuidePane` renders concentric non-interactive `min_distance` and `max_distance` attenuation rings for drawings with an attached audio emitter | [x] | [x] | [x] |

- **Data Model Changes:**
  - **No `pacframework` model changes required.** `SceneModel.audio` (`SceneAudioConfig`) already defines `emitters: list[AudioEmitterModel]`, and `AudioEmitterModel` already supports `target_entity_id: str | None` (consumed by `GameplayAudioCoordinator` at runtime and already used in `demo_game/assets/data/scenes/room_wide_street.yaml`).
  - Scene Designer binds a drawing's `Audio` component directly to `scene.audio.emitters` where `emitter.target_entity_id == drawing.id` (single source of truth, zero schema duplication).
- **Interface & API Changes:**
  - `DocumentContext`:
    - `get_drawing_audio_emitter(self, *, drawing_id: str) -> AudioEmitterModel | None`
    - `get_drawing_audio_emitters(self) -> dict[str, AudioEmitterModel]` (helper for `TreeBuilder` / `SceneProjectionBuilder`).
  - `AttachEntityComponentCommand` & `DetachEntityComponentCommand` (`src/pacdesigner/commands/drawing_commands.py`):
    - Extend `component_type` handling to support `"audio"`.
    - Default attached `AudioEmitterModel`: `id=f"{drawing_id}_audio"` (uniquified if collision exists in `scene.audio.emitters`), `file=""`, `bus=AudioBus.SFX`, `target_entity_id=drawing_id`, `min_distance=100.0`, `max_distance=600.0`, `volume=1.0`, `loop=True`, `enable_panning=True`, `attenuation_model="smoothstep"`.
    - Initialize `scene.audio = SceneAudioConfig()` if `scene.audio is None` before appending.
  - `DeleteDrawingCommand` (`src/pacdesigner/commands/drawing_commands.py`):
    - Snapshot and remove bound `AudioEmitterModel` entries on `redo()`, restore them on `undo()`.
  - New `UpdateDrawingAudioCommand` (`src/pacdesigner/commands/drawing_audio_commands.py`):
    - Stores deep copies of `old_emitter` and `new_emitter` (or updates targeted emitter in `scene.audio.emitters`), emits `drawing_changed(drawing_id)` and `environment_changed` on `redo()`/`undo()`.
  - New `DrawingAudioSection(QWidget)` (`src/pacdesigner/inspector/drawing_audio_section.py`):
    - Collapsible/titled component card matching `DrawingPerspectiveSection` style, guarded with `shiboken6.isValid` (`LL-IMP-019`) and two-tier spinner dispatch (`valueChanged` preview + `editingFinished` `UpdateDrawingAudioCommand` commit per `LL-IMP-009`).
    - Reuses `AudioPreviewPicker` (`src/pacdesigner/dialogs/audio_preview_picker.py`, `scope_dir="assets/audio"`) for `file` selection (monkeypatched in headless tests per `LL-IMP-003`), displaying `(None)` when `file == ""` and offering `Browse...` + `Clear` buttons matching `AudioInspector`.
    - Enforces numeric validation bounds matching `AudioEmitterModel`: `min_distance` in `[0.0, 10000.0]`, `max_distance` in `[1.0, 10000.0]` (`gt=0.0`), clamping `max_distance >= min_distance` on commit so attenuation calculations remain valid.
    - Exposes a Remove button delegating to `DrawingInspector._on_remove_component(component_type="audio")`.
  - `DrawableElement` (`src/pacdesigner/canvaspane/elements/drawable_element.py`):
    - Accept optional `audio_emitter: AudioEmitterModel | None = None` and `audio_guide_visible: bool = True`.
    - Expose `set_audio_guide_visible(self, *, visible: bool) -> None` for independent per-component guide visibility toggling (`<drawing_id>:audio`).
    - Extract private `_draw_audio_emitter_guide(self, *, painter: QPainter, anchor: QPointF) -> None` (`CDE-PYT-021`) rendering inner (`min_distance`) and outer dashed (`max_distance`) circles on `GuidePane` when `self._audio_emitter is not None and self._audio_guide_visible`.
  - `SceneProjectionBuilder` (`src/pacdesigner/canvaspane/projection_builder.py`):
    - Pass resolved `audio_emitter` and `audio_guide_visible=context.get_item_visible(entity_id=f"{drawing_id}:audio", pane="guide")` when projecting `DrawableElement`.
    - Handle `entity_id.endswith(":audio")` in `_on_item_visibility_changed` by resolving parent `drawing_id` in `CanvasSceneModel` and calling `elem.set_audio_guide_visible(visible=visible)` without hiding the parent drawing's other guides.
- **Design Decisions & Patterns:**
  - **Single Source of Truth via `target_entity_id`:** Mirrors how `TreeBuilder` maps `scene.hotspots` with `target_entity_id` under Drawings, ensuring existing scenes (`room_wide_street.yaml` -> `bat_emitter` on `bat_patrol`) work out-of-the-box without schema migration.
  - **1-to-1 UI Cardinality:** UI binds at most 1 Audio Emitter component per drawing (`get_drawing_audio_emitter` returns the first emitter where `target_entity_id == drawing_id`; `+ Add Component -> Audio Emitter` is disabled when already attached).
  - **Explicit Out-of-Scope Boundary:** Static unattached scene emitters (`position: [x, y]`, `target_entity_id: None`, e.g., `stadium_cheering` in `room_wide_street.yaml`) are out of scope for this task (they belong to `Environment -> Audio`). Verified `AudioInspector._update_channel_model` deep-copies `scene.audio` and preserves `emitters`.
  - **Proactive Module Decomposition (`CDE-PYT-018`):** Inspector UI lives in dedicated `drawing_audio_section.py` and mutation command lives in dedicated `drawing_audio_commands.py` (mirroring `drawing_perspective_section.py` and `drawing_perspective_commands.py`), keeping `drawing_inspector.py` and `drawing_commands.py` comfortably in the <= 500 LOC green zone.
  - **PySide6 Safety (`CDE-QT6`, `LL-IMP-009`, `LL-IMP-014`, `LL-IMP-019`):** All Qt slots use keyword-only signatures with explicit lambda adapters; programmatic widget refreshes block signals and check `shiboken6.isValid`; all required C++ Qt methods (`drawEllipse`, `findData`, `findText`, `blockSignals`, `isValid`) are already whitelisted in `pyproject.toml`.
- **Declarative Overrides & Behavior Suppression:** None (pure authoring UI, no runtime gameplay suppression).
- **Target Files & Work Packages:**
  - [x] **WP1: DocumentContext & Reversible Audio Emitter Commands**
    - Source:
      - `src/pacdesigner/state/document_context.py`
      - `src/pacdesigner/commands/drawing_commands.py`
      - `src/pacdesigner/commands/drawing_audio_commands.py` [NEW]
      - `src/pacdesigner/commands/__init__.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/state/test_document_context.py`
      - `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py`
      - `tests/functional/unit/pacdesigner/commands/test_drawing_audio_commands.py` [NEW]
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Hierarchy Tree Integration & Drawing Audio Inspector Section**
    - Source:
      - `src/pacdesigner/hierarchy/tree_builder.py`
      - `src/pacdesigner/inspector/drawing_audio_section.py` [NEW]
      - `src/pacdesigner/inspector/drawing_inspector.py`
      - `src/pacdesigner/inspector/__init__.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py`
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_audio_section.py` [NEW]
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: GuidePane Attenuation Range Visualization & Per-Component Visibility**
    - Source:
      - `src/pacdesigner/canvaspane/elements/drawable_element.py`
      - `src/pacdesigner/canvaspane/projection/drawable_projection.py`
      - `src/pacdesigner/canvaspane/projection_builder.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
      - `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Compliance, Spec Sync & Full Quality Gate**
    - Tests:
      - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (align drifted `F-DSN-INSPECTOR-006-C-001` marker hash `d7e8d` -> `1b1d8`)
      - `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` (update `F-DSN-INSPECTOR-004-C-007` marker hash -> `b7d1a`)
      - `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` (update `F-DSN-HIERARCHY-001-C-006` marker hash -> `145ec`)
      - `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` (update `F-DSN-INSPECTOR-004-C-007` marker hash -> `b7d1a`)
    - Action: Mark implemented/tested constraints in `DSN-HIERARCHY.md`, `DSN-INSPECTOR.md`, `DSN-CANVAS.md` (`DEFINED -> IMPLEMENTED`, `tested: true`) with `@pytest.mark.spec(...)` traceability markers, run `poetry run python run_qa.py` (Full QA Gate), and perform independent read-only audit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/document_context.py` | Source | 405 | +25 | Keep (~430 LOC, green zone) |
  | `src/pacdesigner/commands/drawing_commands.py` | Source | 312 | +65 | Keep (~377 LOC, green zone; edit command split out) |
  | `src/pacdesigner/commands/drawing_audio_commands.py` | Source (NEW) | 0 | +85 | New cohesive module (~85 LOC, green zone) |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 313 | +25 | Keep (~338 LOC, green zone) |
  | `src/pacdesigner/inspector/drawing_audio_section.py` | Source (NEW) | 0 | +220 | New cohesive module (~220 LOC, green zone) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 377 | +45 | Keep (~422 LOC, green zone; UI card split out) |
  | `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 422 | +45 | Keep (~467 LOC, green zone; private helper extracted) |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 78 | +15 | Keep (~93 LOC, green zone) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 347 | +20 | Keep (~367 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 251 | +35 | Keep (~286 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/commands/test_drawing_commands.py` | Test | 141 | +70 | Keep (~211 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/commands/test_drawing_audio_commands.py` | Test (NEW) | 0 | +110 | New mirrored test module (~110 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py` | Test | 33 | +55 | Keep (~88 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_audio_section.py` | Test (NEW) | 0 | +180 | New mirrored test module (~180 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 140 | +65 | Keep (~205 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 284 | +60 | Keep (~344 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 229 | +35 | Keep (~264 LOC, green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test | 312 | +0 | Keep (312 LOC, green zone; 1-line hash sync) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 341 | +0 | Keep (341 LOC, green zone; 1-line hash sync) |
  | `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` | Test | 79 | +0 | Keep (79 LOC, green zone; 1-line hash sync) |
- **ADR Reference:** None (follows existing 3-pane canvas, `target_entity_id` binding, and component card architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: DocumentContext & Reversible Audio Emitter Commands**
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
  - [MODIFY] [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py)
  - [NEW] [drawing_audio_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_audio_commands.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py)
- [x] **WP2: Hierarchy Tree & Drawing Audio Inspector Section**
  - [MODIFY] [tree_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py)
  - [NEW] [drawing_audio_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_audio_section.py)
  - [MODIFY] [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)
- [x] **WP3: GuidePane Attenuation Rings & Per-Component Visibility**
  - [MODIFY] [drawable_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py)
  - [MODIFY] [drawable_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/drawable_projection.py)
  - [MODIFY] [projection_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 Unit Tests**
  - [MODIFY] [test_document_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_document_context.py)
  - [MODIFY] [test_drawing_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_commands.py)
  - [NEW] [test_drawing_audio_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_drawing_audio_commands.py)
- [x] **WP2 Unit Tests**
  - [MODIFY] [test_tree_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py)
  - [NEW] [test_drawing_audio_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_audio_section.py)
  - [MODIFY] [test_drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py)
- [x] **WP3 Unit Tests**
  - [MODIFY] [test_drawable_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py)
  - [MODIFY] [test_drawable_projection.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py)

### 3. Execution Log / Notes
- **WP1 Complete:** Added `get_drawing_audio_emitter` / `get_drawing_audio_emitters` on `DocumentContext`, extended `AttachEntityComponentCommand` / `DetachEntityComponentCommand` / `DeleteDrawingCommand` for `"audio"`, created `UpdateDrawingAudioCommand`, and added unit tests (14/14 passing). Note: `AudioEmitterModel.min_distance` and `max_distance` are `int` (virtual pixels), so WP2 `DrawingAudioSection` uses `QSpinBox` for distances.
- **WP2 Complete:** Added `Audio` child node (`<drawing_id>:audio`, `component_type="audio"`) to `TreeBuilder`, created `DrawingAudioSection` with two-tier spinner dispatch + `AudioPreviewPicker` + `shiboken6.isValid` guards, integrated into `DrawingInspector` (`+ Add Component -> Audio Emitter`, focus section `"audio"`), extracted `_refresh_obstacle_section` to keep `DrawingInspector.refresh` under 50 statements, and added mirrored unit tests.
- **WP3 Complete:** Added `audio_emitter` / `audio_guide_visible` + `_draw_audio_emitter_guide` concentric rings to `DrawableElement`, wired initial emitter & visibility in `create_drawable_element`, routed `<drawing_id>:audio` guide visibility toggles in `SceneProjectionBuilder._on_item_visibility_changed`, and added unit tests.
- **Independent Read-Only Subagent Audit (4e0bfdfc):** Caught critical reentrancy defect in `DrawingAudioSection._preview_spinner_change` where emitting `drawing_changed` triggered `InspectorPanel` -> `DrawingAudioSection.refresh()` and overwrote `_committed_snapshot` before Tier-2 `editingFinished` commit, plus test gaps for `ensureWidgetVisible` scroll focus, `id`/volume controls, and GuidePane pen styles. Resolved via `self._is_previewing` reentrancy guard in `DrawingAudioSection` and strengthened unit tests (hosted in `InspectorPanel`).
- **WP4 Complete:** Synced spec statuses (`DEFINED -> IMPLEMENTED`, `tested: true`) in `DSN-INSPECTOR.md` and `DSN-CANVAS.md`, updated affected test marker hashes (`test_scene_tree_model.py`, `test_inspector_lifecycle_e2e.py`; `test_coordinate_list_widget.py` already aligned on `1b1d8`), regenerated spec overviews, and verified full `run_qa.py` gate.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `pacdesigner` unit tests + full `run_qa.py` suite -> `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (61.19s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.27s)
  [PASS]  Ruff Lint Check (Framework) (0.27s)
  [PASS]  Pyright Type Check (Framework) (31.89s)
  [PASS]  ASE Static Compliance Check (23.57s)
  [PASS]  Pytest Functional (Framework) (53.84s)
  [PASS]  Pytest E2E (Scene Designer) (4.75s)
  [PASS]  Pytest Tools (25.91s)
  [PASS]  Pytest Repository Scripts (11.57s)
  [PASS]  Pytest Agent Skills (39.10s)
  [PASS]  Ruff Format Check (Demo Game) (0.22s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.23s)
  [PASS]  Pytest Functional (Demo Game) (14.40s)
  [PASS]  Pytest Compliance (Demo Game) (9.86s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 87 agent steps
- **Phases (Tools & Turns):** Prep: 142 tools (6 user turns) | Impl: 131 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 16 calls (before first code edit) | Prep Orient: 142 calls
- **Total Tool Invocations:** 273
- **Top Tools:** `edit_file`: 89 (32.6%), `call_mcp_tool`: 63 (23.1%), `read_file`: 50 (18.3%), `run_command`: 33 (12.1%), `update_steps`: 19 (7.0%)
- **Code Churn:** +1507 / -720 lines (Net: +787, Total: 2227 across 25 files)
- **Read-to-Write Ratio:** 1.20 | **AST-to-View Ratio:** 1.26 | **Targeted Inspection Ratio:** 1.28

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (16 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (12 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (13 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (50 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **`LL-IMP-009` (Recurrence — Two-Tier Spinner Reentrancy in `InspectorPanel`):** When a Tier-1 spinner preview (`valueChanged`) mutates model state and emits `drawing_changed` so the canvas redraws live, `InspectorPanel` invokes `refresh()` on the active inspector section. Without a `self._is_previewing` reentrancy guard in `refresh()`, the pre-edit `_committed_snapshot` gets overwritten with the preview value and Tier-2 `editingFinished` silently skips pushing `QUndoCommand`. Always guard `refresh()` during Tier-1 preview and include a unit test hosted inside `InspectorPanel`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-277-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

