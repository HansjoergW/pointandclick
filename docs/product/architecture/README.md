---
id: ARC-README
title: Readme
type: architecture
status: approved
description: Architecture specification for Readme.
tags: [architecture, subsystem, readme]
---

# Engine Architecture Overview & Subsystem Taxonomy

Dieses Dokument bildet den zentralen Einstiegspunkt in die Architektur der Point-and-Click Engine (`pacframework`).

---

## 1. Schichten-Architektur (Layer-First Clean Architecture)

Das Framework ist in 5 strikte horizontale Schichten unterteilt, die Abhängigkeiten ausschließlich nach unten erlauben:

```mermaid
graph TD
    Game[Game Application: src/game/] --> Presentation[Presentation Layer: pacframework/presentation/]
    Game --> Rendering[Rendering Layer: pacframework/rendering/]
    Game --> Core[Core Layer: pacframework/core/ - 100% Headless]
    
    Presentation --> Rendering
    Presentation --> Core
    
    Rendering --> Core
    
    Debug[Debug Layer: pacframework/debug/] --> Core
    Editor[Editor Layer: pacframework/editor/] --> Core
```

### Schichten-Definitionen:
1. **`pacframework/core/` (Schicht 1 - 100% Headless):**
   - Enthält alle Pydantic-Datenmodelle (`*Model`), Parameterprofile (`*Config`), mathematische Geometrien, Kinematik (`*Entity`) und reine Ablaufsteuerungen (`*Manager`, `*Controller`, `*Runner`).
   - **Regel:** 0% Importe von `arcade` oder UI-Bibliotheken.
2. **`pacframework/rendering/` (Schicht 2 - Grafik & Texturen):**
   - Verwaltet Texturen, Sprites, Animationen und führt Arcade/OpenGL-Draw-Calls aus (`*Renderer`, `*Drawable`).
3. **`pacframework/presentation/` (Schicht 3 - Views & UI):**
   - Orchestriert Spielbildschirme (`arcade.View`) und modale Benutzeroberflächen (`arcade.Section`).
4. **`pacframework/debug/` (Schicht 4 - Diagnose):**
   - Passive Diagnose-Overlays (`*Overlay`) für Walkboxen, Hitboxen, Pivots und Pfade.
5. **`pacframework/editor/` (Schicht 5 - Tooling):**
   - Visuelle Editoren und interaktive Manipulatoren (`*Gizmo`) zur Szenenerstellung.

### 1.1 Package- und Modul-Struktur

```text
src/pacframework/
│
├── core/                                 # [SCHICHT 1] 100% Headless, Pydantic & Logik (0% Arcade-Imports)
│   ├── scene/                            # Subsystem: Scene & Scenery State
│   │   ├── models.py                     # SceneModel, SceneryModel, SceneryLayerModel, PerspectiveScalingModel
│   │   ├── entity.py                     # SceneryEntity, BaseEntity (Position, Kinematik)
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
│   │   ├── camera_controller.py          # Logische Kameraführung, Bounds, Smooth Lerp
│   │   └── virtual_resolution.py         # Koordinaten-Transformation (World <-> Virtual Screen)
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
├── rendering/                            # [SCHICHT 2] Arcade Graphics, Textures & Drawables
│   ├── drawables/                        # Extensible Drawable Plugins (Co-Located Model + Logic)
│   │   ├── registry.py                   # ComponentRegistration für Drawables
│   │   ├── base.py                       # DrawingBaseModel (Basis) + BaseDrawable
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
├── presentation/                         # [SCHICHT 3] Arcade Views, UI Sections & Inputs
│   ├── views/
│   │   └── gameplay_view.py              # PACGameplayView (View Orchestration)
│   └── ui/
│       ├── dialogue_section.py           # Dialogue UI Box (Arcade.Section)
│       ├── inventory_section.py          # Inventory Bar (Arcade.Section)
│       └── scene_section.py              # Scene Layer & Interaction Section (Arcade.Section)
│
├── debug/                                # [SCHICHT 4] Runtime Diagnostics & Overlays
│   ├── walkbox_overlay.py                # Visualisierung begehbarer Polygone & Hindernisse
│   ├── hotspot_overlay.py                # Visualisierung von Hotspots & Walk-To-Punkten
│   └── entity_bounds_overlay.py          # Visualisierung von Hitboxen, Pivots & Footprints
│
└── editor/                               # [SCHICHT 5] (Zukunft) Visuelles Tooling / GUI
    ├── gizmos/                           # Interaktive Ziehpunkte für Polygone, Walkboxen & Entrances
    ├── inspectors/                       # Dynamische Eigenschafts-Inspektoren aus Pydantic Schemas
    └── scene_editor_view.py              # Eigene Arcade.View für den visuellen Szeneneditor
```

