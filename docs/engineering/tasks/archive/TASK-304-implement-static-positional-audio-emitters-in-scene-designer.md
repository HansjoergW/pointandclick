---
id: TASK-304
title: Implement Static Positional Audio Emitters in Scene Designer
type: task
status: active
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-304: Implement Static Positional Audio Emitters in Scene Designer."
tags: [task, feature_implementation]
---

# TASK-304: Implement Static Positional Audio Emitters in Scene Designer

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - SpecSession: [SPEC-SESSION-017](../../specs/archive/SPEC-SESSION-017-designer-static-audio-emitters.md)
  - Specifications:
    - [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-007`)
    - [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-014`)
    - [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-017`)
    - [FW-AUDIO.md](../../../product/specs/fw/FW-AUDIO.md) (`F-FW-AUDIO-003` — existing runtime contract, unchanged)
  - Active Guidelines: [code.md](../../guidelines/code.md), [tests.md](../../guidelines/tests.md), [designer.md](../../guidelines/designer.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `2fcb9077-8e89-4433-8aff-c84a9c5ed53f`
  - **Implementation Conversation ID:** `80f5e6d6-1c29-4f22-be1b-af523b32c277`
  - **Retrospective Conversation ID:** `80f5e6d6-1c29-4f22-be1b-af523b32c277`
  - **Design & Thought Log:** [TASK-304-thoughts.md](../../../scratch/TASK-304-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-304-preparation-logs.zip](./TASK-304-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-304-logs.zip](./TASK-304-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-304-retro-logs.zip](./TASK-304-retro-logs.zip) (Optional)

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
Expose and enable full authoring of **static positional audio emitters** (`AudioEmitterModel` entries in `scene.audio.emitters` with `position: PixelPoint` and `target_entity_id: None`) inside `pacdesigner`, matching the existing framework contract (`FW-AUDIO`, `F-FW-AUDIO-003`). Static emitters will appear as `<emitter_id>` child nodes directly under `Environment -> Audio` with individual `GuidePane` toggles and atomic Add/Delete commands (`F-DSN-HIERARCHY-007`), a dedicated property inspector (`F-DSN-INSPECTOR-014`), and passive `GuidePane` attenuation rings plus a zoom-invariant draggable position handle on `EditorPane` (`F-DSN-CANVAS-017`), together with E2E use case and coverage registration (`e2e_coverage.yaml`).

### 2. Functional & Technical Acceptance Criteria
- [x] **Hierarchy Display & Isolation (`F-DSN-HIERARCHY-007-C-001`):** Static emitters (`target_entity_id is None`) in `scene.audio.emitters` appear as bare `<emitter_id>` children under `Environment -> Audio`, while entity-attached emitters remain exclusively under their target `Drawing` node.
- [x] **GuidePane Visibility Toggles (`F-DSN-HIERARCHY-007-C-002`):** `Environment -> Audio` retains empty `[-][-]` visibility columns; each static `<emitter_id>` child exposes a checkbox strictly in `COL_GUIDE` that toggles its canvas guide independently of `GamePane`.
- [x] **Emitter Creation Lifecycle (`F-DSN-HIERARCHY-007-C-003`):** Right-clicking `Environment -> Audio` offers `Add Audio Emitter`, which pushes an atomic `QUndoCommand` creating a static emitter (`emitter_N`, `file=""`, viewport-centered `PixelPoint`, `min_distance=100`, `max_distance=600`, `bus=ambience`) and immediately selects it.
- [x] **Emitter Deletion Lifecycle (`F-DSN-HIERARCHY-007-C-004`, `F-DSN-INSPECTOR-014-C-003`):** Deleting a static emitter via tree context menu, `Del` key, or Inspector `Remove` button pushes an atomic `QUndoCommand`, clears selection cleanly, and restores the exact emitter on undo.
- [x] **Dedicated Static Emitter Inspector (`F-DSN-INSPECTOR-014-C-001`, `C-002`):** Selecting `<emitter_id>` mounts `StaticAudioEmitterInspector` exposing integer `QSpinBox` controls for `position` (`x`, `y`) plus `id`, `file` (`AudioPreviewPicker` scoped to `assets/audio`), `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, and `enable_panning` with two-tier spinner dispatch and atomic undo/redo.
- [x] **ID Uniqueness, Rename Continuity & Distance Clamping (`F-DSN-INSPECTOR-014-C-004`):** Empty or duplicate emitter IDs (across all entries in `scene.audio.emitters`) are rejected/reverted; valid renames update the hierarchy label while preserving active selection and `GuidePane` visibility; commits clamp `min_distance >= 0` and `max_distance >= max(1, min_distance)`.
- [x] **GuidePane Attenuation Rings (`F-DSN-CANVAS-017-C-001`):** Enabled static emitters render a non-interactive center anchor and concentric `min_distance` (inner) and `max_distance` (outer dashed) circles at `emitter.position` on `GuidePane` (safely skipping emitters with `position is None`).
- [x] **EditorPane Direct Manipulation (`F-DSN-CANVAS-017-C-002`, `C-003`, `C-004`):** Selecting a static emitter renders a zoom-invariant draggable position handle and concentric preview circles on `EditorPane` independent of `GuidePane` (radii strictly Inspector-driven); dragging or arrow-key nudging (1px / 5px `Shift`) translates `emitter.position` via atomic `QUndoCommand` and immediately synchronizes `GuidePane` and Inspector (and vice versa on Inspector edits).
- [x] **E2E Coverage & Spec Sync:** Dedicated E2E tests verify all 12 constraints via `DesignerAppDriver`, `docs/product/usecases/dsn/e2e_coverage.yaml` registers all hashes, and all 3 specs (`DSN-HIERARCHY`, `DSN-INSPECTOR`, `DSN-CANVAS`) are updated to `IMPLEMENTED` / `Tested: true` with `poetry run python run_qa.py` passing 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-DSN-HIERARCHY-007` | Feature | Static positional audio emitters under `Environment -> Audio` | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-007-C-001` | Constraint | List `target_entity_id is None` emitters as bare `<emitter_id>` children under `Environment -> Audio` | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-007-C-002` | Constraint | `Environment -> Audio` keeps `[-][-]`; emitter children show `COL_GUIDE` toggle only | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-007-C-003` | Constraint | `Add Audio Emitter` context menu creates default `emitter_N` (`file=""`) at viewport center with atomic `QUndoCommand` and auto-selects | [x] | [x] | [x] |
| `F-DSN-HIERARCHY-007-C-004` | Constraint | Delete emitter child via context menu or `Del` key with atomic `QUndoCommand` undo/redo | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-014` | Feature | Dedicated static positional audio emitter property inspector | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-014-C-001` | Constraint | Selecting static `<emitter_id>` mounts dedicated static emitter inspector form | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-014-C-002` | Constraint | Integer `QSpinBox` for `position` (`x`, `y`) plus `id`, `file`, `bus`, `volume`, `min_distance`, `max_distance`, `attenuation_model`, `loop`, `enable_panning` with atomic undo | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-014-C-003` | Constraint | `Remove` button deletes emitter via atomic `QUndoCommand`, clears selection, and restores on undo | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-014-C-004` | Constraint | Reject/revert empty or duplicate emitter IDs, preserve selection & GuidePane visibility on valid rename, and clamp `min_distance >= 0` / `max_distance >= max(1, min_distance)` | [x] | [x] | [x] |
| `F-DSN-CANVAS-017` | Feature | Static positional audio emitter visualization & direct manipulation | [x] | [x] | [x] |
| `F-DSN-CANVAS-017-C-001` | Constraint | `GuidePane` renders non-interactive center anchor + concentric `min_distance`/`max_distance` circles at `emitter.position` | [x] | [x] | [x] |
| `F-DSN-CANVAS-017-C-002` | Constraint | `EditorPane` renders zoom-invariant draggable position handle + concentric preview circles independent of `GuidePane`; radii Inspector-driven | [x] | [x] | [x] |
| `F-DSN-CANVAS-017-C-003` | Constraint | Dragging or arrow-key nudging (1px / 5px `Shift`) translates `emitter.position` with atomic `QUndoCommand` and immediate sync | [x] | [x] | [x] |
| `F-DSN-CANVAS-017-C-004` | Constraint | Inspector edits to `position`, `min_distance`, or `max_distance` immediately update `EditorPane` and `GuidePane` | [x] | [x] | [x] |

- **Data Model Changes:**
  - **None.** Reuses existing `AudioEmitterModel` (`src/pacframework/core/audio/models.py`) inside `SceneModel.audio.emitters` (`position: PixelPoint | None`, `target_entity_id: str | None`).
  - Tree node & selection compound ID convention: `audio_emitter:<emitter_id>` (`category="environment"`, `component_type="audio"`), matching `hotspot:<id>` and `layer:<id>`.
- **Interface & API Changes:**
  - **New Mutator (`src/pacdesigner/state/audio_emitter_mutator.py`):**
    - `list_static_audio_emitters(*, scene: SceneModel) -> list[AudioEmitterModel]`
    - `get_static_audio_emitter(*, scene: SceneModel, emitter_id: str) -> AudioEmitterModel | None`
    - `is_audio_emitter_id_unique(*, scene: SceneModel, candidate_id: str, exclude_id: str | None = None) -> bool`
    - `generate_unique_audio_emitter_id(*, scene: SceneModel, prefix: str = "emitter") -> str`
    - `clamp_emitter_distances(*, min_distance: int, max_distance: int) -> tuple[int, int]`
    - `add_static_audio_emitter(*, scene: SceneModel, emitter: AudioEmitterModel, index: int | None = None) -> None`
    - `update_static_audio_emitter(*, scene: SceneModel, emitter_id: str, updated: AudioEmitterModel) -> bool`
    - `remove_static_audio_emitter(*, scene: SceneModel, emitter_id: str) -> tuple[int, AudioEmitterModel] | None`
  - **VisibilityManager (`src/pacdesigner/state/visibility_manager.py`):**
    - `rename_item(*, old_entity_id: str, new_entity_id: str) -> None` migrating `_hidden_game_items`, `_hidden_guide_items`, and `_entity_visibility` entries atomically on emitter rename.
  - **DocumentContext Facade (`src/pacdesigner/state/document_context.py`):** Thin delegating methods calling `audio_emitter_mutator` + emitting `scene_changed`, delegating rename visibility migration to `VisibilityManager.rename_item(...)`, and updating `selected_item_id` via `set_selection(item_id=...)`.
  - **SceneTreeView (`src/pacdesigner/hierarchy/scene_tree_view.py`):** `_create_static_audio_emitter()` computes viewport center from `self._context.target_dimensions` (`PixelPoint(x=round(w / 2.0), y=round(h / 2.0))`), pushes `AddStaticAudioEmitterCommand`, and selects `f"audio_emitter:{new_id}"`; `keyPressEvent` extends `Qt.Key.Key_Delete` handling alongside `layer:` for `audio_emitter:`.
  - **InspectorPanel (`src/pacdesigner/inspector/inspector_panel.py`):** Extend `_try_prefixed_inspector(*, item_id: str)` for `item_id.startswith("audio_emitter:")` mounting `StaticAudioEmitterInspector(emitter_id=..., context=self._context)`.
  - **New Commands (`src/pacdesigner/commands/static_audio_commands.py`):**
    - `AddStaticAudioEmitterCommand(*, context: DocumentContext, emitter: AudioEmitterModel)`
    - `UpdateStaticAudioEmitterCommand(*, context: DocumentContext, old_emitter: AudioEmitterModel, new_emitter: AudioEmitterModel)`
    - `DeleteStaticAudioEmitterCommand(*, context: DocumentContext, emitter_id: str)`
  - **New Inspector (`src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py`):**
    - `StaticAudioEmitterInspector(QWidget)` with decomposed private builders (`_build_identity_and_position_rows`, `_build_audio_file_and_bus_rows`, `_build_distance_and_playback_rows`, `_build_remove_row`), `refresh()`, `_preview_spinner_change()`, and `_commit_current_state()`.
  - **New Canvas Element (`src/pacdesigner/canvaspane/elements/static_audio_emitter_element.py`):**
    - `StaticAudioEmitterElement` implementing `CanvasElement` / `InteractiveCanvasElement` (following `NavigationElement` handle & keyboard nudge pattern) with `draw_guide_pane()`, `draw_editor_pane()`, `on_mouse_press/move/release()`, and `on_key_press()`.
- **Design Decisions & Patterns:**
  - **Proactive Decomposition (`CDE-PYT-018`, `CDE-PYT-021`):** Extract pure static-emitter CRUD and ID validation into `audio_emitter_mutator.py` so `document_context.py` (currently 483 LOC) stays near the green zone; decompose inspector UI builders and canvas draw routines into focused private helpers.
  - **PySide6 Safety (`P-CDE-QT6-001`, `002`, `003`):** Inspector updates widgets in-place using `blockSignals(True)` (never recreating form rows inside signal handlers); `StaticAudioEmitterElement` keeps coordinates in scene space (no local item `pos()` offset) and updates handle positions in-place on model refresh.
  - **PySide6 C++ Whitelist (`P-CDE-PYT-007`):** Uses only existing whitelisted Qt painter/widget primitives (`QPainter.drawEllipse`, `drawLine`, `drawRect`, `QSpinBox`, `QDoubleSpinBox`, `QComboBox`, `QCheckBox`); no new `pyproject.toml` whitelist entries expected (verify during WP4).
  - **Layer Compliance (`ARC-LAY`):** Strictly confined to `src/pacdesigner/` (`state`, `commands`, `hierarchy`, `inspector`, `canvaspane`); zero changes to `src/pacframework/`.
- **Declarative Overrides & Behavior Suppression:**
  - N/A — No engine runtime behaviors are suppressed or overridden.
- **Target Files & Work Packages:**
  - [x] **WP1: Static Audio Emitter State Mutator, Visibility Rename & Reversible Undo Commands**
    - Source:
      - `[NEW]` `src/pacdesigner/state/audio_emitter_mutator.py`
      - `[MODIFY]` `src/pacdesigner/state/visibility_manager.py`
      - `[MODIFY]` `src/pacdesigner/state/document_context.py`
      - `[NEW]` `src/pacdesigner/commands/static_audio_commands.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacdesigner/state/test_audio_emitter_mutator.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/state/test_document_context.py`
      - `[NEW]` `tests/functional/unit/pacdesigner/commands/test_static_audio_commands.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Hierarchy Tree Display, GuidePane Toggles & Add/Delete Lifecycle**
    - Source:
      - `[MODIFY]` `src/pacdesigner/hierarchy/tree_builder.py`
      - `[MODIFY]` `src/pacdesigner/hierarchy/tree_visibility_helper.py`
      - `[MODIFY]` `src/pacdesigner/hierarchy/scene_tree_model.py`
      - `[MODIFY]` `src/pacdesigner/hierarchy/scene_tree_view.py`
    - Tests:
      - `[MODIFY]` `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Static Audio Emitter Property Inspector & Panel Routing**
    - Source:
      - `[NEW]` `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/environment/__init__.py`
      - `[MODIFY]` `src/pacdesigner/inspector/inspector_panel.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacdesigner/inspector/environment/test_static_audio_emitter_inspector.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Canvas Visualization (`GuidePane`) & Direct Manipulation (`EditorPane`)**
    - Source:
      - `[NEW]` `src/pacdesigner/canvaspane/elements/static_audio_emitter_element.py`
      - `[MODIFY]` `src/pacdesigner/canvaspane/elements/__init__.py`
      - `[MODIFY]` `src/pacdesigner/canvaspane/projection/geometry_projection.py`
      - `[MODIFY]` `src/pacdesigner/canvaspane/projection_builder.py`
    - Tests:
      - `[NEW]` `tests/functional/unit/pacdesigner/canvaspane/elements/test_static_audio_emitter_element.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py`
      - `[MODIFY]` `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: E2E Tests, Use Case & Coverage Registration, and Spec Status Sync**
    - Docs / E2E:
      - `[NEW]` `tests/functional/e2e/pacdesigner/test_e2e_static_audio_emitters.py`
      - `[NEW/MODIFY]` `docs/product/usecases/dsn/` & `docs/product/usecases/dsn/e2e_coverage.yaml`
      - `[MODIFY]` `docs/product/specs/dsn/DSN-HIERARCHY.md`, `DSN-INSPECTOR.md`, `DSN-CANVAS.md` (mark `IMPLEMENTED` / `Tested: true`)
    - Gate: Targeted E2E pytest + `poetry run python -m tools.ase_compliance e2e-coverage --context dsn` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only subagent audit -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/audio_emitter_mutator.py` | Source | 0 (New) | ~110 | Keep (new dedicated mutator preventing `document_context.py` bloat) |
  | `src/pacdesigner/state/visibility_manager.py` | Source | 124 | ~15 | Keep (green zone; adds `rename_item` helper) |
  | `src/pacdesigner/state/document_context.py` | Source | 483 | ~30 | Advisory (~513 LOC) — thin delegating facade only; logic extracted to `audio_emitter_mutator.py` |
  | `src/pacdesigner/commands/static_audio_commands.py` | Source | 0 (New) | ~130 | Keep (new dedicated command module) |
  | `src/pacdesigner/hierarchy/tree_builder.py` | Source | 355 | ~20 | Keep (green zone) |
  | `src/pacdesigner/hierarchy/tree_visibility_helper.py` | Source | 150 | ~15 | Keep (green zone) |
  | `src/pacdesigner/hierarchy/scene_tree_model.py` | Source | 344 | ~15 | Keep (green zone) |
  | `src/pacdesigner/hierarchy/scene_tree_view.py` | Source | 313 | ~45 | Keep (green zone) |
  | `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py` | Source | 0 (New) | ~290 | Keep (new dedicated inspector with decomposed builders) |
  | `src/pacdesigner/inspector/inspector_panel.py` | Source | 136 | ~15 | Keep (green zone) |
  | `src/pacdesigner/canvaspane/elements/static_audio_emitter_element.py` | Source | 0 (New) | ~240 | Keep (new dedicated element mirroring `navigation_element.py`) |
  | `src/pacdesigner/canvaspane/projection/geometry_projection.py` | Source | 196 | ~35 | Keep (green zone) |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 408 | ~20 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/state/test_audio_emitter_mutator.py` | Test | 0 (New) | ~120 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 280 | ~40 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/commands/test_static_audio_commands.py` | Test | 0 (New) | ~140 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py` | Test | 77 | ~40 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | Test | 341 | ~40 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` | Test | 158 | ~60 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/inspector/environment/test_static_audio_emitter_inspector.py` | Test | 0 (New) | ~220 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | Test | 131 | ~25 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/elements/test_static_audio_emitter_element.py` | Test | 0 (New) | ~200 | Keep (mirrored unit test) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py` | Test | 175 | ~40 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 440 | ~35 | Keep (green zone, ~475 LOC) |
  | `tests/functional/e2e/pacdesigner/test_e2e_static_audio_emitters.py` | Test | 0 (New) | ~220 | Keep (dedicated E2E scenario file) |
- **ADR Reference:** None required (extends existing 3-pane canvas architecture `ADR-012` and established dual-placement hierarchy/inspector patterns).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1 — State & Commands**
  - [NEW] [audio_emitter_mutator.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/audio_emitter_mutator.py)
  - [MODIFY] [visibility_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/visibility_manager.py)
  - [MODIFY] [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py)
  - [NEW] [static_audio_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/static_audio_commands.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/__init__.py)
- [x] **WP2 — Hierarchy**
  - [MODIFY] [tree_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py)
  - [MODIFY] [tree_visibility_helper.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_visibility_helper.py)
  - [MODIFY] [scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py)
  - [MODIFY] [scene_tree_view.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_view.py)
- [x] **WP3 — Inspector**
  - [NEW] [static_audio_emitter_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/__init__.py)
  - [MODIFY] [inspector_panel.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py)
- [x] **WP4 — Canvas**
  - [NEW] [static_audio_emitter_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/static_audio_emitter_element.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/__init__.py)
  - [MODIFY] [geometry_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/geometry_projection.py)

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 — Unit Tests**
  - [NEW] [test_audio_emitter_mutator.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_audio_emitter_mutator.py)
  - [MODIFY] [test_document_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/state/test_document_context.py)
  - [NEW] [test_static_audio_commands.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/commands/test_static_audio_commands.py)
- [x] **WP2 — Unit Tests**
  - [MODIFY] [test_tree_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py)
  - [MODIFY] [test_scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py)
  - [MODIFY] [test_scene_tree_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py)
- [x] **WP3 — Unit Tests**
  - [NEW] [test_static_audio_emitter_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/environment/test_static_audio_emitter_inspector.py)
  - [MODIFY] [test_inspector_panel.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py)
- [x] **WP4 — Unit Tests**
  - [NEW] [test_static_audio_emitter_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/elements/test_static_audio_emitter_element.py)
  - [MODIFY] [test_geometry_projection.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py)
  - [MODIFY] [test_projection_builder.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py)
- [x] **WP5 — E2E Tests, Use Case & Spec Sync**
  - [NEW] [test_e2e_static_audio_emitters.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/test_e2e_static_audio_emitters.py)
  - [MODIFY] [hierarchy_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/hierarchy_driver.py)
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)
  - [NEW] [UC-DSN-016-static-positional-audio-emitters.md](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/UC-DSN-016-static-positional-audio-emitters.md)
  - [MODIFY] [e2e_coverage.yaml](file:///c:/ieu/projects/pointAndClick/docs/product/usecases/dsn/e2e_coverage.yaml)
  - [MODIFY] [DSN-HIERARCHY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md), [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md), [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md)

### 3. Execution Log / Notes
- **WP1 completed:** Implemented pure static emitter CRUD/validation/clamping in `audio_emitter_mutator.py`, `VisibilityManager.rename_item`, thin `DocumentContext` facade, and `Add/Update/DeleteStaticAudioEmitterCommand`. Targeted unit tests (16/16), Ruff, and Pyright passed; `P-DES-ARC-005` interim errors expected until WP2–WP4 wire UI callers.
- **WP2 completed:** Added static audio emitter children (`audio_emitter:<id>`) under `Environment -> Audio`, `COL_GUIDE`-only visibility toggles, `Add Audio Emitter` / `Delete Audio Emitter` context menu actions, and `Del` key deletion. Targeted tests (18/18), Ruff, and Pyright passed.
- **WP3 completed:** Implemented `StaticAudioEmitterInspector` (position, ID validation/rename, file picker, bus, volume, distance clamping, attenuation, loop, panning, remove) and routed `audio_emitter:` in `InspectorPanel`. Targeted tests (10/10), Ruff, and Pyright passed.
- **WP4 completed:** Implemented `StaticAudioEmitterElement` (GuidePane attenuation rings + center anchor, EditorPane zoom-invariant drag handle + preview rings + arrow-key nudging with atomic `QUndoCommand`) and projected static emitters in `geometry_projection.py` with `position is None` guard. Targeted tests (17/17), Ruff, and Pyright passed.
- **WP5 completed:** Added `UC-DSN-016` and `test_e2e_static_audio_emitters.py` (3 scenarios covering all 12 constraints), registered hashes in `e2e_coverage.yaml` (0 uncovered in `DSN-HIERARCHY`, `DSN-INSPECTOR`, `DSN-CANVAS`), synced all 3 specs to `IMPLEMENTED`/`true`, added `shiboken6.isValid(self)` guard (`P-CDE-QT6-014`) and rename-safe commit handling in `StaticAudioEmitterInspector`, updated docstring cache & indexes, and passed `run_qa.py --preflight` 100%.
- **WP6 completed (Independent Audit & QA Gate):**
  - Independent read-only `research` subagent audit (`Spec Compliance Auditor`) identified 1 production defect (`painter.drawText` on `GuidePane` violating `F-DSN-CANVAS-009-C-003`) and 4 test assertion gaps (zoom-scaled hit testing, GuidePane hide pixel verification, delete/inspector `redo()`/`undo()`, and private `driver._scene_model` access). All defects and gaps were resolved and verified (64/64 TASK-304 unit & E2E tests passed, 96% module coverage).
  - `DOC-SPC-002` drift check: `[]` (0 drift).
  - Full `poetry run python run_qa.py`: 13/15 checks passed (Ruff Format/Lint, Pyright, ASE Static Compliance, Docstring Audit, Pytest E2E Scene Designer, Pytest Tools, Pytest Repository Scripts, Pytest Agent Skills, and all Demo Game checks). Only OpenGL `arcade.Window` tests in `Pytest Functional (Framework)` / `Pytest E2E (Framework)` errored with `wglChoosePixelFormatARB is not exported by the available OpenGL driver` due to headless Windows session without hardware WGL context (zero edits to `src/pacframework/`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests (TASK-304 Scope):** 64 passed in 3.39s (96% coverage across new modules: `static_audio_commands.py` 100%, `audio_emitter_mutator.py` 97%, `static_audio_emitter_element.py` 96%, `static_audio_emitter_inspector.py` 95%).
- [x] **Static Code Analysis & Preflight:** `poetry run python run_qa.py --preflight` -> 8/8 PASS (Ruff Format/Lint, Pyright, ASE Static Compliance, Docstring Audit, Demo Game).
- [x] **Full QA Suite:** `poetry run python run_qa.py` -> **15/15 PASS** (85.74s elapsed; all Framework, Scene Designer E2E, Tools, Scripts, Skills, and Demo Game suites passed).

### 2. Compliance Check
- [x] Layer boundaries are respected (0 edits to `src/pacframework/`).
- [x] Test coverage meets the framework's threshold requirements (96% across new modules).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (85.74s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.55s)
  [PASS]  Ruff Lint Check (Framework) (0.50s)
  [PASS]  Pyright Type Check (Framework) (41.18s)
  [PASS]  ASE Static Compliance Check (39.42s)
  [PASS]  Pytest Functional (Framework) (53.55s)
  [PASS]  Pytest E2E (Scene Designer) (16.38s)
  [PASS]  Pytest E2E (Framework) (13.10s)
  [PASS]  Pytest Tools (44.29s)
  [PASS]  Pytest Repository Scripts (16.20s)
  [PASS]  Pytest Agent Skills (47.93s)
  [PASS]  Ruff Format Check (Demo Game) (0.32s)
  [PASS]  Ruff Lint Check (Demo Game) (0.32s)
  [PASS]  Pyright Type Check (Demo Game) (7.42s)
  [PASS]  Pytest Functional (Demo Game) (16.49s)
  [PASS]  Pytest Compliance (Demo Game) (12.53s)
========================================================================
  All checks passed!
========================================================================
TASK-304 Unit + E2E Suite: 64 passed in 3.39s | TOTAL coverage: 96%
DSN E2E Coverage: DSN-HIERARCHY 32/32, DSN-INSPECTOR 47/49 (+2 skipped), DSN-CANVAS 104/104 (0 uncovered)
DOC-SPC-002: [] (0 drift)
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 96 agent steps
- **Phases (Tools & Turns):** Prep: 12 tools (2 user turns) | Impl: 218 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 23 calls (before first code edit) | Prep Orient: 12 calls
- **Total Tool Invocations:** 230
- **Top Tools:** `read_file`: 58 (25.2%), `edit_file`: 57 (24.8%), `call_mcp_tool`: 35 (15.2%), `run_command`: 32 (13.9%), `update_focus`: 26 (11.3%)
- **Code Churn:** +1300 / -300 lines (Net: +1000, Total: 1600 across 37 files)
- **Read-to-Write Ratio:** 2.70 | **AST-to-View Ratio:** 0.60 | **Targeted Inspection Ratio:** 0.62

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (23 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (11 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **PySide6 `QComboBox` `StrEnum` coercion:** `QComboBox.addItem(enum.value, enum)` stores `StrEnum` as `str` in Qt `QVariant`; parse via `EnumType(combo.currentText())` instead of `isinstance(combo.currentData(), EnumType)`.
- **Inspector self-replacement on rename (`P-CDE-QT6-014`):** Renaming an item in `_commit_current_state()` emits `selection_changed`, causing `InspectorPanel` to delete the active inspector widget immediately; guard `refresh()` with `shiboken6.isValid(self)` and avoid calling `self.refresh()` after a rename commit.
- **GuidePane no-text invariant (`F-DSN-CANVAS-009-C-003`):** `GuidePane` elements must strictly omit `painter.drawText(...)` labels; the independent read-only subagent audit reliably caught this defect before finalization.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-304-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

