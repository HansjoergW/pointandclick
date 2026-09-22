---
id: ARC-README
title: Readme
type: architecture
status: approved
description: Architecture specification for Readme.
tags: [architecture, subsystem, readme]
---

# Engine Architecture Overview & Subsystem Taxonomy

This document serves as the central entry point into the architecture of the Point & Click Engine (`pacframework`).

---

## 1. Layer-First Clean Architecture

The framework is organized into 5 strict horizontal layers with downward-only dependency flow:

```mermaid
graph TD
    Game["Game Application: src/game/"] --> Presentation["Presentation Layer: pacframework/presentation/"]
    Game --> Rendering["Rendering Layer: pacframework/rendering/"]
    Game --> Core["Core Layer: pacframework/core/ - 100% Headless"]
    
    Presentation --> Rendering
    Presentation --> Core
    
    Rendering --> Core
    
    Debug["Debug Layer: pacframework/debug/"] --> Core
    Editor["Editor Layer: pacframework/editor/"] --> Core
```

### Layer Definitions:
1. **`pacframework/core/` (Layer 1 - 100% Headless):**
   - Contains all Pydantic data models (`*Model`), configuration profiles (`*Config`), mathematical geometry, kinematics (`*Entity`), and pure control flows (`*Manager`, `*Controller`, `*Runner`).
   - **Rule:** 0% imports of `arcade` or UI libraries.
2. **`pacframework/rendering/` (Layer 2 - Graphics & Textures):**
   - Manages textures, sprites, animations, and executes Arcade/OpenGL draw calls (`*Renderer`, `*Drawable`).
3. **`pacframework/presentation/` (Layer 3 - Views & UI):**
   - Orchestrates game screens (`arcade.View`) and modal user interfaces (`arcade.Section`).
4. **`pacframework/debug/` (Layer 4 - Diagnostics):**
   - Passive diagnostic overlays (`*Overlay`) for walkboxes, hitboxes, pivots, and paths.
5. **`pacframework/editor/` (Layer 5 - Tooling):**
   - Visual editors and interactive manipulators (`*Gizmo`) for scene creation.

### 1.1 Package and Module Structure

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
│   │   ├── camera_controller.py          # Logical Camera Tracking, Bounds, Smooth Lerp
│   │   └── virtual_resolution.py         # Coordinate Transformation (World <-> Virtual Screen)
│   ├── i18n/                             # Subsystem: Internationalization
│   │   ├── models.py                     # LanguageInfo, I18nManifest
│   │   └── localization_manager.py       # LocalizationManager
│   ├── engine/                           # Subsystem: Engine Bootstrapping & Game App Config
│   │   ├── game_config.py                # PACGameConfig (Game App Setup, Paths, Defaults)
│   │   ├── window.py                     # WindowConfig (Window Bounds, Title, Fullscreen)
│   │   └── resolution.py                 # ResolutionConfig (Virtual Canvas Scaling)
│   └── components/                       # Core Infrastructure
│       └── registry.py                   # ComponentRegistry
│
├── rendering/                            # [LAYER 2] Arcade Graphics, Textures & Drawables
│   ├── drawables/                        # Extensible Drawable Plugins (Co-Located Model + Logic)
│   │   ├── registry.py                   # ComponentRegistration for Drawables
│   │   ├── base.py                       # DrawingBaseModel (Base) + BaseDrawable
│   │   ├── animated_sprite.py            # AnimatedSpriteDrawingModel + AnimatedSpriteDrawable
│   │   ├── static_image.py               # StaticImageDrawingModel + StaticImageDrawable
│   │   └── moving_image.py               # MovingImageDrawingModel + MovingImageDrawable
│   ├── scene/                            # Scene & Layer Renderers
│   │   ├── scene_renderer.py             # Parallax & Scene Composite Rendering
│   │   └── layer_renderer.py             # Layer Drawing Execution
│   ├── animation/                        # Sprite & Frame Animations
│   │   └── lpc.py                        # Spritesheet & Texture Slicing
│   └── camera/                           # Arcade Camera Binding
│       └── camera_renderer.py            # Viewport & Arcade Camera Matrix Application
│
├── presentation/                         # [LAYER 3] Arcade Views, UI Sections & Inputs
│   ├── views/
│   │   └── gameplay_view.py              # PACGameplayView (View Orchestration)
│   └── ui/
│       ├── dialogue_section.py           # Dialogue UI Box (Arcade.Section)
│       ├── inventory_section.py          # Inventory Bar (Arcade.Section)
│       └── scene_section.py              # Scene Layer & Interaction Section (Arcade.Section)
│
├── debug/                                # [LAYER 4] Runtime Diagnostics & Overlays
│   ├── walkbox_overlay.py                # Visualization of Walkable Polygons & Obstacles
│   ├── hotspot_overlay.py                # Visualization of Hotspots & Walk-To Points
│   └── entity_bounds_overlay.py          # Visualization of Hitboxes, Pivots & Footprints
│
└── editor/                               # [LAYER 5] (Future) Visual Tooling / GUI
    ├── gizmos/                           # Interactive Handles for Polygons, Walkboxes & Entrances
    ├── inspectors/                       # Dynamic Property Inspectors from Pydantic Schemas
    └── scene_editor_view.py              # Dedicated Arcade.View for Visual Scene Editor