---

## 2. Subsystem-Matrix & Namenskonventionen

Jedes Subsystem spiegelt sich in den Schichten mit klaren semantischen Rollen wider:

| Subsystem | Model / Config (`pacframework.core.*`) | Logic / Controller / Entity (`pacframework.core.*`) | Game View & Renderer (`pacframework.rendering.*`, `presentation.*`) | Debug & Editor (`pacframework.debug.*`, `editor.*`) |
| :--- | :--- | :--- | :--- | :--- |
| **[Scene & Scenery](subsystems/scene_and_scenery.md)** | `SceneModel`, `SceneryModel`, `SceneryLayerModel`, `PerspectiveScalingModel` | `SceneManager`, `Scene`, `SceneryEntity` | `SceneRenderer`, `LayerRenderer`, `PacGameplayView` | `SceneDebugOverlay`, `SceneEditorView` |
| **[Drawables & Rendering](subsystems/drawables_and_rendering.md)** | `DrawingBaseModel` (Plugins: `AnimatedSpriteDrawingModel`, `StaticImageDrawingModel`) | Entity Kinematik & State (im Drawable integriert) | `*Drawable`, `*Renderer` | `DrawboxGizmo`, `PivotGizmo` |
| **[Navigation & Movement](subsystems/navigation_and_movement.md)** | `*MovementConfig` (`PatrolMovementConfig`, `EllipseMovementConfig`), `Point`, `Polygon`, `BoundingBox` | `*MovementController` (`PatrolMovementController`, `EllipseMovementController`), `Pathfinder` | Viewport-Bewegung | `WalkboxDebugOverlay`, `NavMeshGizmo` |
| **[Interactions & Hotspots](subsystems/interactions_and_hotspots.md)** | `HotspotModel`, `EntranceModel` | `HotspotController`, `InteractionManager` | `HotspotCursorView`, `InteractionFeedbackView` | `HotspotPolygonGizmo`, `WalkToPointGizmo` |
| **[Narrative & Cutscenes](subsystems/narrative_and_cutscenes.md)** | `CutsceneModel`, `CutsceneStep*Model` | `InkRunner`, `CutsceneRunner` | `DialogueSection`, `DialogueBoxView` | `CutsceneTimelineView` |
| **[Viewport & Cameras](subsystems/viewport_and_cameras.md)** | `CameraConfigModel`, `ViewportConfigModel` | `CameraController`, `ViewportManager` | `CameraRenderer`, Parallax Scroll Layering | `CameraBoundsGizmo`, `ParallaxGuideOverlay` |
| **[UI & Inventory](subsystems/ui_and_inventory.md)** | `ItemModel`, `InventoryStateModel` | `InventoryManager`, `UIStateManager` | `InventorySection`, `ItemSlotView` | `UILayoutOverlay`, `WidgetBoundsGizmo` |
| **[Save & Load](subsystems/save_and_load.md)** | `SaveGameData`, `SaveMetadata` | `SaveGameManager` | `SaveLoadCoordinator`, `SaveLoadModalUI` | - |
| **[EventBus & Messaging](subsystems/event_bus.md)** | `*RequestedEvent`, `*Event` Dataclasses | `EventBus` | Coordinators, View Handlers | - |
| **Engine Config** | `WindowConfig`, `ResolutionConfig` | `ConfigManager` | - | `ConfigEditorPanel` |

### 2.1 Semantische Namensregeln & Klassensuffixe

Zur Vermeidung von Ambiguität gelten im gesamten Framework verbindliche Regeln für alle Klassensuffixe:

#### A. Datenmodelle & Konfigurationen (Pydantic / Datastructures)
* **`*Model` (Domänen- & Szenendaten):**
  - **Bedeutung:** Repräsentiert **konkrete Datenstrukturen**, Entitäten oder serialisierte Inhalte aus JSON-Dateien.
  - **Beispiele:** `SceneModel`, `HotspotModel`, `ItemModel`, `AnimatedSpriteDrawingModel`.
* **`*Config` (Parameter & Verhaltensprofile):**
  - **Bedeutung:** Repräsentiert **statische Parameter, Einstellungen oder Verhaltensprofile**, die das *Wie* steuern.
  - **Beispiele:** `PatrolMovementConfig`, `EllipseMovementConfig`, `WindowConfig`, `ResolutionConfig`.

