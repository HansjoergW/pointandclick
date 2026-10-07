---
id: GDL-LAYERS-MODULE
title: Guidelines for Architectural Layering and Module Separation
type: guideline
status: approved
description: Guidelines for Architectural Layering and Module Separation
tags: [guidelines, engineering, layers, module]
enforcement: [tool, test, agent]
prefix: ARC-LAY
---

# Architectural Layering and Module Separation

## ARC-LAY-001 Reusable Framework vs. Game Application
**Description:** The core point-and-click engine functions must reside in a completely generic `pacframework` package. All game-specific logic, asset configurations, and run scripts must reside in a standalone game project (e.g. `demo_game/`). The framework root contains strictly engine modules and tests with synthetic mock assets (with optional exported schemas in `data/schemas/`).

### Examples
#### Good
> [!TIP]
> Framework package is 100% self-contained in `src/pacframework/`, while the demo adventure game resides in `demo_game/` with its own `pyproject.toml` and assets.
```bash
# Framework root: src/pacframework/, tests/ (optional data/schemas/ for exported schemas)
# Standalone game: demo_game/assets/, demo_game/src/game/, demo_game/pyproject.toml
```

#### Bad
> [!WARNING]
> Storing demo game assets, dialogues, or application code directly in root `src/`, `data/`, or `assets/`.
```bash
# Error: Game assets stored in root data/ or assets/ instead of demo_game/assets/
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-001-C-01 | Ensure `src/pacframework/` contains no hardcoded references to specific game scenes or story files. | Test | tests/compliance/code/test_narrative_rules.py::test_no_hardcoded_game_scenes_or_stories_in_framework |
| ARC-LAY-001-C-02 | Ensure root `src/` and `data/` contain only `pacframework/` and optionally `schemas/` with no game assets in root. | Test | tests/compliance/architecture/test_layers.py |


---

## ARC-LAY-002 Dependency Direction Flow
**Description:** Dependencies must flow downwards (Game -> Framework). Modules in the framework must never import from the game application layer.

### Examples
#### Good
> [!TIP]
> Game main imports from the framework modules to run the loop.
```python
# In src/game/main.py
from pacframework.scene.scene_manager import SceneManager
```

#### Bad
> [!WARNING]
> Framework scene manager imports the game application entry or state.
```python
# In src/pacframework/scene/scene_manager.py
from game.main import GameWindow  # ERROR: Circular dependency / wrong direction
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-002-C-01 | Check that no file under `src/pacframework/` imports from or references `game` or `demo_game`. | Test | tests/compliance/architecture/test_layers.py |
| ARC-LAY-002-C-02 | Check that framework tests under root `tests/` contain no references or imports to `demo_game`. | Test | tests/compliance/architecture/test_layers.py::test_framework_tests_do_not_reference_demo_game |


---

## ARC-LAY-003 Generic Resource Loading
**Description:** The generic `pacframework` must not contain hardcoded paths to game resources (e.g., `data/` folder files). All resources must be loaded dynamically or supplied by the `game` package configuration.

### Examples
#### Good
> [!TIP]
> Resource path is passed as a parameter or loaded from a generic configuration.
```python
# In src/pacframework/navigation/character.py
class Character:
    def __init__(self, config_path: str):
        self.config_path = config_path
```

