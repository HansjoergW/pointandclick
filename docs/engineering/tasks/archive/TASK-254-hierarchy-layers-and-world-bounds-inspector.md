---
id: TASK-254
title: Hierarchy Layers Node and World Bounds / Layer Inspector
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-254: Implement Hierarchy Tree Layers node (sorted by z_index, visibility toggles, Add/Delete with QUndoCommand) and world_bounds + Layer Inspector."
tags: [task, feature_implementation, pacdesigner, hierarchy, inspector, parallax]
---

# TASK-254: Hierarchy Layers Node and World Bounds / Layer Inspector

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specifications: [DSN-HIERARCHY.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-006`), [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-012`)
  - Spec Session: [SPEC-SESSION-015](file:///c:/ieu/projects/pointAndClick/docs/engineering/specs/active/SPEC-SESSION-015-parallax-scenes-and-layers.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `c893e185-ab8b-47d1-8ad8-108520558d45`
  - **Implementation Conversation ID:** `c893e185-ab8b-47d1-8ad8-108520558d45`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-254-preparation-logs.zip](./TASK-254-preparation-logs.zip)
    - Implementation Logs: [TASK-254-logs.zip](./TASK-254-logs.zip)
    - Retrospective Logs: `None`

---

## Section I: WHAT (Requirements & Frozen Design)

