---
id: RPT-PACDESIGNER-ARCH-REVIEW
title: Architectural & Senior Code Review of src/pacdesigner/
type: report
status: active
description: Comprehensive architectural and code quality review of src/pacdesigner/, evaluating package structure, documentation alignment, extensibility (OCP), state/undo/signal lifecycle, and prioritized improvement recommendations.
tags: [report, architecture, code-review, pacdesigner, pyside6]
---

# Architectural & Senior Code Review: `src/pacdesigner/`

## Executive Summary

`src/pacdesigner/` comprises **99 Python modules (~12,400 LOC)** organized across **8 subpackages** (`app`, `canvaspane`, `commands`, `hierarchy`, `inspector`, `preview`, `sprite_creator`, `state`).

From a Senior Architect and Senior Python/PySide6 Developer perspective, the codebase demonstrates **strong structural fundamentals**—specifically strict module sizing discipline (`CDE-PYT-018`), zero reverse dependencies from `pacframework` (`DES-ARC-001`), a clean custom `QPainter` 3-pane canvas architecture (`canvaspane`) that enables fast headless testing, and a well-decomposed `DocumentContext` facade.

However, the review also uncovered **significant documentation drift**, **incomplete Open/Closed Principle (OCP) migrations**, and **several concrete functional & lifecycle bugs** that affect runtime editing, Undo/Redo behavior, and memory hygiene.

---

## 1. Strengths & Positive Highlights

1. **Exemplary Module Sizing & Decomposition (`CDE-PYT-018`):**
   - **98 of 99 modules** are in the Normal Zone ($\le 400$ LOC).
   - Only **1 module** ([main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py) at 535 LOC) sits in the Soft Advisory Zone ($500\text{--}800$ LOC), and **zero modules** approach the 800 LOC ceiling.
2. **Strict Unidirectional Layer Isolation (`DES-ARC-001`):**
   - `src/pacframework/` and `demo_game/` have **zero imports** from `pacdesigner`. PySide6 never leaks into the headless runtime engine.
3. **Autonomous 3-Pane `QPainter` Canvas (`pacdesigner.canvaspane`):**
   - Replacing Qt's Stateful `QGraphicsView`/`QGraphicsScene` item trees with [CanvasPaneWidget](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/canvas_pane_widget.py#L32), [CanvasSceneModel](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/scene_model.py), [PaneManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/pane_manager.py), and a framework-agnostic [CanvasMouseEvent](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/events.py#L10) eliminated hit-testing race conditions and made the canvas 100% deterministic in headless unit tests.
   - Layout arithmetic strictly reuses `pacframework.rendering.layout` (`calculate_entity_sprite_rect`, `calculate_drawbox_rect`, `project_bottom_left_to_top_left`) as a single source of truth (`F-DSN-CANVAS-008-C-009`).
4. **Cohesive Vertical Slices (`preview` & `sprite_creator`):**
   - `src/pacdesigner/preview/` (6 files, 510 LOC) and `src/pacdesigner/sprite_creator/` (6 files, 806 LOC) are textbook examples of clean, decoupled feature packages with high internal cohesion and clear public entrypoints.
5. **Decomposed State Layer (`pacdesigner.state`):**
   - Instead of becoming a God Object, [DocumentContext](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py) (396 LOC) delegates specialized concerns to focused collaborators: [SceneIO](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/scene_io.py), [GeometryMutator](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/geometry_mutator.py), [DrawingMutator](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/drawing_mutator.py), [VisibilityManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/visibility_manager.py), [StagingManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/staging_manager.py), [WorkspaceManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/workspace_manager.py), and [SceneSettingsManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/scene_settings_manager.py).

---

## 2. Package & Module Structure Analysis

### 2.1 Subpackage Metrics & Cohesion Overview