#### Bad
> [!WARNING]
> Resource path is hardcoded directly to a specific game asset.
```python
# In src/pacframework/navigation/character.py
class Character:
    def __init__(self):
        self.config_path = "data/characters/player.json"
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-003-C-01 | Ensure that no code in `src/pacframework/` has hardcoded references to the game data directories or specific JSON files inside `data/`. | Test | tests/compliance/architecture/test_layers.py::test_framework_has_no_hardcoded_data_paths |

---

## ARC-LAY-004 Separation of Model, Entity, Drawable, and Renderer
**Description:** Visual scene elements and interactive actors must strictly adhere to the 4-tier separation of concerns and naming taxonomy:
1. **Model (`pacframework.core.<subsystem>.models`):** Pure, stateless Pydantic schemas validating deserialized JSON data. Must never import `arcade` or hold mutable runtime rendering states.
2. **Entity (`pacframework.core.<subsystem>.entity`):** Pure kinematics, spatial bounds, speed, waypoints, and ground pivot logic. Must remain decoupled from graphics/UI libraries and be fully testable headless.
3. **Drawable (`pacframework.rendering.drawables`):** Adapters implementing the `Drawable` protocol (`get_ground_pivot()`, `draw()`). Binds Model + Entity together, manages textures/animators and update ticks, and delegates draw calls to Renderers.
4. **Renderer (`pacframework.rendering`):** Pure, stateless drawing utilities executing Arcade/OpenGL draw calls with given textures, coordinates, scales, and matrices. Must never hold game state or kinematics.

### Examples
#### Good
> [!TIP]
> The Model defines data schemas, the Entity manages kinematics headless, the Drawable orchestrates, and the Renderer executes draw calls statelessly.
```python
# 1. Model: In src/pacframework/rendering/drawables/static_image.py (co-located) or core/scene/models.py
class StaticImageDrawingModel(DrawingBaseModel):
    draw_type: Literal["static_img_object"] = "static_img_object"
    image: str
    drawbox: BoundingBox
    ground_offset: int = 0

# 2. Entity: In src/pacframework/core/scene/entity.py (No Arcade imports)
class StaticSceneryEntity(Entity):
    pass

# 3. Drawable: In src/pacframework/rendering/drawables/static_image.py
class StaticImageDrawable(BaseDrawable):
    def __init__(self, model: StaticImageDrawingModel, scene_manager=None):
        self.model = model
        self.entity = StaticSceneryEntity(x=model.drawbox.bottom_left.x, y=model.drawbox.bottom_left.y)
        self._texture = None

    def draw(self) -> None:
        if not self._texture:
            self._texture = arcade.load_texture(self.model.image)
        StaticImageRenderer.draw_texture(self._texture, self.model.drawbox)

# 4. Renderer: In src/pacframework/rendering/static_image_renderer.py
class StaticImageRenderer:
    @staticmethod
    def draw_texture(texture: arcade.Texture, box: BoundingBox) -> None:
        arcade.draw_lrbt_rectangle_textured(box.bottom_left.x, box.top_right.x, box.bottom_left.y, box.top_right.y, texture)
```

#### Bad
> [!WARNING]
> The Pydantic Model or Entity imports Arcade and directly executes rendering and texture management.
```python
# In src/pacframework/core/scene/models.py OR src/pacframework/core/scene/entity.py
import arcade

class StaticImageDrawingModel(BaseModel):
    image: str
    _texture: arcade.Texture | None = None

    def draw(self) -> None:
        # VIOLATION: Model or Entity executing Arcade rendering directly
        arcade.draw_texture_rect(...)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-004-C-01 | Pydantic model source files (`models.py`) and Entity modules (`entity.py`) must not import `arcade` or contain UI rendering side-effects. | Test | tests/compliance/architecture/test_layers.py::test_models_and_entities_have_no_arcade_dependency |
| ARC-LAY-004-C-02 | Concrete Drawables must implement the `Drawable` protocol (`draw()`, `get_ground_pivot()`) and delegate rendering to stateless renderer classes. | Test | tests/compliance/architecture/test_layers.py::test_drawables_implement_protocol_and_delegate_rendering |

---

## ARC-LAY-005 Core Package Decoupling
**Description:** The `pacframework/core` package houses the core business logic, narrative story runner, state managers, and data structures. It must remain completely decoupled from rendering frameworks (e.g., Arcade) and other layers (`rendering/`, `presentation/`).

### Examples
#### Good
> [!TIP]
> Navigation or story logic uses abstract classes or protocols, remaining completely unaware of how graphics are displayed.
```python
# In src/pacframework/core/navigation/pathfinding.py
# Only imports from core geometries
from pacframework.core.navigation.geometry import Point
```

