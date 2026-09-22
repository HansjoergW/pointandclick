---
id: TASK-073
title: Architecture Review, Package Taxonomy & Subsystem Naming Matrix
type: task
status: completed
task_type: REFACTORING
description: Establish a consistent, extensible, and clearly structured architecture and package taxonomy across all framework subsystems. We implement a Layer-First Clean Architecture with a mirrored subsystem structure.
tags: [task, refactoring, architecture, review, package, taxonomy]
conversation_id: 74fc6987-182e-4e5d-81e1-010c6b80d1b5
---

# TASK-073: Architecture Review, Package Taxonomy & Subsystem Naming Matrix

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [Link to doc/product/requirements/...] (N/A - Architectural Refactoring)
  - Bug Report: [Link to bug description / issue] (N/A)
  - ADR (Architecture Decision Record): [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md)
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md), [game_architecture_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/game_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `74fc6987-182e-4e5d-81e1-010c6b80d1b5`
  - **Design & Thought Log:** [TASK-073-thoughts.md](../../../scratch/TASK-073-thoughts.md)
  - **Execution Logs Archive:** [TASK-073-logs.zip](./TASK-073-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Establish a consistent, extensible, and clearly structured architecture and package taxonomy across all framework subsystems.
We implement a **Layer-First Clean Architecture with a mirrored subsystem structure**. This cleanly decouples the core (100% headless testable, 0% graphics dependencies) from rendering, presentation, and future debug/editor tools.

**Main Issues & Decisions:**
1. **Audio Treatment (YAGNI):** Audio is currently **not** carried as a stub package; it will be introduced once the concrete sound architecture is implemented.
2. **Precise Naming Semantics & Role Definitions:** Crystal-clear rules defining when which class suffix (`*Model` vs. `*Config`, `*Manager` vs. `*Controller` vs. `*Runner`, `*Renderer` vs. `*Drawable`) is used.
3. **Decomposition of `core/json/models.py`:** Splitting monolithic model files across respective subsystem modules.
4. **Modular Engine Configuration:** Splitting `core/config.py` into `core/config/window.py` and `core/config/resolution.py`.
5. **Restructuring Architecture Documentation:** Establishing a structured documentation hierarchy (Master architecture document `architecture_overview.md` + dedicated subsystem specifications under `docs/product/architecture/subsystems/` + ADRs).

---

### 2. Semantic Naming Rules & Role Definitions (Naming Matrix)

To eliminate any ambiguity, binding definitions apply to all class suffixes:

#### A. Data Models & Configuration (Pydantic / Data Structures)
* **`*Model` (Domain / Scene Data):**
  - **Meaning:** Represents **concrete data structures**, entities, or serialized content from JSON files (e.g. scene definitions, hotspots, items, layers).
  - **Examples:** `SceneModel`, `HotspotModel`, `ItemModel`, `AnimatedSpriteDrawingModel`.
* **`*Config` (Parameters & Behavioral Rules):**
  - **Meaning:** Represents **static parameters, settings, or behavioral profiles** that control *how* things operate (e.g. movement speeds, window sizes, controller parameters).
  - **Examples:** `PatrolMovementConfig`, `EllipseMovementConfig`, `WindowConfig`, `ResolutionConfig`.

#### B. Logic, State & Coordinators (Headless Core)
* **`*Manager` (Global / Subsystem State & Lifecycle):**
  - **Meaning:** Manages collections of entities, state transitions, loading/unloading, and the subsystem as a whole (singleton-like or scoped per scene).
  - **Examples:** `SceneManager` (scene transitions, state), `InventoryManager` (player inventory), `I18nManager` (language switching).
* **`*Controller` (Entity-Bound Kinematics & Instance Control):**
  - **Meaning:** Controls dynamic behavior, calculations, or kinematics of a **single instance / entity** per tick (`update(dt)`).
  - **Examples:** `PatrolMovementController` (controls NPC along path), `CameraController` (steers virtual camera).
* **`*Runner` (Sequence & Narrative Flow Control):**
  - **Meaning:** Controls **temporal, narrative, or linear sequences** with state transitions over time (Ink knots, cutscene steps).
  - **Examples:** `InkRunner` (story knots), `CutsceneRunner` (cutscene timeline player).
* **`*Entity` (Pure Kinematics & Geometry):**
  - **Meaning:** Represents a physical world object (position, velocity, bounding box, pivot) without graphics dependencies.
  - **Examples:** `SceneryEntity`, `CharacterEntity`.

#### C. Graphics & Visualization (Rendering Layer)
* **`*Renderer` (Static / Stateless Drawing Routines):**
  - **Meaning:** Pure graphics utility. Executes concrete Arcade/OpenGL draw calls. Holds no gameplay state.
  - **Examples:** `StaticImageRenderer`, `SceneRenderer`, `LayerRenderer`, `CameraRenderer`.
* **`*Drawable` (Runtime Component / Bridge):**
  - **Meaning:** Binding link in the game scene. Holds Pydantic model (`*DrawingModel`), logical `*Entity`, loads textures/sprites, and delegates draw calls to `*Renderer`.
  - **Examples:** `AnimatedSpriteDrawable`, `StaticImageDrawable`, `MovingImageDrawable`.

#### D. Diagnostics & Editor (Debug / Tooling)
* **`*Overlay` (Passive In-Game Visualizations):**
  - **Meaning:** Renders diagnostic graphics (walkbox edges, hitboxes, pivots) over active game view.
  - **Examples:** `WalkboxDebugOverlay`, `HotspotDebugOverlay`, `EntityBoundsDebugOverlay`.
* **`*Gizmo` / `*EditorView` (Interactive Tools for Editor):**
  - **Meaning:** Interactive manipulators (handles, vertex editors) and dedicated editor views.
  - **Examples:** `PolygonVertexGizmo`, `SceneEditorView`.

---

### 3. Target Package and Module Structure
```text
src/pacframework/
│
├── core/                                 # [LAYER 1] 100% Headless, Pydantic & Logic (0% Arcade Imports)
│   ├── scene/                            # Subsystem: Scene & Scenery State
│   │   ├── models.py                     # SceneModel, SceneryModel, SceneryLayerModel, PerspectiveScalingModel
│   │   ├── entity.py                     # SceneryEntity, BaseEntity (Position, Kinematics)
│   │   └── manager.py                    # SceneManager (State, Transitions, Layering)
│   ├── navigation/                       # Subsystem: Navigation & Geometry
│   │   ├── geometry.py                   # Point, Polygon, BoundingBox
│   │   ├── pathfinding.py                # A*, Walkbox Solver, Obstacle Avoidance
│   │   └── controllers/                  # Headless Movement Controllers
│   │       ├── base.py                   # BaseMovementController
│   │       ├── patrol.py                 # PatrolMovementConfig, PatrolMovementController
│   │       ├── ellipse.py                # EllipseMovementConfig, EllipseMovementController
│   │       └── destination.py            # DestinationMovementConfig, DestinationMovementController
│   ├── narrative/                        # Subsystem: Narrative & Cutscenes
│   │   ├── ink_runner.py                 # Ink State & Narrative Runner
│   │   └── cutscenes/
│   │       ├── models.py                 # CutsceneStep* Models
│   │       └── runner.py                 # Cutscene State Machine & Step Player
│   ├── interactions/                     # Subsystem: Hotspots & Entrances
│   │   ├── models.py                     # HotspotModel, EntranceModel
│   │   └── manager.py                    # Interaction & Dispatch Logic
│   ├── inventory/                        # Subsystem: Inventory & Items
│   │   ├── models.py                     # ItemModel, InventoryStateModel
│   │   └── manager.py                    # InventoryManager
│   ├── viewport/                         # Subsystem: Viewport & Virtual Camera Logic
│   │   ├── camera_controller.py          # Logical Camera Controller, Bounds, Smooth Lerp
│   │   └── virtual_resolution.py         # Coordinate Transformation (World <-> Virtual Screen)
│   ├── i18n/                             # Subsystem: Internationalization
│   │   ├── models.py                     # LanguageInfo, I18nManifest
│   │   └── manager.py                    # I18nManager
│   ├── config/                           # Modular Engine Configurations
│   │   ├── window.py                     # WindowConfig
│   │   └── resolution.py                 # ResolutionConfig
│   └── components/                       # Core Infrastructure
│       └── registry.py                   # ComponentRegistry
│
├── rendering/                            # [LAYER 2] Arcade Graphics, Textures & Drawables
│   ├── drawables/                        # Extensible Drawable Plugins (Co-Located Model + Logic)
│   │   ├── registry.py                   # Component Registration for Drawables
│   │   ├── base.py                       # DrawingBaseModel (Base) + BaseDrawable
│   │   ├── animated_sprite.py            # AnimatedSpriteDrawingModel + AnimatedSpriteDrawable
│   │   ├── static_image.py               # StaticImageDrawingModel + StaticImageDrawable
│   │   └── moving_image.py               # MovingImageDrawingModel + MovingImageDrawable
│   ├── scene/                            # Scene & Layer Renderers
│   │   ├── scene_renderer.py             # Parallax & Scene Composite Rendering
│   │   └── layer_renderer.py             # Layer Drawing Execution
│   ├── animation/                        # Sprite & Frame Animations
│   │   └── spritesheet.py                # Spritesheet & Texture Slicing
│   └── camera/                           # Arcade Camera Binding
│       └── camera_renderer.py            # Viewport & Arcade Camera Matrix Application
│
├── presentation/                         # [LAYER 3] Arcade Views, UI Sections & Inputs
│   ├── views/
│   │   └── gameplay_view.py              # PacGameplayView (View Orchestration)
│   └── ui/
│       ├── dialogue_section.py           # Dialogue UI Box (Arcade.Section)
│       └── inventory_section.py          # Inventory Bar (Arcade.Section)
│
├── debug/                                # [LAYER 4] Runtime Diagnostics & Overlays
│   ├── walkbox_overlay.py                # Visualization of walkable polygons & obstacles
│   ├── hotspot_overlay.py                # Visualization of hotspots & walk-to points
│   └── entity_bounds_overlay.py          # Visualization of hitboxes, pivots & footprints
│
└── editor/                               # [LAYER 5] (Future) Visual Tooling / GUI
    ├── gizmos/                           # Interactive control handles for polygons, walkboxes & entrances
    ├── inspectors/                       # Dynamic property inspectors from Pydantic schemas
    └── scene_editor_view.py              # Dedicated Arcade.View for visual scene editor
```

---

### 4. Subsystem Matrix

| Subsystem | Model / Config (`pacframework.core.*` / Pydantic) | Logic / Controller / Entity (`pacframework.core.*` / Headless) | Game View & Renderer (`pacframework.rendering.*`, `presentation.*`) | Debug & Editor View (`pacframework.debug.*`, `editor.*`) |
| :--- | :--- | :--- | :--- | :--- |
| **Scene & Scenery** | `SceneModel`, `SceneryModel`, `SceneryLayerModel`, `PerspectiveScalingModel`<br>📍 `core/scene/models.py` | `SceneManager`, `Scene`, `SceneryEntity`<br>📍 `core/scene/manager.py`, `entity.py` | `SceneRenderer`, `LayerRenderer`, `PacGameplayView`<br>📍 `rendering/scene/`, `presentation/views/` | `SceneDebugOverlay`, `SceneEditorView`<br>📍 `debug/scene_overlay.py`, `editor/scene_editor_view.py` |
| **Drawables & Graphics** | `DrawingBaseModel`<br>📍 `rendering/drawables/base.py`<br>*(Plugins: `AnimatedSpriteDrawingModel`, `StaticImageDrawingModel`)* | Entity Kinematics & State (integrated in Drawable)<br>📍 `core/scene/entity.py` | `*Drawable`, `*Renderer`<br>📍 `rendering/drawables/`, `rendering/static_image_renderer.py` | `DrawboxGizmo`, `PivotGizmo`<br>📍 `debug/entity_bounds_overlay.py`, `editor/gizmos/` |
| **Navigation & Motion** | `*MovementConfig` (`PatrolMovementConfig`, `EllipseMovementConfig`), `Point`, `Polygon`, `BoundingBox`<br>📍 `core/navigation/` | `*MovementController` (`PatrolMovementController`, `EllipseMovementController`), `Pathfinder`<br>📍 `core/navigation/pathfinding.py`, `controllers/` | Interpolated movement execution in Viewport | `WalkboxDebugOverlay`, `NavMeshGizmo`, `WaypointEditor`<br>📍 `debug/walkbox_overlay.py`, `editor/gizmos/` |
| **Interactions & Hotspots** | `HotspotModel`, `EntranceModel`<br>📍 `core/interactions/models.py` | `HotspotController`, `InteractionManager`<br>📍 `core/interactions/manager.py` | `HotspotCursorView`, `InteractionFeedbackView`<br>📍 `presentation/ui/` | `HotspotPolygonGizmo`, `WalkToPointGizmo`<br>📍 `debug/hotspot_overlay.py`, `editor/gizmos/` |
| **Narrative & Cutscenes** | `CutsceneModel`, `CutsceneStep*Model`<br>📍 `core/narrative/cutscenes/models.py` | `InkRunner`, `CutsceneRunner`<br>📍 `core/narrative/ink_runner.py`, `cutscenes/runner.py` | `DialogueSection`, `DialogueBoxView`<br>📍 `presentation/ui/dialogue_section.py` | `CutsceneTimelineView`, `DialogueGraphViewer`<br>📍 `editor/timeline/` |
| **Viewport & Camera** | `CameraConfigModel`, `ViewportConfigModel`<br>📍 `core/viewport/models.py` | `CameraController`, `ViewportManager`<br>📍 `core/viewport/camera_controller.py`, `virtual_resolution.py` | `CameraRenderer`, Parallax Scroll Layering<br>📍 `rendering/camera/`, `rendering/scene/` | `CameraBoundsGizmo`, `ParallaxGuideOverlay`<br>📍 `debug/camera_overlay.py` |
| **UI & Inventory** | `ItemModel`, `InventoryStateModel`<br>📍 `core/inventory/models.py` | `InventoryManager`, `UIStateManager`<br>📍 `core/inventory/manager.py` | `InventorySection`, `ItemSlotView`<br>📍 `presentation/ui/inventory_section.py` | `UILayoutOverlay`, `WidgetBoundsGizmo`<br>📍 `debug/ui_overlay.py`, `editor/gizmos/` |
| **Engine Config** | `WindowConfig`, `ResolutionConfig`<br>📍 `core/config/` | `ConfigManager`<br>📍 `core/config/manager.py` | - | `ConfigEditorPanel`<br>📍 `editor/inspectors/` |

---

### 5. New Documentation Structure (`docs/product/architecture/`)

The previously grown documentation is transitioned into a clean hierarchical system:

```text
docs/product/architecture/
├── README.md                              # Master-Architekturdokument: Systemüberblick, Layer-Regeln, Naming Matrix
├── tech_stack.md                          # Verwendete Technologien, Bibliotheken & Rationale
├── asset_directory.md                     # Asset-Katalog & Asset-Struktur
├── adr/                                   # Architecture Decision Records
│   ├── ADR-001-architectural-separation.md
│   └── ADR-005-package-taxonomy-and-multi-view.md  # [NEU]
└── subsystems/                            # [NEU] Dedizierte Spezifikationen pro Subsystem
    ├── scene_and_scenery.md               # Scene Manager, Layering, Entitäten
    ├── drawables_and_rendering.md         # Drawables, Registries, Renderer-Hierarchie
    ├── navigation_and_movement.md         # Geometrie, Pathfinding, Movement-Controller
    ├── interactions_and_hotspots.md       # Hotspots, Entrances, Action-Dispatching
    ├── narrative_and_cutscenes.md         # Ink Runner, Cutscene Sequencer
    ├── viewport_and_cameras.md            # Virtuelle Auflösung, Scrolling, Parallax
    └── ui_and_inventory.md                # UI Sections, Inventar, Dialoge
```

---

### 6. Functional & Technical Acceptance Criteria

- [x] **1. Decomposition of `core/json/models.py`:**
  - File `core/json/models.py` was completely removed.
  - Models are modularized across subsystems: `core/scene/models.py`, `core/interactions/models.py`, `core/narrative/cutscenes/models.py`, `core/inventory/models.py`.
- [x] **2. Modular Config Decomposition:**
  - `core/config.py` is split into dedicated modules under `core/config/` (`window.py`, `resolution.py`).
- [x] **3. Compliance with Naming Semantics:**
  - All Pydantic classes strictly follow the rules (`*Model` for domain data, `*Config` for parameters).
  - All headless logic classes match their designated roles (`*Manager`, `*Controller`, `*Runner`).
  - All rendering classes conform to `*Renderer` or `*Drawable`.
- [x] **4. 100% Headless Core Boundary:**
  - In `src/pacframework/core/` there exist **0% `arcade` or UI imports**.
- [x] **5. Multi-View & Presentation Decoupling:**
  - `PacGameplayView` and `SceneSection` cleanly placed in `pacframework/presentation/`.
- [x] **6. Restructuring Documentation:**
  - Master `README.md` created under `docs/product/architecture/`.
  - Subsystem documents created under `docs/product/architecture/subsystems/` and legacy docs consolidated.
  - [ADR-005](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md) authored.
- [x] **7. Automated Compliance Verification:**
  - Extension of `tests/compliance/architecture/test_layers.py` with checks for model placement, naming semantics, and layer imports.

---

### 7. Task Structure (Work Packages & Sequence)

```text
┌─────────────────────────────────────────────────────────────┐
│ Phase 1: Architecture Documentation & ADR (Design-Freeze)   │ [COMPLETED]
│ -> Author ADR-005, restructure docs/product/architecture/   │
│    Create Master README.md + subsystems/*.md                │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 2: Guidelines & Compliance Checks (Test-First Guard)  │ [COMPLETED]
│ -> Update layers_module_guideline.md                        │
│ -> Extend test_layers.py with naming & package checks       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 3: Core Refactoring (Models & Config Decomposition)   │ [COMPLETED]
│ -> Decompose core/json/models.py & distribute to subsystems │
│ -> Modularize core/config/ & apply naming semantics         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 4: Rendering & Presentation Import Migration          │ [COMPLETED]
│ -> Migrate imports in rendering/, presentation/ & game/     │
│ -> Move GameplayView & SceneSection to presentation/        │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Phase 5: Validation & QA Gate                               │ [COMPLETED]
│ -> Pass tests & compliance checks via run_qa.py             │
└─────────────────────────────────────────────────────────────┘
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Subsystems Refactoring**
  - [NEW] `src/pacframework/core/scene/models.py`
  - [NEW] `src/pacframework/core/interactions/models.py`
  - [NEW] `src/pacframework/core/narrative/cutscenes/models.py`
  - [NEW] `src/pacframework/core/inventory/models.py`
  - [NEW] `src/pacframework/core/config/window.py`
  - [NEW] `src/pacframework/core/config/resolution.py`
  - [NEW] `src/pacframework/core/config/__init__.py`
  - [DELETE] `src/pacframework/core/json/models.py`
  - [DELETE] `src/pacframework/core/config.py`
  - [NEW] `src/pacframework/presentation/views/gameplay_view.py`
  - [NEW] `src/pacframework/presentation/ui/scene_section.py`
  - [DELETE] `src/pacframework/views/`

#### Documentation & Guidelines
- [x] **Component: Documentation & ADR**
  - [NEW] `docs/product/architecture/README.md`
  - [NEW] `docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md`
  - [NEW] `docs/product/architecture/subsystems/scene_and_scenery.md`
  - [NEW] `docs/product/architecture/subsystems/drawables_and_rendering.md`
  - [NEW] `docs/product/architecture/subsystems/navigation_and_movement.md`
  - [NEW] `docs/product/architecture/subsystems/interactions_and_hotspots.md`
  - [NEW] `docs/product/architecture/subsystems/narrative_and_cutscenes.md`
  - [NEW] `docs/product/architecture/subsystems/viewport_and_cameras.md`
  - [NEW] `docs/product/architecture/subsystems/ui_and_inventory.md`
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md`

#### Test Code Changes
- [x] **Compliance & Functional Tests**
  - [MODIFY] `tests/compliance/architecture/test_layers.py`
  - [NEW] `tests/functional/unit/pacframework/core/scene/test_models.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/` -> 204 passed
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/` -> 17 passed
- [x] **Static Code Analysis:** `poetry run ruff check . && poetry run pyright` -> Passed
- [x] **Coverage Thresholds:** Total Coverage: 92.25% (Threshold > 90%, All modules >= 80%)

### 2. Compliance Check
- [x] Layer boundaries and naming conventions respected.
- [x] No `core/json/models.py` or monolithic `config.py` remains.
- [x] 0% Arcade imports in `src/pacframework/core/`.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (204 passed)
  [PASS]  Coverage Thresholds (Total: 92.25% > 90%)
  [PASS]  Branch Safety Check
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs.
- [ ] Update metadata.
- [ ] Commit and archive.