| Subpackage | Files | Total LOC | Largest Module (LOC) | Architectural Assessment |
| :--- | :---: | :---: | :--- | :--- |
| **`app`** | 8 | 1,353 | [main_window.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py) (535) | Good coordinator extraction, but coordinators reach into `MainWindow` private attributes (`_window._context`, `_window._scene_combo`). |
| **`canvaspane`** | 29 | 4,380 | [drawable_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py) (399) | Clean sub-layering (`drawing/`, `elements/`, `panes/`, `projection/`, `registries/`). Contains legacy duplicate [trajectories.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/trajectories.py). |
| **`commands`** | 8 | 1,622 | [vertex_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/vertex_commands.py) (383) | Well-organized by domain; suffers from coarse `scene_loaded.emit()` calls and repeated Pydantic reconstruction boilerplate. |
| **`hierarchy`** | 7 | 831 | [scene_tree_model.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py) (327) | Clean model/builder/view split; minor lateral import into `inspector.dialogs`. |
| **`inspector`** | 29 | 2,429 | [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py) (372) | Good domain subpackages (`dialogs/`, `environment/`, `hotspot/`, `movement/`, `player/`, `registry/`), but `registry/` is unused. |
| **`preview`** | 6 | 510 | [variable_extractor.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/preview/variable_extractor.py) (157) | High cohesion and strict single responsibility. |
| **`sprite_creator`** | 6 | 806 | [dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/sprite_creator/dialog.py) (283) | Clean, self-contained vertical slice. |
| **`state`** | 12 | 1,671 | [document_context.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/document_context.py) (396) | Well-factored state and persistence layer. |

### 2.2 Internal Dependency Graph & Coupling Smells

```mermaid
flowchart TD
    App["pacdesigner.app"]
    CanvasPane["pacdesigner.canvaspane"]
    Inspector["pacdesigner.inspector"]
    Hierarchy["pacdesigner.hierarchy"]
    Preview["pacdesigner.preview"]
    SpriteCreator["pacdesigner.sprite_creator"]
    Commands["pacdesigner.commands"]
    State["pacdesigner.state"]

    App --> CanvasPane
    App --> Inspector
    App --> Hierarchy
    App --> Preview
    App --> SpriteCreator
    App --> State

    CanvasPane --> Commands
    CanvasPane --> State

    Inspector --> Commands
    Inspector --> State
    Inspector -. "lazy import (drawing_visual_section.py:184)" .-> SpriteCreator

    Hierarchy --> Commands
    Hierarchy --> State
    Hierarchy -. "lateral UI import (add_drawing_dialog.py:16)" .-> Inspector

    Commands --> State
```