#### Bad
> [!WARNING]
> Core business or movement logic imports arcade classes or depends on the presentation overlay.
```python
# In src/pacframework/core/navigation/pathfinding.py
import arcade # ERROR: core must not import arcade
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-005-C-01 | Verify no file under `src/pacframework/core/` imports `arcade` or anything from `pacframework/rendering/` or `pacframework/presentation/`. | Test | tests/compliance/architecture/test_layers.py::test_framework_internal_dependencies |

---

## ARC-LAY-006 Subsystem Modularization & Prohibition of Monolithic Files
**Description:** Framework subsystems must follow a modular package layout. Data models, configurations, and controllers must reside within their respective subsystem packages (e.g., `core/scene/`, `core/interactions/`, `core/narrative/cutscenes/`, `core/inventory/`). Central monolithic buckets (such as `core/json/models.py` or a monolithic `config.py`) are strictly prohibited.

### Examples
#### Good
> [!TIP]
> Domain models reside directly inside their specialized subsystem folder.
```python
# In src/pacframework/core/interactions/models.py
class HotspotModel(BaseModel): ...

# In src/pacframework/core/scene/models.py
class SceneModel(BaseModel): ...
```

#### Bad
> [!WARNING]
> Placing all unrelated models from across the framework into a single monolithic JSON/models file.
```python
# In src/pacframework/core/json/models.py (FORBIDDEN)
class HotspotModel(BaseModel): ...
class CutsceneStepWalkTo(BaseModel): ...
class SceneModel(BaseModel): ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-006-C-01 | Ensure no monolithic `models.py` or `config.py` exists at the root of `core/json/` or `core/`. | Test | tests/compliance/architecture/test_layers.py::test_no_monolithic_root_models_or_config |

---

## ARC-LAY-007 Semantic Class Naming Suffixes
**Description:** All classes across the framework must follow semantic role suffixes:
- `*Model`: Concrete domain data schemas and serializable JSON models (`SceneModel`, `ItemModel`, `AnimatedSpriteDrawingModel`).
- `*Config`: Parameter profiles and behavioral configuration (`PatrolMovementConfig`, `WindowConfig`, `ResolutionConfig`).
- `*Manager`: Subsystem-level coordinators and state lifecycles (`SceneManager`, `InventoryManager`, `LocalizationManager`).
- `*Controller`: Kinematic or dynamic calculators for individual entity instances (`PatrolMovementController`, `CameraController`).
- `*Runner`: Temporal, narrative, or step sequence players (`InkRunner`, `CutsceneRunner`).
- `*Entity`: Pure headless physical world bodies (`SceneryEntity`, `PlayerCharacterEntity`).
- `*Renderer`: Pure, stateless drawing utilities (`StaticImageRenderer`, `SceneRenderer`).
- `*Drawable`: Scene runtime components binding model + entity to a renderer (`AnimatedSpriteDrawable`, `StaticImageDrawable`).
- `*Overlay`: Diagnostic or debug visualizations (`WalkboxDebugOverlay`, `HotspotDebugOverlay`).
- `*Gizmo`: Interactive editor manipulation tools (`PolygonVertexGizmo`).
- `*Context`: Runtime containers holding references to active engine subsystems (`GameContext`, `CommandContext`).
- `*Event`: Strongly-typed dataclass instances dispatched across subsystems via EventBus (`SceneChangeRequestedEvent`, `GameSavedEvent`).

### Examples
#### Good
> [!TIP]
> Classes use precise role suffixes matching their architectural responsibilities.
```python
class PatrolMovementConfig(BaseModel): ...
class PatrolMovementController(BaseMovementController): ...
class SceneManager: ...
class StaticImageRenderer: ...
```