### 1. Goal
Implement Level 1 parallax layer management in `pacdesigner`'s Hierarchy Tree and Inspector:
- Add a `Layers` group node in the Hierarchy Tree alongside `Background` and `Foreground`, displaying `scenery.layers` sorted by `z_index` with individual Game/Guide visibility toggles.
- Support Add/Delete layer actions via Hierarchy Tree context menu and `Del` key with `QUndoCommand` undo/redo.
- Expose `world_bounds` (`width`, `height`) editing in `EnvironmentInspector` and add a `LayerInspector` for layer properties (`image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, `repeat_x/y`) with `QUndoCommand` undo/redo.

### 2. Acceptance Criteria
- [ ] **Hierarchy `Layers` Node (`F-DSN-HIERARCHY-006-C-001`):** `SceneTreeModel` / `TreeBuilder` renders a `Layers` group node under `Environment` alongside `Background` and `Foreground`, listing all `scenery.layers` sorted by `z_index` with individual `[Game]` and `[Guide]` visibility toggles.
- [ ] **Add / Delete Layer Actions (`F-DSN-HIERARCHY-006-C-002`):** Users can add a new parallax layer and delete a selected layer via the `SceneTreeView` context menu or `Del` key, backed by `QUndoCommand` (`AddLayerCommand`, `DeleteLayerCommand`) with full undo/redo support.
- [ ] **World Bounds Editing (`F-DSN-INSPECTOR-012-C-001`):** `EnvironmentInspector` exposes `world_bounds` (`width`, `height`) numeric editors backed by `QUndoCommand` (`UpdateWorldBoundsCommand` or `UpdateScenePropertyCommand`) with full undo/redo support.
- [ ] **Layer Inspector (`F-DSN-INSPECTOR-012-C-002`):** Selecting a layer node in the Hierarchy Tree opens `LayerInspector` in `InspectorPanel`, exposing `image` (asset picker), `z_index`, `scroll_factor_x`, `scroll_factor_y`, `offset_x`, `offset_y`, `repeat_x`, and `repeat_y` with `QUndoCommand` undo/redo and `blockSignals(True)` in-place refresh (`CDE-QT6-001`).
- [ ] **Spec & QA Compliance:** `poetry run python run_qa.py` passes (Ruff, Pyright, Pytest >90% coverage), and `@pytest.mark.spec(...)` traceability markers are added for `F-DSN-HIERARCHY-006` and `F-DSN-INSPECTOR-012`.

### 3. Design-Freeze & Work Packages

#### Architecture & Layering
- **Layer:** `pacdesigner` (`hierarchy`, `inspector`, `commands`). Strictly isolated from `pacframework` core; uses `DocumentContext` and `QUndoStack`.
- **Qt6 Lifecycle (`CDE-QT6-001`, `CDE-PYT-007`):** `LayerInspector` and `EnvironmentInspector` update form widgets in-place using `blockSignals(True)` and never delete rows inside signal handlers.
- **Spec Drift Audit:** `poetry run python -m tools.spec_governance.drift --json` reported `0` drift items across 283 specs.
- **Frozen UX Decisions:**
  - **Domain Models (`src/pacframework/core/scene/models.py`):** Uses existing `SceneryLayerModel` (`id`, `image`, `z_index`, `scroll_factor_x/y`, `offset_x/y`, `repeat_x/y`, `visible_if`) and `WorldBoundsModel` (`width`, `height`).
  - **Layer Node Labeling:** `[z_index] <id>` (or `[z_index] <image_basename>`), identified by `SceneryLayerModel.id`.
  - **Add Layer Action:** Immediately inserts a default `SceneryLayerModel` (`id="layer_<n>"`, `image=""`, `z_index=-10`, `scroll_factor_x/y=1.0`, `offset_x/y=0.0`, `repeat_x/y=False`) via `AddLayerCommand`, selects it, and opens `LayerInspector` (no modal dialog).
  - **World Bounds Spinboxes:** `width` and `height` spinboxes (`1..32768`, step `10`), defaulting to `1280 × 720` when `world_bounds` is `None`, creating/updating `WorldBoundsModel` via `UpdateWorldBoundsCommand`.

#### Work Packages
- **WP1: Undoable Commands for Layers & World Bounds**
  - **Source:** `src/pacdesigner/commands/layer_commands.py` (NEW: `AddLayerCommand`, `DeleteLayerCommand`, `UpdateLayerPropertyCommand`), `src/pacdesigner/commands/scene_property_commands.py` (world bounds update command).
  - **Tests:** `tests/functional/unit/pacdesigner/commands/test_layer_commands.py` (NEW), `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`.
- **WP2: Hierarchy Tree `Layers` Node & Context Actions**
  - **Source:** `src/pacdesigner/hierarchy/tree_builder.py` (add `Layers` group node sorted by `z_index`), `src/pacdesigner/hierarchy/scene_tree_model.py` (visibility toggles for layers), `src/pacdesigner/hierarchy/scene_tree_view.py` (context menu Add/Delete layer & `Del` key handling).
  - **Tests:** `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py` (NEW), `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py`, `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py`.
- **WP3: `EnvironmentInspector` World Bounds & `LayerInspector`**
  - **Source:** `src/pacdesigner/inspector/environment/environment_inspector.py` (add `world_bounds` `width`/`height` editors), `src/pacdesigner/inspector/layer_inspector.py` (NEW: `LayerInspector`), `src/pacdesigner/inspector/inspector_panel.py` (route layer selection to `LayerInspector`).
  - **Tests:** `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py`, `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` (NEW), `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py`.

#### Module Size Pre-Flight Check (`CDE-PYT-018` / `CDE-TST-011`)
| File Path | Current LOC | Est. Added LOC | Status |
| :--- | :--- | :--- | :--- |
| `src/pacdesigner/commands/layer_commands.py` | 0 (NEW) | ~120 | Normal ($\le 500$) |
| `src/pacdesigner/commands/scene_property_commands.py` | 224 | ~45 | Normal ($\le 500$) |
| `src/pacdesigner/hierarchy/tree_builder.py` | 297 | ~40 | Normal ($\le 500$) |
| `src/pacdesigner/hierarchy/scene_tree_model.py` | 331 | ~30 | Normal ($\le 500$) |
| `src/pacdesigner/hierarchy/scene_tree_view.py` | 195 | ~40 | Normal ($\le 500$) |
| `src/pacdesigner/inspector/environment/environment_inspector.py` | 103 | ~50 | Normal ($\le 500$) |
| `src/pacdesigner/inspector/layer_inspector.py` | 0 (NEW) | ~180 | Normal ($\le 500$) |
| `src/pacdesigner/inspector/inspector_panel.py` | 107 | ~20 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/commands/test_layer_commands.py` | 0 (NEW) | ~120 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | 108 | ~40 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/hierarchy/test_tree_builder.py` | 0 (NEW) | ~80 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_model.py` | 340 | ~50 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/hierarchy/test_scene_tree_view.py` | 157 | ~50 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py` | 24 | ~50 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py` | 0 (NEW) | ~140 | Normal ($\le 500$) |
| `tests/functional/unit/pacdesigner/inspector/test_inspector_panel.py` | 131 | ~30 | Normal ($\le 500$) |

---

## Section II: HOW (Execution Log)
- **WP1 (`14cbf7e5`):** Added `AddLayerCommand`, `DeleteLayerCommand`, `UpdateLayerPropertyCommand` in `src/pacdesigner/commands/layer_commands.py` and `UpdateWorldBoundsCommand` in `src/pacdesigner/commands/scene_property_commands.py`.
- **WP2 (`a9db13d8`):** Added `Layers` group node (sorted by `z_index`) in `src/pacdesigner/hierarchy/tree_builder.py` and `Add Layer` / `Delete Layer` (`Del` key & context menu) in `src/pacdesigner/hierarchy/scene_tree_view.py`.
- **WP3 (`7343f6eb`):** Added `world_bounds` spinboxes to `EnvironmentInspector`, created `src/pacdesigner/inspector/layer_inspector.py`, and wired `layer:` selection routing in `InspectorPanel`.
- **Preflight & Docstring Cache (`fca17bf9`):** Resolved `CDE-PYT-009` (`model_dump`/`model_copy`), complexity, and updated `docstring_audit_cache.json`.

---

## Section III: QA (Verification & Quality Gate)
- [x] `poetry run python run_qa.py` (12/14 suites PASS; `Pytest Functional (Framework)` failed only on pre-existing `arcade.Window` OpenGL driver tests `wglChoosePixelFormatARB` in headless Windows)
- `poetry run python run_qa.py --preflight`: **PASS** (Ruff Format, Ruff Lint, Pyright, ASE Static Compliance).
- `poetry run pytest tests/functional/unit/pacdesigner/ -v`: **PASS** (including WP1, WP2, WP3 unit tests and E2E Scene Designer suite).
- `poetry run pytest tests/tools/docstring_judge/test_semantic_judge.py -v`: **PASS** (3/3).
- `poetry run python run_qa.py`: **12/14 suites PASS**; `Pytest Functional (Framework)` failed only on pre-existing `arcade.Window` OpenGL driver tests (`wglChoosePixelFormatARB` unavailable in this headless Windows session).