#### Identified Coupling & Dependency Issues:
1. **Bidirectional Friend-Class Coupling in `app/`:**
   - [MainWindowFileActions](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window_file_actions.py#L22-L72), [WorkspaceCoordinator](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py#L100-L263), and [PreviewActionsCoordinator](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/preview_actions_coordinator.py#L54-L151) accept `window: MainWindow` (guarded by `if TYPE_CHECKING:`) and directly read/write private attributes on `MainWindow` (`self._window._context`, `self._window._canvas_view`, `self._window._scene_combo`, `self._window._updating_scene_combo`).
2. **Lateral UI-to-UI Imports (`hierarchy` $\rightarrow$ `inspector` $\rightarrow$ `sprite_creator`):**
   - [add_drawing_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/add_drawing_dialog.py#L16) imports `ScopedAssetPicker` from `pacdesigner.inspector.dialogs.scoped_asset_picker`. Shared asset pickers (`ScopedAssetPicker`, `SpriteSheetPicker`, `AudioPreviewPicker`) should live in a shared `pacdesigner.dialogs` package.
   - **Functional Bug in `AddDrawingDialog`:** [add_drawing_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/add_drawing_dialog.py#L86) always opens `ScopedAssetPicker` (which only lists `.png`/`.jpg` images) even when the user selects `"animated_sprite"` in the type combo box (which requires a `.yaml` sprite manifest via `SpriteSheetPicker`).
   - [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py#L184) uses a method-local import `from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog` instead of emitting a signal or invoking a dialog factory/service.
3. **Method-Local Imports Used to Mask Internal Cycles:**
   - [registries.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py#L157-L164) lazily imports `drawing_strategies` and `movement_strategies` inside `register_default_canvas_projectors()` because [drawing_strategies.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/drawing_strategies.py#L7) imports `create_projected_movement_gizmo` back from `registries.py`.
   - 6 canvas element/gizmo modules ([drawable_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py#L387), [navigation_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/navigation_element.py#L214), [player_element.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/player_element.py#L241), [movement_gizmos.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/movement_gizmos.py#L187), [ellipse_movement_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/ellipse_movement_gizmo.py#L197)) perform method-local imports of command classes inside `on_edit_mouse_release`.
4. **Domain Model Location in `pacframework.rendering`:**
   - 21 files in `pacdesigner` import pure Pydantic data models (`StaticImageDrawingModel`, `MovingImageDrawingModel`, `AnimatedSpriteDrawingModel`, `SpriteManifestModel`) from `pacframework.rendering.drawables.*` and `pacframework.rendering.animation.models`. Relocating these pure schema models to `pacframework.core.scene` would keep `pacdesigner` coupled strictly to `pacframework.core` (plus `pacframework.rendering.layout` for geometry projection).
5. **Stale Directory Artifact on Disk (Resolved):**
   - `src/pacdesigner/canvas/` (empty `__pycache__` folders from the deleted `QGraphicsView` implementation) has been removed.

---

## 3. Alignment with Architecture Documents & Specifications

> [!WARNING]
> Several core architecture documents and specifications under `docs/product/architecture/` and `docs/product/specs/dsn/` have drifted significantly from the actual implementation.

| Document | Documented Architecture / Claim | Actual Codebase Reality in `src/pacdesigner/` |
| :--- | :--- | :--- |
| [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md#L24-L75) | Lists `pacdesigner.canvas (CanvasView, GraphicsScene, Items, Tools)` and `DesignerPreview --> CLIMod`. Omits `commands` and `sprite_creator`. | Uses `pacdesigner.canvaspane`. `SubprocessPreviewRunner` spawns `paccli` via OS `QProcess` (no Python import dependency). |
| [scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md#L61-L238) | Documents the deleted `src/pacdesigner/canvas/` tree, a "Five-Layer Canvas Stacking Architecture (`Z = 0..3000`)", and `CanvasTool` / `SelectTool` / `AddVertexTool` / `HotspotCreationTool`. | Replaced by the 3-Pane `canvaspane` architecture (`GamePane`, `GuidePane`, `EditorPane`). None of the `canvas/tools/*` or `canvas/items/*` files exist. |
| [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md#L36-L68) & [ADR-012](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md) | Specifies `QGraphicsView`/`QGraphicsScene` and `QGraphicsSceneMouseEvent` for `CanvasPane` and `CanvasElement`. | [CanvasPaneWidget](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/canvas_pane_widget.py#L32) subclasses `QWidget` directly and uses custom [CanvasMouseEvent](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/events.py#L10) (zero `QGraphicsScene` usage). |
| [ADR-014](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-014-canvas-projection-strategy-registries.md#L76) & [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md#L246) | Specifies `FallbackBoundingBoxDrawable` when a drawing type has no registered projector. | [create_projected_drawing](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py#L102-L108) returns `None` (no `FallbackBoundingBoxDrawable` exists). Additionally, `MovingImageDrawingModel` is not registered in `register_default_canvas_projectors()`! |
| [DSN-INSPECTOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md#L286-L314) & [scene_designer_inspector.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_inspector.md) | Marks `F-DSN-INSPECTOR-010` (`EntityInspectorSectionRegistry`, `AudioConfigUIMeta`, `GenericSchemaSection`) as `Status: IMPLEMENTED \| Tested: true`. | [entity_section_registry.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/registry/entity_section_registry.py) is **100% dead code** (never imported anywhere in `src/`). [DrawingInspector](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py#L114-L169) hardcodes its sections. Neither `AudioConfigUIMeta` nor `GenericSchemaSection` exists. |
| [DSN-SHELL.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-SHELL.md) & [DSN-PROJECT-IO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PROJECT-IO.md) | Requires `QDockWidget` panels, persisted splitter sizes, live cursor coordinates in the status bar, and Zoom/Delete menu actions. | [LayoutManager](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/layout_manager.py#L32-L47) uses a static `QSplitter`; [WorkspaceCoordinator](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py#L143-L145) hardcodes `splitter_sizes=[250, 800, 300]`; [MainWindow](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py#L400-L408) has dead `_set_active_tool` stubs (`# stub until EditorPane integration in Phase 4`). |
| [DSN-PREVIEW-RUNNER.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md) (`F-DSN-PREVIEW-002-C-003`) | Temp state file written to `.pac/preview_state.json`. | [subprocess_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/preview/subprocess_runner.py#L59-L60) writes to `.pacdesigner/preview_state_<scene_id>.json`, creating a second hidden directory alongside `.pac/`. |

---

## 4. Extensibility (OCP) & Architectural Flexibility

### 4.1 What Is Well-Designed for Extensibility
- **Canvas Projection Registries ([registries.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py)):** `DrawingProjectorRegistry` and `MovementProjectorRegistry` cleanly decouple [SceneProjectionBuilder](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py) from concrete drawing and trajectory classes.
- **Movement Inspector Registry ([movement/registry.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/registry.py)):** `MovementInspectorRegistry` maps movement type keys (`"patrol"`, `"ellipse"`, `"stationary"`) to section widgets via `MovementSectionWidgetProtocol`.
- **Polygon Target Adapters ([polygon_adapters.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/polygon_adapters.py)):** `WalkboxPolygonAdapter` and `HotspotPolygonAdapter` allow [CoordinateListWidget](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/coordinate_list_widget.py) to edit any polygon entity polymorphically.

### 4.2 Where Rigid `isinstance` Chains & String Dispatch Cause Fragility and Bugs

1. **45+ `isinstance` Checks Across 14 Modules for Drawing Models:**
   - Because `StaticImageDrawingModel`, `MovingImageDrawingModel`, and `AnimatedSpriteDrawingModel` lack a unified component/capability protocol in `pacframework`, 14 modules in `pacdesigner` repeat `isinstance(drawing, (StaticImageDrawingModel, MovingImageDrawingModel, AnimatedSpriteDrawingModel))` to inspect or mutate `position`/`start_point`, `movement`, `perspective_scaling`, `hotspot`, or `layer` (e.g., [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py#L72-L297), [drawing_mutator.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/drawing_mutator.py#L40-L178), [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py#L185-L326), [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py#L92-L307)). Adding a new drawing model type requires modifying all 14 files.
2. **Fragile String-Prefix Dispatch in `InspectorPanel` & `SceneProjectionBuilder` (Causes 2 Active Selection Bugs):**
   - **Bug 4.2a — Entrance Selection Broken (`entrance_` vs `entrance:`):**
     - [TreeBuilder](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py#L159) and [geometry_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/geometry_projection.py#L169) generate entrance IDs as `f"entrance_{ent_id}"` (underscore).
     - [InspectorPanel._on_selection_changed](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L58) checks `elif item_id.startswith("entrance:"):` (colon).
     - **Impact:** Selecting an individual entrance in the Hierarchy Tree falls through to `_show_empty()`; `EntranceDetailInspector` is never mounted.
   - **Bug 4.2b — `player:perspective` & `<drawing_id>:hotspot` Aspect Selection Broken:**
     - [TreeBuilder](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py#L141) creates a child node `item_id="player:perspective"`.
     - [InspectorPanel._on_selection_changed](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L67) catches `elif ":" in item_id:` and routes `drawing_id="player"` to `DrawingInspector`, which fails to find a drawing named `"player"` and renders an empty form.
     - Similarly, [SceneProjectionBuilder._resolve_selection](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py#L74-L78) only resolves `:` suffixes when `aspect == "movement"`, so clicking `<drawing_id>:hotspot` or `<drawing_id>:perspective` in the tree deselects the entity on the canvas.
3. **Incomplete `isinstance` Tuples Breaking Inspector Refresh on Undo/Redo:**
   - In [InspectorPanel._refresh_current_inspector](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L89-L92):
     ```python
     def _refresh_current_inspector(self) -> None:
         if isinstance(self._current_widget, (WalkboxInspector, HotspotInspector, DrawingInspector)):
             self._current_widget.refresh()
     ```
     This omits `EnvironmentInspector`, `AudioInspector`, `PlayerInspector`, `EntrancesInspector`, and `EntranceDetailInspector`—even though all of them implement `.refresh()`! Undoing/redoing edits while those inspectors are open leaves stale values in the UI.
   - In [DrawingInspector._update_movement_section](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py#L331-L337):
     - Only creates `self._movement_subwidget` when `self._movement_subwidget is None`. When a user changes a drawing's movement type (e.g. from `patrol` to `ellipse` or via Undo), `self._movement_subwidget` is not `None`, so the old movement widget is never replaced!
     - Checks `isinstance(self._movement_subwidget, (EllipseMovementSection, PatrolMovementSection))`, omitting `StationaryMovementSection` instead of calling `.refresh()` via `MovementSectionWidgetProtocol`.

---

## 5. Critical Bugs in State, Undo/Redo & PySide6 Lifecycle

> [!CAUTION]
> The following three issues cause data loss (ignored edits), unexpected viewport/visibility resets during normal editing, and widget memory leaks.

### 5.1 Detached Copy Bug: Edits to Embedded Drawing Hotspots Are Silently Discarded
- **Location:** [SceneIO.find_hotspot](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/state/scene_io.py#L80-L92) and [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py#L67-L72).
- **Mechanism:**
  ```python
  # src/pacdesigner/state/scene_io.py:88-92
  if isinstance(d, (StaticImageDrawingModel, MovingImageDrawingModel, AnimatedSpriteDrawingModel)):
      if d.hotspot is not None:
          d_id = d.hotspot.id or d.id
          if d_id == hotspot_id:
              return d.hotspot.to_hotspot_model(default_id=d_id, default_visible_if=d.visible_if)
  ```
  `d.hotspot` is an `EmbeddedHotspotModel`. Calling `d.hotspot.to_hotspot_model(...)` constructs a **brand-new, detached `HotspotModel` instance** on the fly.
  When [UpdateHotspotPropertyCommand._apply](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py#L67) or [MoveHotspotGeometryCommand._apply](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py#L207) calls `hs = self._context.get_hotspot(hotspot_id=self._hotspot_id)` and mutates `hs.walk_to = point` or `setattr(hs, ...)`, it mutates the temporary detached copy and discards it. `d.hotspot` in the scene model remains untouched.

### 5.2 `scene_loaded.emit()` Abuse in Undo/Redo Commands Resets Viewport Zoom & Visibility
- **Location:** 10 command classes in [drawing_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/drawing_commands.py#L92-L312), [hotspot_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/hotspot_commands.py#L130-L183), and [scene_property_commands.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/commands/scene_property_commands.py#L72-L260) call `self._context.scene_loaded.emit()` inside both `redo()` and `undo()`.
- **Mechanism & Side Effects:**
  1. [MainWindow._connect_signals](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py#L98) connects `scene_loaded` to `self._canvas_view.zoom_to_fit`.
  2. [WorkspaceCoordinator._connect_signals](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/app/workspace_coordinator.py#L58) connects `scene_loaded` to `self._on_scene_loaded()`, which reloads `.pac/scenes/<scene_id>.json` from disk and **overwrites the user's current camera zoom/pan and tree visibility checkboxes**!
  3. [SceneTreeModel](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py#L81) runs a full `beginResetModel()`/`endResetModel()` (collapsing/resetting tree state), and [SceneProjectionBuilder](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py) rebuilds every canvas element and reloads all `QPixmap`s from disk.
- **Impact:** Editing any environment property (e.g. audio volume), player property, entrance, or adding/removing a hotspot/drawing immediately resets the user's canvas zoom/pan and wipes out unsaved visibility toggles.

### 5.3 PySide6 Lambda Signal Connections Leak Short-Lived Inspector Widgets
- **Location:**
  - [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py#L88)
  - [walkbox_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/walkbox_inspector.py#L48)
  - [patrol_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/patrol_section.py#L67)
  - [embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py#L100-L101)
  - [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py#L82)
  - [drawing_perspective_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_perspective_section.py#L81)
- **Mechanism:**
  When a bound `QObject` method (`self._on_vertex_selected`) is connected to a Qt signal, PySide6 automatically disconnects the slot when the `QObject` is destroyed via `deleteLater()`. However, because Rule `CDE-QT6-008-C-01` encouraged `signal.connect(lambda val: handler(value=val))`, these short-lived inspector widgets connect **Python `lambda` closures capturing `self`** to long-lived `DocumentContext` signals (`vertex_selected`, `drawing_changed`, `hotspot_changed`).
  Qt **never** auto-disconnects plain Python lambdas when `self.deleteLater()` runs. While `if not shiboken6.isValid(self): return` was added inside the handlers (`LL-IMP-019`) to suppress `RuntimeError: Internal C++ object already deleted`, the dead Python widget instances and closures remain permanently referenced in `DocumentContext`'s signal subscriber lists for the entire lifetime of the application.

### 5.4 Additional Code Quality & Consistency Issues
1. **Hierarchy Tree Label Mutation Regression (`F-DSN-HIERARCHY-001-C-009`):**
   - [TreeBuilder._build_drawings_pillar](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py#L202) initializes drawing nodes with bare IDs (`title=d_id`, e.g., `"old_man"`).
   - However, [SceneTreeModel._on_drawing_changed](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py#L105) sets `node.title = f"Drawing: {d.id or 'Drawing'}"` whenever `drawing_changed` fires—prepending `"Drawing: "` as soon as a drawing is dragged on the canvas.
2. **Inconsistent `_set_dirty(is_dirty=True)` Calls in Undo Commands:**
   - `DocumentContext` tracks cleanliness via `self._undo_stack.cleanChanged`, yet 12 command classes also manually call `self._context._set_dirty(is_dirty=True)` inside both `redo()` and `undo()`.
3. **Redundant Canvas Trajectory Module:**
   - [trajectories.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/trajectories.py) (175 LOC: `PatrolTrajectoryGuide`, `EllipseTrajectoryGuide`) is superseded by [movement_gizmos.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/movement_gizmos.py) and [ellipse_movement_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/ellipse_movement_gizmo.py); it is only referenced by a single unit test (`test_trajectories.py`) and never used by `pacdesigner`.

---

## 6. Concrete, Prioritized Improvement Recommendations

### Priority 1: Critical Bug Fixes (Data Integrity & UX Stability)
1. **Decouple `scene_loaded` from Granular Property/Entity Commands:**
   - Reserve `DocumentContext.scene_loaded` strictly for `load_scene()` and `new_scene()`.
   - Introduce granular signals (`environment_changed`, `player_changed`, `entrances_changed`, `structure_changed` or entity-specific add/remove signals) for `UpdateEnvironmentPropertyCommand`, `UpdatePlayerPropertyCommand`, `SetEntranceCommand`, `RemoveEntranceCommand`, `AddDrawingCommand`, `DeleteDrawingCommand`, `AddHotspotCommand`, and `RemoveHotspotCommand` so property edits and undo/redo never trigger `zoom_to_fit()` or reload `.pac/scenes/<id>.json`.
2. **Fix Embedded Hotspot Mutation in `SceneIO` / `hotspot_commands.py`:**
   - Do not mutate the detached `HotspotModel` returned by `d.hotspot.to_hotspot_model(...)`. Instead, have `UpdateHotspotPropertyCommand` and `MoveHotspotGeometryCommand` resolve either a standalone `HotspotModel` in `scene.hotspots` or the `EmbeddedHotspotModel` on `d.hotspot` directly, and emit `hotspot_changed` / `drawing_changed`.
3. **Fix Selection & Inspector Refresh Bugs:**
   - Standardize entrance node IDs to `entrance:<id>` (or `entrance_<id>`) across [tree_builder.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/tree_builder.py#L159), [geometry_projection.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection/geometry_projection.py#L169), and [inspector_panel.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L58).
   - Handle `player:perspective`, `<drawing_id>:perspective`, and `<drawing_id>:hotspot` in both [InspectorPanel._on_selection_changed](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L67) and [SceneProjectionBuilder._resolve_selection](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py#L74-L78).
   - Replace the incomplete `isinstance` tuple in [InspectorPanel._refresh_current_inspector](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/inspector_panel.py#L90) with a structural `InspectorWidgetProtocol` (`refresh() -> None`) so all 8 inspector classes refresh on Undo/Redo.
   - Fix [DrawingInspector._update_movement_section](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py#L331-L337) to recreate `_movement_subwidget` when the movement type changes and call `.refresh()` on all `MovementSectionWidgetProtocol` implementations (including `StationaryMovementSection`).
   - Fix [SceneTreeModel._on_drawing_changed](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_model.py#L105) (`node.title = d.id or "Drawing"`) and [AddDrawingDialog._on_browse_asset](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/add_drawing_dialog.py#L86) (use `SpriteSheetPicker` when `"animated_sprite"` is selected).

### Priority 2: Lifecycle Hygiene & Architectural Cleanups
4. **Replace Lambda Signal Connections on Long-Lived Signals with Bound Slots:**
   - Connect bound methods (`self._on_vertex_selected`) directly to `DocumentContext` signals in short-lived inspector widgets, or disconnect them in `destroyed`, eliminating leaked closures and the need for `shiboken6.isValid(self)` guards. Update `CDE-QT6-008` guideline documentation so agents do not wrap simple single-arg bound slots in lambdas when connecting to long-lived `QObject`s.
5. **Break Lateral UI Imports & Method-Local Import Cycles:**
   - Move `ScopedAssetPicker`, `SpriteSheetPicker`, and `AudioPreviewPicker` to `src/pacdesigner/dialogs/` so `hierarchy` does not import from `inspector`.
   - Split `create_projected_movement_gizmo` / registry instances in `canvaspane/registries/` from default registration bootstrap so `drawing_strategies.py` and `registries.py` have a strict acyclic import graph.
6. **Wire Up or Remove Dead Code:**
   - Delete unused [src/pacdesigner/canvaspane/trajectories.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/trajectories.py) (stale `src/pacdesigner/canvas/` already removed).
   - Either wire [EntityInspectorSectionRegistry](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/registry/entity_section_registry.py) into [DrawingInspector](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py) to fulfill `F-DSN-INSPECTOR-010`, or update `DSN-INSPECTOR.md` to reflect the actual implementation status.
   - Register `MovingImageDrawingModel` in [register_default_canvas_projectors](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py#L157) and implement `FallbackBoundingBoxDrawable` per `ADR-014`.

### Priority 3: Documentation Synchronization
7. **Synchronize Architecture & Subsystem Docs:**
   - Update [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md), [scene_designer.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer.md), and [scene_designer_canvas.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/scene_designer_canvas.md) to remove references to `src/pacdesigner/canvas/`, `QGraphicsView`/`QGraphicsScene`, and the 5-layer Z-stack, and document `canvaspane` (`CanvasPaneWidget`), `commands`, and `sprite_creator`.