#### Bad
> [!WARNING]
> Ambiguous class naming or mixing config and data models without standard suffixes.
```python
class PatrolData: ...            # BAD: Ambiguous suffix
class SceneHandler: ...         # BAD: Non-standard coordinator suffix
class StaticImageDrawer: ...    # BAD: Non-standard renderer suffix
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-007-C-01 | Ensure all Pydantic models in `core/` end with `Model` or `Config`. | Test | tests/compliance/architecture/test_layers.py::test_class_naming_conventions |
| ARC-LAY-007-C-02 | Ensure all coordinators and handlers in `core/` end with `Manager`, `Controller`, or `Runner`. | Test | tests/compliance/architecture/test_layers.py::test_class_naming_conventions |
| ARC-LAY-007-C-03 | Ensure all renderers and runtime drawables in `rendering/` end with `Renderer` or `Drawable`. | Test | tests/compliance/architecture/test_layers.py::test_class_naming_conventions |

---

## ARC-LAY-008 CLI Layer Decoupling
**Description:** The `pacframework.cli` package acts as an outer tooling and interface boundary. Engine subsystems (`core`, `presentation`, `rendering`, `testing`) must never import from `pacframework.cli`.

### Examples
#### Good
> [!TIP]
> CLI commands import and invoke core models, configurations, or engine runners.
```python
# In src/pacframework/cli/commands/info.py
from pacframework.core.engine import PACGameConfig
```

#### Bad
> [!WARNING]
> Engine internal packages importing from the CLI interface layer.
```python
# In src/pacframework/core/scene/scene_manager.py
from pacframework.cli.main import cli # ERROR: Core depending on CLI
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-008-C-01 | Verify no file under `core/`, `presentation/`, `rendering/`, or `testing/` imports from `pacframework.cli`. | Test | tests/compliance/architecture/test_layers.py::test_no_internal_imports_from_cli |

---

## ARC-LAY-009 Event-Driven Inter-Subsystem Communication
**Description:** Registry handlers receive a uniform `*Context` providing state queries to core managers, but must initiate cross-subsystem mutations (scene transitions, dialogues, camera moves) exclusively by publishing typed request events on `context.event_bus`. Direct calls to presentation methods or view facades are strictly forbidden.

### Examples
#### Good
> [!TIP]
> Uniform context provides state queries (`scene_manager`), while actions/mutations publish request events on `event_bus`.
```python
# In src/pacframework/core/registries/hotspot_action.py
def _handle_scene_action(*, action_arg: str, context: HotspotActionContext, **kwargs: Any) -> None:
    if context.scene_manager.current_scene_id == action_arg:
        return
    context.event_bus.publish(SceneChangeRequestedEvent(target_scene=action_arg))
```

#### Bad
> [!WARNING]
> Registry handler invoking presentation orchestration methods on context instead of publishing events.
```python
# In src/pacframework/core/registries/hotspot_action.py
def _handle_scene_action(*, action_arg: str, context: HotspotActionContext, **kwargs: Any) -> None:
    context.change_scene(target_scene=action_arg) # ERROR: Direct presentation method invocation
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-009-C-01 | Core action contexts (*Context) must not declare presentation orchestration methods (e.g. change_scene, trigger_dialog_or_knot). | Test | tests/compliance/architecture/test_event_driven_architecture.py::test_no_presentation_methods_on_core_contexts |
| ARC-LAY-009-C-02 | Registry action handlers must emit typed request events on event_bus instead of invoking view methods directly. | Test | tests/compliance/architecture/test_event_driven_architecture.py::test_registry_handlers_publish_events |

---

## ARC-LAY-010 Localization of Framework Events in Core
**Description:** All standard engine and communication events (`*Event` classes) must be defined strictly within the `pacframework.core.events` package (e.g. `core/events/scene.py`, `core/events/camera.py`). Creating `*Event` classes in `presentation/`, `rendering/`, or other outer layers is strictly prohibited. Core events ensure universal availability across all architectural layers without violating Clean Architecture dependency rules (`presentation -> core`).

### Examples
#### Good
> [!TIP]
> Event classes are defined within domain-specific modules in `pacframework.core.events.*`.
```python
# In src/pacframework/core/events/camera.py
from dataclasses import dataclass

@dataclass(frozen=True, kw_only=True)
class CameraZoomRequestedEvent:
    target_zoom: float
    duration: float = 0.5
    target_entity_id: str | None = None
```

#### Bad
> [!WARNING]
> Defining event classes in presentation or rendering layers prevents core systems from publishing or reacting to them without circular or inverted dependencies.
```python
# In src/pacframework/presentation/events/camera_events.py (FORBIDDEN)
from dataclasses import dataclass

@dataclass(frozen=True, kw_only=True)
class CameraZoomRequestedEvent: # ERROR: Events must reside in core.events
    target_zoom: float
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-010-C-01 | All framework `*Event` classes must reside exclusively within `src/pacframework/core/events/`. No `*Event` classes are allowed in `presentation/`, `rendering/`, or `cli/`. | Test | tests/compliance/architecture/test_layers.py::test_events_reside_exclusively_in_core_events |