```

---

## 2. Subsystem Matrix & Naming Conventions

Each subsystem is reflected across layers with clear semantic roles:

| Subsystem | Model / Config (`pacframework.core.*`) | Logic / Controller / Entity (`pacframework.core.*`) | Game View & Renderer (`pacframework.rendering.*`, `presentation.*`) | Debug & Editor (`pacframework.debug.*`, `editor.*`) |
| :--- | :--- | :--- | :--- | :--- |
| **[Scene & Scenery](subsystems/scene_and_scenery.md)** | `SceneModel`, `SceneryModel`, `SceneryLayerModel`, `PerspectiveScalingModel` | `SceneManager`, `Scene`, `SceneryEntity` | `SceneRenderer`, `LayerRenderer`, `PacGameplayView` | `SceneDebugOverlay`, `SceneEditorView` |
| **[Drawables & Rendering](subsystems/drawables_and_rendering.md)** | `DrawingBaseModel` (Plugins: `AnimatedSpriteDrawingModel`, `StaticImageDrawingModel`) | Entity Kinematics & State (integrated in Drawable) | `*Drawable`, `*Renderer` | `DrawboxGizmo`, `PivotGizmo` |
| **[Navigation & Movement](subsystems/navigation_and_movement.md)** | `*MovementConfig` (`PatrolMovementConfig`, `EllipseMovementConfig`), `Point`, `Polygon`, `BoundingBox` | `*MovementController` (`PatrolMovementController`, `EllipseMovementController`), `Pathfinder` | Viewport Movement | `WalkboxDebugOverlay`, `NavMeshGizmo` |
| **[Interactions & Hotspots](subsystems/interactions_and_hotspots.md)** | `HotspotModel`, `EntranceModel` | `HotspotController`, `InteractionManager` | `HotspotCursorView`, `InteractionFeedbackView` | `HotspotPolygonGizmo`, `WalkToPointGizmo` |
| **[Narrative & Cutscenes](subsystems/narrative_and_cutscenes.md)** | `CutsceneModel`, `CutsceneStep*Model` | `InkRunner`, `CutsceneRunner` | `DialogueSection`, `DialogueBoxView` | `CutsceneTimelineView` |
| **[Viewport & Cameras](subsystems/viewport_and_cameras.md)** | `CameraConfigModel`, `ViewportConfigModel` | `CameraController`, `ViewportManager` | `CameraRenderer`, Parallax Scroll Layering | `CameraBoundsGizmo`, `ParallaxGuideOverlay` |
| **[UI & Inventory](subsystems/ui_and_inventory.md)** | `ItemModel`, `InventoryStateModel` | `InventoryManager`, `UIStateManager` | `InventorySection`, `ItemSlotView` | `UILayoutOverlay`, `WidgetBoundsGizmo` |
| **[Save & Load](subsystems/save_and_load.md)** | `SaveGameData`, `SaveMetadata` | `SaveGameManager` | `SaveLoadCoordinator`, `SaveLoadModalUI` | - |
| **[EventBus & Messaging](subsystems/event_bus.md)** | `*RequestedEvent`, `*Event` Dataclasses | `EventBus` | Coordinators, View Handlers | - |
| **Engine Config** | `WindowConfig`, `ResolutionConfig` | `ConfigManager` | - | `ConfigEditorPanel` |

### 2.1 Semantic Naming Rules & Class Suffixes

To avoid ambiguity, consistent rules apply across the entire framework for all class suffixes:

#### A. Data Models & Configurations (Pydantic / Datastructures)
* **`*Model` (Domain & Scene Data):**
  - **Meaning:** Represents **concrete data structures**, entities, or serialized contents from JSON files.
  - **Examples:** `SceneModel`, `HotspotModel`, `ItemModel`, `AnimatedSpriteDrawingModel`.
* **`*Config` (Parameters & Behavioral Profiles):**
  - **Meaning:** Represents **static parameters, settings, or behavioral profiles** that define the *how*.
  - **Examples:** `PatrolMovementConfig`, `EllipseMovementConfig`, `WindowConfig`, `ResolutionConfig`.

#### B. Logic, State & Coordinators (Headless Core)
* **`*Manager` (Global / Subsystem State & Lifecycle):**
  - **Meaning:** Manages collections of entities, handles state transitions, loading/unloading, and the subsystem as a whole (singleton-like or scoped per scene).
  - **Examples:** `SceneManager` (scene change, state), `InventoryManager` (player inventory), `I18nManager` (language selection).
* **`*Controller` (Entity-Bound Kinematics & Instance Control):**
  - **Meaning:** Controls dynamic behavior, calculations, or kinematics of a **single instance / entity** per tick (`update(dt)`).
  - **Examples:** `PatrolMovementController` (drives an NPC along a path), `CameraController` (manages the virtual camera).
* **`*Runner` (Sequence & Narrative Execution):**
  - **Meaning:** Controls **temporal, narrative, or linear progressions** with state transitions over time (Ink knots, cutscene steps).
  - **Examples:** `InkRunner` (story knots), `CutsceneRunner` (cutscene timeline player).
* **`*Entity` (Pure Kinematics & Geometry):**
  - **Meaning:** Represents a physical body in the game world (position, velocity, bounding box, pivot) without any graphics dependency.
  - **Examples:** `SceneryEntity`, `CharacterEntity`.

#### C. Graphics & Presentation (Rendering Layer)
* **`*Renderer` (Static / Stateless Drawing Routines):**
  - **Meaning:** Pure graphics utility. Executes concrete Arcade/OpenGL draw calls without holding gameplay state.
  - **Examples:** `StaticImageRenderer`, `SceneRenderer`, `LayerRenderer`, `CameraRenderer`.
* **`*Drawable` (Runtime Component / Bridge):**
  - **Meaning:** The connecting link in the game scene. Holds the Pydantic model (`*DrawingModel`), the logical `*Entity`, loads textures/sprites, and delegates draw calls to the `*Renderer`.
  - **Examples:** `AnimatedSpriteDrawable`, `StaticImageDrawable`, `MovingImageDrawable`.

#### D. Diagnostics & Editor (Debug / Tooling)
* **`*Overlay` (Passive In-Game Visualization):**
  - **Meaning:** Renders diagnostic graphics (walkbox edges, hitboxes, pivots) over the running Game View.
  - **Examples:** `WalkboxDebugOverlay`, `HotspotDebugOverlay`, `EntityBoundsDebugOverlay`.
* **`*Gizmo` / `*EditorView` (Interactive Editor Tools):**
  - **Meaning:** Interactive manipulators (handles, vertex editors) and dedicated editor views.
  - **Examples:** `PolygonVertexGizmo`, `SceneEditorView`.

---

## 3. Subsystem Specifications

Detailed specifications for individual subsystems are located under `subsystems/`:
* [Scene & Scenery](subsystems/scene_and_scenery.md)
* [Drawables & Rendering](subsystems/drawables_and_rendering.md)
* [Navigation & Movement](subsystems/navigation_and_movement.md)
* [Interactions & Hotspots](subsystems/interactions_and_hotspots.md)
* [Narrative & Cutscenes](subsystems/narrative_and_cutscenes.md)
* [Viewport & Cameras](subsystems/viewport_and_cameras.md)
* [UI & Inventory](subsystems/ui_and_inventory.md)
* [Engine Bootstrapping & Game Assets](subsystems/engine_config_and_assets.md)

---

## 4. Architecture Decision Records (ADRs)
* [ADR-001: Architectural Separation](adr/ADR-001-architectural-separation.md)
* [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](adr/ADR-005-package-taxonomy-and-multi-view.md)