#### B. Logik, State & Koordinatoren (Headless Core)
* **`*Manager` (Globaler / Subsystem-Zustand & Lebenszyklus):**
  - **Bedeutung:** Verwaltet Sammlungen von Entitäten, kümmert sich um State-Transitions, Laden/Entladen und das Subsystem als Ganzes (Singleton-ähnlich oder Scoped pro Szene).
  - **Beispiele:** `SceneManager` (Szenenwechsel, State), `InventoryManager` (Spielerinventar), `I18nManager` (Sprachwechsel).
* **`*Controller` (Entitätsbezogene Kinematik & Einzelfall-Steuerung):**
  - **Bedeutung:** Steuert das dynamische Verhalten, Berechnungen oder die Kinematik einer **einzelnen Instanz / Entität** pro Tick (`update(dt)`).
  - **Beispiele:** `PatrolMovementController` (steuert einen NPC entlang eines Pfads), `CameraController` (führt die virtuelle Kamera).
* **`*Runner` (Sequenz- & Story-Ablaufsteuerung):**
  - **Bedeutung:** Steuert **temporale, narrative oder lineare Abläufe** mit Zustandsübergängen über Zeit (Ink-Knoten, Cutscene-Schritte).
  - **Beispiele:** `InkRunner` (Story-Knoten), `CutsceneRunner` (Cutscene-Timeline-Player).
* **`*Entity` (Reine Kinematik & Geometrie):**
  - **Bedeutung:** Repräsentiert einen physischen Körper in der Welt (Position, Geschwindigkeit, BoundingBox, Pivot) ohne jede Grafik-Abhängigkeit.
  - **Beispiele:** `SceneryEntity`, `CharacterEntity`.

#### C. Grafik & Darstellung (Rendering Layer)
* **`*Renderer` (Statische / Zustandlose Zeichenroutinen):**
  - **Bedeutung:** Reines Grafik-Utility. Führt konkrete Arcade/OpenGL-Draw-Calls aus. Hält keinen Gameplay-State.
  - **Beispiele:** `StaticImageRenderer`, `SceneRenderer`, `LayerRenderer`, `CameraRenderer`.
* **`*Drawable` (Laufzeit-Komponente / Brücke):**
  - **Bedeutung:** Das bindende Glied in der Spielszene. Hält das Pydantic-Modell (`*DrawingModel`), die logische `*Entity`, lädt Texturen/Sprites und delegiert den Draw-Call an den `*Renderer`.
  - **Beispiele:** `AnimatedSpriteDrawable`, `StaticImageDrawable`, `MovingImageDrawable`.

#### D. Diagnose & Editor (Debug / Tooling)
* **`*Overlay` (Passive Visualisierung im laufenden Spiel):**
  - **Bedeutung:** Zeichnet Diagnose-Grafiken (Walkbox-Kanten, Hitboxen, Pivots) über die laufende Game View.
  - **Beispiele:** `WalkboxDebugOverlay`, `HotspotDebugOverlay`, `EntityBoundsDebugOverlay`.
* **`*Gizmo` / `*EditorView` (Interaktive Werkzeuge für den Editor):**
  - **Bedeutung:** Interaktive Manipulatoren (Ziehpunkte, Vertex-Editoren) und dedizierte Editor-Ansichten.
  - **Beispiele:** `PolygonVertexGizmo`, `SceneEditorView`.

---

## 3. Subsystem-Spezifikationen

Detaillierte Beschreibungen der einzelnen Subsysteme befinden sich in dedizierten Dokumenten unter `subsystems/`:
* [Scene & Scenery](subsystems/scene_and_scenery.md)
* [Drawables & Rendering](subsystems/drawables_and_rendering.md)
* [Navigation & Movement](subsystems/navigation_and_movement.md)
* [Interactions & Hotspots](subsystems/interactions_and_hotspots.md)
* [Narrative & Cutscenes](subsystems/narrative_and_cutscenes.md)
* [Viewport & Cameras](subsystems/viewport_and_cameras.md)
* [UI & Inventory](subsystems/ui_and_inventory.md)
* [Engine Bootstrapping & Game Assets](subsystems/engine_config_and_assets.md)

---

## 4. Architekturentscheidungen (ADRs)
* [ADR-001: Architectural Separation](adr/ADR-001-architectural-separation.md)
* [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](adr/ADR-005-package-taxonomy-and-multi-view.md)