---

## ARC-LAY-011 Reactive Encapsulation of Event-Consuming Components
**Description:** Classes consuming request events (e.g. `SceneTransitionCoordinator`, `SaveLoadCoordinator`, `NarrativeCoordinator`) must not be called directly for state mutations or command execution from outer classes, sibling coordinators, or UI handlers. All state mutations and subsystem requests must strictly be triggered by publishing typed request events via `event_bus.publish(event=...)`. Direct imperative calls bypass the EventBus pub/sub flow, break 1-to-N extensibility, and violate reactive encapsulation.

**Legitimate Exceptions:**
1. *Instantiation & Dependency Injection:* Factory / Builder instantiating `Coordinator(view=..., event_bus=...)`.
2. *Gameloop Lifecycle Hooks:* Calling deterministic loop ticks `update(delta_time)` or `draw()` directly from the view.
3. *Internal Event Handlers:* The coordinator's own event handler methods delegating internally to its private/protected execution logic.

### Examples
#### Good
> [!TIP]
> Mutations are triggered exclusively by publishing typed request events on the EventBus. Coordinators do not expose public imperative bypasses to sibling components.
```python
# In src/pacframework/presentation/commands/scene_commands.py
class ChangeSceneCommand:
    def execute(self, *, context: CommandContext) -> None:
        context.event_bus.publish(
            event=SceneChangeRequestedEvent(
                target_scene=self.target_scene,
                player_pos=self.player_pos,
            )
        )
```

#### Bad
> [!WARNING]
> Directly invoking mutation methods on a coordinator instance bypasses the EventBus and creates tight coupling.
```python
# Direct method call on coordinator (FORBIDDEN)
class ChangeSceneCommand:
    def execute(self, *, context: CommandContext) -> None:
        context.scene_coordinator.change_scene(target_scene=self.target_scene)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-011-C-01 | No production classes under `src/pacframework/` may invoke coordinator mutation methods (`change_scene`, `save_game`, `load_game`, `trigger_dialog_or_knot`) directly from outside the coordinator class. | Test | tests/compliance/architecture/test_reactive_encapsulation.py::test_no_direct_mutation_calls_on_coordinators |
| ARC-LAY-011-C-02 | Coordinators must not contain defensive fallback branches that bypass the `event_bus` (e.g. `if self.event_bus is None:`). | Test | tests/compliance/architecture/test_reactive_encapsulation.py::test_no_event_bus_bypass_fallbacks_in_coordinators |

---

## ARC-LAY-012 Codebase Index Synchronization
**Description:** All framework modules under `src/pacframework/` must be cataloged in the machine-readable codebase index (`docs/product/architecture/code_index.json`). Whenever framework modules are added, modified, or deleted, the codebase index must be updated (via `scripts/update_code_index.py` or the pre-check in `run_qa.py`) to maintain 100% hash integrity and prevent architectural drift.

### Examples
#### Good
> [!TIP]
> The codebase index is kept synchronized with all framework modules via deterministic tooling.
```bash
poetry run python scripts/update_code_index.py
poetry run pytest tests/compliance/architecture/test_code_index_sync.py
```

#### Bad
> [!WARNING]
> Adding, modifying, or deleting framework modules without synchronizing `docs/product/architecture/code_index.json`.
```bash
# Code modified but code_index.json not updated, causing compliance test failure
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-012-C-01 | Verify `docs/product/architecture/code_index.json` exists and matches disk state and SHA-256 hashes for all framework modules. | Test | tests/compliance/architecture/test_code_index_sync.py |
| ARC-LAY-012-C-02 | Verify `docs/product/architecture/module_map.md` exists and is up-to-date with all packages and subsystems. | Test | tests/compliance/architecture/test_module_map_sync.py |

---

