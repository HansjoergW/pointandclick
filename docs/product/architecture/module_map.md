---
id: ARC-MODULE-MAP
title: Architectural Package and Module Map
type: architecture
status: approved
description: Concise high-level orientation map of framework subsystems, designer packages, and primary entrypoints.
tags: [architecture, module-map, orientation, subsystems]
---

# Architectural Package & Module Map

> High-level orientation guide mapping subsystems, architectural layers, and primary entrypoint symbols.
> For detailed AST symbol inspection, use `inspect_ast.py symbol <path> <Symbol>` or `find <symbol>`.

### 1. Framework Core Subsystems (`src/pacframework/core/`)
*Reusable engine state, narrative execution, pathfinding, inventory, and scene logic.*

| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |
| :--- | :--- | :--- |
| [`core`](file:///src/pacframework/core) | Core GameContext runtime container. | `GameContext` |
| [`assets`](file:///src/pacframework/core/assets) | Asset models and database management for pacframework. | `AssetCatalogModel`, `AssetItemModel`, `LPC_CREDITS_CSV_FIELDNAMES`, `LpcCreditEntry` |
| [`audio`](file:///src/pacframework/core/audio) | Audio subsystem package exports. | `ActiveTrackModel`, `ArcadeAudioDriver`, `AttenuationModel`, `AudioBus` |
| [`engine`](file:///src/pacframework/core/engine) | Engine bootstrapping and configuration package. | `AssetConfig`, `AudioConfig`, `ControlsConfig`, `CursorAssetConfig` |
| [`events`](file:///src/pacframework/core/events) | Synchronous, strongly-typed publish/subscribe event bus. | `CameraResetRequestedEvent`, `CameraZoomRequestedEvent`, `ClearSelectedItemRequestedEvent`, `CloseDialogRequestedEvent` |
| [`i18n`](file:///src/pacframework/core/i18n) | i18n and localization core package. | `I18nManifest`, `LanguageInfo`, `LocalizationManager` |
| [`inventory`](file:///src/pacframework/core/inventory) | Inventory package. | `InventoryManager`, `InventoryStateModel`, `ItemModel` |
| [`json`](file:///src/pacframework/core/json) | Universal data file loader (JSON & YAML) and SceneLoader. | `BINARY_IMAGE_EXTENSIONS`, `SCENE_FILE_NAMES`, `SceneBundleInfo`, `SceneLoader` |
| [`narrative`](file:///src/pacframework/core/narrative) | Cutscene Runner — State machine and interpreter for declarative cutscene sequences. | `CameraResolver`, `CutsceneContext`, `CutsceneRunner`, `CutsceneState` |
| [`navigation`](file:///src/pacframework/core/navigation) | Navigation Framework package. | `BoundingBox`, `Dimension`, `Direction`, `PixelBoundingBox` |
| [`controllers`](file:///src/pacframework/core/navigation/controllers) | Navigation movement controllers package. | `BaseMovementConfig`, `DestinationMovementConfig`, `DestinationMovementController`, `EllipseMovementConfig` |
| [`registries`](file:///src/pacframework/core/registries) | Component system base and registries. | `CameraResolver`, `ComponentRegistration`, `ComponentRegistry`, `CutsceneContext` |
| [`savegame`](file:///src/pacframework/core/savegame) | Savegame data models — Strictly typed representations of save state and metadata. | `SaveGameDataModel`, `SaveGameManager`, `SaveMetadataModel` |
| [`scene`](file:///src/pacframework/core/scene) | Base drawing data models for scenes and scenery. | `DrawingBaseModel`, `DrawingModel`, `Entity`, `MovingEntity` |

### 2. Presentation & Rendering (`src/pacframework/presentation/`, `src/pacframework/rendering/`)
*Arcade 3.x gameplay views, UI sections, camera coordinators, shaders, and drawables.*

| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |
| :--- | :--- | :--- |
| [`presentation`](file:///src/pacframework/presentation) | Presentation layer package providing UI, Viewport, and Camera management. | `CameraController`, `ViewportManager`, `ViewportRect` |
| [`commands`](file:///src/pacframework/presentation/commands) | Presentation commands package exposing core protocols, dispatcher and built-in commands. | `ChangeSceneCommand`, `CloseModalDialogCommand`, `CommandContext`, `CommandDispatcher` |
| [`coordinators`](file:///src/pacframework/presentation/coordinators) | Presentation coordinators package exposing scene, audio, save/load and interaction coordinators. | `GameplayAudioCoordinator`, `GameplayViewportCoordinator`, `InteractionCoordinator`, `NarrativeCoordinator` |
| [`ui`](file:///src/pacframework/presentation/ui) | UI Framework package. | `ArcadeGUIElement`, `CursorState`, `CursorUIProtocol`, `DefaultCursorUI` |
| [`views`](file:///src/pacframework/presentation/views) | Views package for PAC Framework presentation layer. | `LoadSlotCallback`, `MainMenuViewFactory`, `MainMenuViewProtocol`, `PACGameplayView` |
| [`rendering`](file:///src/pacframework/rendering) | Rendering package exports for pacframework. | `ObjectRegionModel`, `ObjectSheetManifestModel`, `clear_object_sheet_texture_cache`, `load_static_image_texture` |
| [`animation`](file:///src/pacframework/rendering/animation) | Manifest-based Sprite Sheet — Parser and texture supplier for custom JSON-defined layout spritesheets. | `AnimationAction`, `Direction`, `ManifestSpriteSheet`, `ResolvedSpriteVisuals` |
| [`drawables`](file:///src/pacframework/rendering/drawables) | Drawables rendering package. | `AnimatedSpriteDrawable`, `AnimatedSpriteDrawingModel`, `BaseDrawable`, `MovingImageDrawable` |

### 3. Builders, CLI & Infrastructure (`src/pacframework/`)
*Dependency injection builders, command-line interfaces, and test harness mocks.*

| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |
| :--- | :--- | :--- |
| [`builder`](file:///src/pacframework/builder) | Builder package providing builders for context, UI components, and game environments. | `GameContextBuilder`, `GameEnvironmentBuilder`, `GameUIBuilder` |
| [`testing`](file:///src/pacframework/testing) | Testing utilities and validation helpers for PACFramework and game implementations. | `PACComplianceFile`, `PACComplianceItem`, `PACContentAdvisoryWarning`, `check_content_file_size_advisories` |

### 4. Scene Designer Tooling (`src/pacdesigner/`)
*Standalone PySide6 visual editor for scenes, walkboxes, and interactive hotspots.*

| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |
| :--- | :--- | :--- |
| [`pacdesigner`](file:///src/pacdesigner) | Entry point and application lifecycle for pacdesigner. | `main` |
| [`app`](file:///src/pacdesigner/app) | Application shell and window management for pacdesigner. | `IconProvider`, `LayoutManager`, `MainWindow`, `MainWindowFileActions` |
| [`canvaspane`](file:///src/pacdesigner/canvaspane) | Scene Designer autonomous 3-pane canvas architecture package. | `BoundedElement`, `CanvasElement`, `CanvasMouseEvent`, `CanvasPane` |
| [`drawing`](file:///src/pacdesigner/canvaspane/drawing) | Concrete visual drawing strategies for the scene designer canvas. | `AnimatedDrawing`, `StaticDrawing` |
| [`elements`](file:///src/pacdesigner/canvaspane/elements) | Concrete canvas elements for the scene designer canvas. | `BackgroundElement`, `DrawableElement`, `ForegroundElement`, `HotspotElement` |
| [`panes`](file:///src/pacdesigner/canvaspane/panes) | Base canvas panes implementing the CanvasPane protocol. | `EditorPane`, `GamePane`, `GuidePane` |
| [`projection`](file:///src/pacdesigner/canvaspane/projection) | Projection submodules for converting scene data models into canvas elements. | `create_drawable_element`, `create_player_element`, `project_geometry_elements` |
| [`registries`](file:///src/pacdesigner/canvaspane/registries) | Canvas projection strategies and registries package. | `DrawingProjectorCallable`, `MovementTrajectoryProjectorCallable`, `create_projected_drawing`, `create_projected_movement_gizmo` |
| [`commands`](file:///src/pacdesigner/commands) | Base command wrapper inheriting from PySide6 QUndoCommand. | `AddHotspotActionCommand`, `AddHotspotCommand`, `AddStaticAudioEmitterCommand`, `AddWalkboxCommand` |
| [`cutscene`](file:///src/pacdesigner/cutscene) | Cutscene authoring and choreography preview subsystem for pacdesigner. | `CutscenePreviewPlayer`, `CutsceneSequencerModel`, `CutsceneSequencerPanel`, `DialogCallout` |
| [`dialogs`](file:///src/pacdesigner/dialogs) | Package exports for scoped asset picker dialogs. | `AssetSelection`, `AudioPreviewPicker`, `NewSceneDialog`, `ScopedAssetPicker` |
| [`hierarchy`](file:///src/pacdesigner/hierarchy) | Hierarchy tree components for pacdesigner. | `AddDrawingDialog`, `SceneTreeModel`, `SceneTreeView`, `TreeBuilder` |
| [`inspector`](file:///src/pacdesigner/inspector) | Property inspector components for pacdesigner. | `InspectorDoubleSpinBox`, `InspectorSpinBox` |
| [`environment`](file:///src/pacdesigner/inspector/environment) | Package exports for environment property inspectors. | `AudioInspector`, `EnvironmentInspector`, `SceneEnvironmentInspector`, `StaticAudioEmitterInspector` |
| [`movement`](file:///src/pacdesigner/inspector/movement) | Movement inspector subsystem for pacdesigner. | `EllipseMovementSection`, `MovementInspectorRegistry`, `PatrolMovementSection`, `default_movement_inspector_registry` |
| [`player`](file:///src/pacdesigner/inspector/player) | Package exports for player and entrances property inspectors. | `EntrancesInspector`, `PlayerInspector` |
| [`preview`](file:///src/pacdesigner/preview) | Preview package for pacdesigner. | `PreviewConfigModel`, `PreviewStateBuilder`, `RunConfigurationDialog`, `SubprocessPreviewRunner` |
| [`sprite_creator`](file:///src/pacdesigner/sprite_creator) | LPC Sprite Creator package for PacDesigner. | `LpcSpriteCreatorDialog` |
| [`state`](file:///src/pacdesigner/state) | State and Document model for pacdesigner. | `CameraConfigModel`, `CustomYamlDumper`, `CutsceneMutator`, `DiskChangeWatcher` |

### 5. Testing & Verification Alignment
- **Unit Tests:** Strictly mirror source files 1:1 (`tests/functional/unit/<pkg>/test_<mod>.py`).
- **Compliance Rules:** Query rules via `inspect_ast.py tests <RULE-ID>`.
- **Fast Pre-Flight:** Validate typing, linting, and formatting via `run_qa.py --preflight`.