## ARC-LAY-013 Submodule Naming & Private Encapsulation
**Description:** When a source module `<main>.py` is decomposed to adhere to complexity/size thresholds without introducing deeply nested subpackages, extracted parts must reside in the exact same directory and be named `<main>_<subpart>.py` (e.g. `gameplay_view_render_pipeline.py` alongside `gameplay_view.py`).
- The base module `<main>.py` serves as the facade and canonical public interface for the component.
- A submodule `<main>_<subpart>.py` is strictly private to `<main>.py`. No external module in the project may import or invoke `<main>_<subpart>.py` directly.
- The dedicated unit test file `tests/.../test_<main>_<subpart>.py` is the only permitted external importer, ensuring unit testability and test mirroring.

### Examples
#### Good
> [!TIP]
> Submodule `<main>_<subpart>.py` is imported exclusively by `<main>.py` and tested by its mirrored test file.
```python
# In src/pacframework/presentation/views/gameplay_view.py
from pacframework.presentation.views.gameplay_view_render_pipeline import GameplayRenderPipeline

# In tests/functional/unit/pacframework/presentation/views/test_gameplay_view_render_pipeline.py
from pacframework.presentation.views.gameplay_view_render_pipeline import GameplayRenderPipeline
```

#### Bad
> [!WARNING]
> External modules import directly from `<main>_<subpart>.py` bypassing `<main>.py`.
```python
# In src/pacframework/presentation/coordinators/scene_coordinator.py (FORBIDDEN)
from pacframework.presentation.views.gameplay_view_render_pipeline import GameplayRenderPipeline
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-013-C-01 | Verify that no module outside `<main>.py` (and its mirrored unit test) imports `<main>_<subpart>.py`. | Test | tests/compliance/architecture/test_submodule_encapsulation.py::test_submodule_private_encapsulation |

---

## ARC-LAY-014 Bidirectional Dependency Isolation
**Description:** Bidirectional import relations between distinct framework components or subsystems violate acyclic dependency principles and create fragile runtime coupling.
- The sole permitted exception within `src/pacframework/` is between a parent module `<main>.py` and its dedicated private submodule `<main>_<subpart>.py`, provided that the submodule imports `<main>.py` strictly under `if TYPE_CHECKING:` for type annotations.
- All other circular/bidirectional module dependencies across `src/pacframework/` are audited and tracked via automated compliance checks to ensure progressive decoupling.

### Examples
#### Good
> [!TIP]
> Submodule imports parent strictly under `if TYPE_CHECKING:` to eliminate runtime circular imports.
```python
# In src/pacframework/presentation/views/gameplay_view_render_pipeline.py
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.presentation.views.gameplay_view import PACGameplayView
```

#### Bad
> [!WARNING]
> Top-level bidirectional runtime imports between distinct peer modules or submodules.
```python
# In src/pacframework/presentation/views/gameplay_view_render_pipeline.py (FORBIDDEN)
from pacframework.presentation.views.gameplay_view import PACGameplayView # runtime circular dependency
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-014-C-01 | Detect bidirectional imports in `src/pacframework/`, verifying that submodules import parents only under `TYPE_CHECKING`, and reporting external circular dependencies. | Test | tests/compliance/architecture/test_submodule_encapsulation.py::test_bidirectional_dependency_isolation |

---

## ARC-LAY-015 Editor Subsystem Isolation
**Description:** The editor package (`pacframework.editor`) is an authoring tool and must remain strictly decoupled from runtime execution. No production framework layer (`core`, `presentation`, `rendering`, `testing`) or game application layer (`demo_game`) may import from `pacframework.editor`. Only `pacframework.cli` is permitted to import editor views and commands.

### Examples
#### Good
> [!TIP]
> Editor views are imported exclusively by CLI commands or launched as standalone tools.
```python
# In src/pacframework/cli/commands/editor.py
from pacframework.editor.views.scene_editor_view import SceneEditorView
```

#### Bad
> [!WARNING]
> Runtime engine code or games importing from editor packages.
```python
# In src/pacframework/core/scene/scene_manager.py (FORBIDDEN)
from pacframework.editor.state.editor_context import EditorContext
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-015-C-01 | Verify that no framework layer outside `pacframework.cli` and no game project imports from `pacframework.editor`. | Test | tests/compliance/architecture/test_layers_dependencies.py::test_editor_layer_isolation |









