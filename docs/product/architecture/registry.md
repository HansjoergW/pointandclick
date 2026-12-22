---
id: ARC-REGISTRY
title: Registry
type: architecture
status: approved
description: Architecture specification for framework registries.
tags: [architecture, subsystem, registry]
---

# Component & Event Registry Architecture & Extensibility

## 1. Overview & Motivation

The Point & Click Engine framework (`pacframework`) uses the **Registry Pattern** under `pacframework.core.registries` to decouple the core engine loop, scene loader, and presentation views from concrete component and event implementations.

Instead of hardcoding supported visual elements, movement patterns, or narrative story events via `if/elif` branches, the engine provides central registries. This enables:
- **Zero-Modification Extensibility:** Game developers and plugins can register custom movement controllers, drawables, and narrative events from `src/game/` without altering engine code in `src/pacframework/`.
- **Co-Location of Models & Logic:** Each component pairs its JSON schema (Pydantic configuration model) with its runtime execution logic (Controller / Renderer / Handler).
- **Type-Safe Polymorphic Deserialization & Event Dispatching:** Scene JSON definitions and Ink narrative script tags automatically dispatch to the registered handlers at runtime.

---

## 2. Core Architecture & Mechanisms

### 2.1 ComponentRegistry Infrastructure (`pacframework.core.registries.registry`)

The generic `ComponentRegistry[TConfig, TComponent]` manages the mapping between:
1. **Type Discriminator (`type_name`):** String identifier in JSON data (e.g., `"patrol"`, `"static_img_object"`).
2. **Configuration Model (`TConfig`):** Pydantic `BaseModel` subclass defining configuration fields.
3. **Factory / Component Class (`TComponent`):** Callable or class instantiating the runtime object.

```mermaid
graph LR
    subgraph JSON_Data ["Scene JSON Definition"]
        RawJSON["{ 'type': 'custom_type', ... }"]
    end

    subgraph Registry_Subsystem ["ComponentRegistry"]
        RegValidator["BeforeValidator (parse_config)"]
        RegistryMap["Registry Map (type_name -> Model + Factory)"]
        CreateInst["registry.create(model, **kwargs)"]
    end

    subgraph Runtime_Instance ["Engine Runtime"]
        ParsedModel["Pydantic Config Model"]
        RuntimeComp["Runtime Component (Controller / Renderer)"]
    end

    RawJSON --> RegValidator
    RegValidator --> RegistryMap
    RegistryMap --> ParsedModel
    ParsedModel --> CreateInst
    CreateInst --> RuntimeComp
```

### 2.2 Registration API

Components and event handlers can be registered using the `@register_*` decorator or directly via method call:

```python
# Decorator registration on component class with factory or direct instantiation
@movement_registry.register("my_movement", config_model=MyMovementConfig)
class MyMovementController(MovementController):
    ...

# Or explicit helper registration
register_movement(
    type_name="my_movement",
    config_model=MyMovementConfig,
    factory=MyMovementController.create_component,
)
```

---

## 3. Built-In Registries & Interface Contracts

The framework offers the following central registries under `pacframework.core.registries`:

| Registry | Global Singleton | Location | Base Model / Interface |
| :--- | :--- | :--- | :--- |
| **Cutscene Step Registry** | `cutscene_step_registry` | `pacframework.core.registries.cutscene` | Model: `CutsceneStepModel`<br>Interface: `StepHandlerFn` / `StepExecutionResultModel` |
| **Movement Registry** | `movement_registry` | `pacframework.core.registries.movement` | Model: `BaseModel`<br>Interface: `MovementController` |
| **Drawable Registry** | `drawable_registry` | `pacframework.core.registries.drawable` | Model: `DrawingBaseModel`<br>Interface: `Drawable` (`BaseDrawableRenderer`) |
| **Ink Narrative Event Registry** | `ink_event_registry` | `pacframework.core.registries.ink_event` | Interface: `InkEventHandler` (`Callable[..., None]`) |
| **Hotspot Action Registry** | `hotspot_action_registry` | `pacframework.core.registries.hotspot_action` | Interface: `HotspotActionHandler` (`Callable[..., None]`) |
| **Input Action Registry** | `input_action_registry` | `pacframework.core.registries.input` | Model: `KeyBinding`<br>Interface: `InputActionHandler` (`Callable[..., None]`) |

---

### 3.1 Movement Registry (`movement_registry`)

Controls how non-player characters and scenery entities move and animate over time.

#### Required Interface (`MovementController`):
Located in `pacframework.core.navigation.controllers.base`:

```python
class MovementController(ABC):
    @abstractmethod
    def update(self, *, delta_time: float, entity: "MovingEntity") -> None:
        """Update position, direction, and animation state of the entity."""
        ...

    @property
    @abstractmethod
    def is_moving(self) -> bool:
        """Return True if the entity is currently executing movement."""
        ...

    @property
    @abstractmethod
    def waypoints(self) -> list[Point]:
        """Return the current active list of navigation waypoints."""
        ...

    @waypoints.setter
    @abstractmethod
    def waypoints(self, value: list[Point]) -> None:
        """Set the current list of waypoints."""
        ...
```

#### Built-In Movement Types:
- `"destination"`: Moves the entity to a specific destination target coordinate (`DestinationMovementController`).
- `"patrol"`: Moves back and forth or in a loop along a list of waypoints (`PatrolMovementController`).
- `"ellipse"`: Moves continuously along an elliptical orbit with stochastic vertical drift (`EllipseMovementController`).
- `"stationary"`: Keeps the entity in place playing a specific action/animation state (`StationaryMovementController`).

---

### 3.2 Drawable Registry (`drawable_registry`)

Renders scenery elements (background objects, animated scenery characters, props) during scene drawing passes.

#### Required Interface (`Drawable` / `BaseDrawableRenderer`):
Located in `pacframework.rendering.drawables.base`:

```python
class BaseDrawableRenderer(ABC):
    @abstractmethod
    def draw(self) -> None:
        """Draw the element during the scene render pass."""
        ...

    @abstractmethod
    def update(self, *, delta_time: float) -> None:
        """Update animations, sprite frames, or controller states."""
        ...

    @abstractmethod
    def get_ground_pivot(self) -> int:
        """Return ground pivot Y coordinate for Z-index sorting."""
        ...

    @abstractmethod
    def get_relative_bounding_box(self) -> tuple[float, float, float, float]:
        """Return relative bounding box (min_x, min_y, max_x, max_y)."""
        ...
```

#### Built-In Drawable Types:
- `"static_img_object"`: Draws a static image or cropped `Object-Sheet Manifest` sub-region texture (`image` + optional `object_id`) at a fixed drawbox (`StaticImageDrawable`).
- `"moving_image"`: Draws a static image or cropped `Object-Sheet Manifest` sub-region texture (`image` + optional `object_id`) moving along a controller path (`MovingImageDrawable`).
- `"animated_sprite"`: Draws an animated sprite/character driven by an assigned `movement_registry` controller (`AnimatedSpriteDrawable`).

---

### 3.3 Ink Narrative Event Registry (`ink_event_registry`)

Dispatches story events and narrative tags from Ink scripts (e.g. `# EVENT: ADD_ITEM(key)` or `# play_sound: click.ogg`) to registered handler callables.

#### Handler Protocol & Context:
```python
InkEventHandler = Callable[..., None]  # (*, event_arg: str, context: InkEventContext) -> None
```
Handlers receive an `InkEventContext` providing typed access to `event_bus`, `inventory`, `ink_runner`, `scene_manager`, `player`, and `audio`. Handlers must never invoke presentation methods directly; all cross-subsystem mutations are published as typed events on `context.event_bus`.

#### Built-In Event Types:
- `ADD_ITEM`: Adds an item to the player's inventory and updates Ink state flags (`has_<item_id>`).
- `CHANGE_SCENE`: Publishes `SceneChangeRequestedEvent` via `context.event_bus`.
- `CAMERA_ZOOM` / `CAMERA_RESET`: Publishes `CameraZoomRequestedEvent` and `CameraResetRequestedEvent` via `context.event_bus`.
- `PLAY_SOUND` / `PLAY_SFX`: Plays sound effects via `AudioManager`.
- `PLAY_MUSIC` / `STOP_MUSIC`: Controls background music tracks and crossfading.
- `PLAY_UI` / `PLAY_JINGLE`: Plays UI audio and short musical stings.
- `PLAY_AMBIENCE` / `STOP_AMBIENCE`: Controls ambient environmental audio loops.

---

### 3.4 Hotspot Action Registry (`hotspot_action_registry`)

Dispatches interactive hotspot clicks based on action payload prefixes (e.g. `cutscene:intro`, `ink:dialog_knot`, `change_scene:room_tavern`, `audio:play_sound:...`) or default fallback dialog.

#### Handler Protocol & Context:
```python
HotspotActionHandler = Callable[..., None]
# (*, action_arg: str, full_payload: str, context: HotspotActionContext, speaker_name: str | None = None) -> None
```
Handlers receive a `HotspotActionContext` providing access to `event_bus`, `scene_manager`, `cutscene_runner`, `audio`, and `config`. In accordance with `ARC-LAY-009`, presentation-layer operations (dialogues, scene transitions) are published as request events.

#### Built-In Prefix Handlers:
- `cutscene:`: Starts a registered scene cutscene via `context.cutscene_runner`.
- `ink:`: Publishes `TriggerDialogRequestedEvent` via `context.event_bus`.
- `change_scene:`: Publishes `SceneChangeRequestedEvent` via `context.event_bus`.
- `msg:`: Publishes `TriggerDialogRequestedEvent` via `context.event_bus`.
- `audio:`: Handles audio actions (`play_sound:path`, `play_music:path`, `stop_music`, `play_ui:path`) via `context.audio`.
- *Default Fallback*: Publishes un-prefixed raw text as `TriggerDialogRequestedEvent` via `context.event_bus`.

> **Note:** A complete overview of all events, publishers, and subscribers, including the interaction matrix, is available in the [EventBus Subsystem Specification](subsystems/event_bus.md).

---

### 3.5 Input Action Registry (`input_action_registry`)

Maps logical gameplay actions (such as `"quick_save"`, `"quick_load"`, `"toggle_debug"`, `"toggle_fullscreen"`) to physical keyboard shortcuts and executes registered handlers.

#### Required Interface (`InputActionHandler`):
Located in `pacframework.core.registries.input`:

```python
InputActionHandler = Callable[..., None]
```

#### Context Protocol (`InputActionContext`):
Handlers receive an `InputActionContext` providing typed access to `event_bus`, `save_manager`, `audio`, etc. Presentation actions are published as events on `context.event_bus`.

#### Built-In Default Actions:
- `quick_save` (Default `F5`): Publishes `SaveGameRequestedEvent(slot="quicksave")` on `event_bus`.
- `quick_load` (Default `F9`): Publishes `LoadGameRequestedEvent(slot="quicksave")` on `event_bus`.
- `toggle_debug` (Default `F3`): Publishes `ToggleDebugModeRequestedEvent()` on `event_bus`.
- `toggle_fullscreen` (Default `F11`): Publishes `ToggleFullscreenRequestedEvent()` on `event_bus`.

---

### 3.6 Cutscene Step Registry (`cutscene_step_registry`)

Dispatches procedural and composite cutscene steps (parallel, sequential, movement, camera, dialog) to modular step handlers.
Located in `pacframework.core.registries.cutscene`.

#### Protocol & Handler Signature:
```python
StepHandlerFn = Callable[..., StepExecutionResultModel]
# (*, step: TStep, context: CutsceneContext) -> StepExecutionResultModel
```

`StepExecutionResultModel` indicates immediate completion or provides a `wait_condition: Callable[[], bool]` for asynchronous orchestration.

#### Built-In Step Handlers:
- `walk_to`: Moves an entity to coordinates or relative to another entity. Automatically pushes a `DestinationMovementController` if necessary.
- `return_to_origin`: Returns an entity to its pre-cutscene origin position and pops the temporary controller from the entity's controller stack.
- `pause_entity` / `resume_entity`: Manages temporary movement interruption via `MovingEntity.push_movement_controller` / `pop_movement_controller`.
- `face_entity`: Orients an entity in a cardinal direction.
- `camera_zoom` / `camera_reset`: Animates camera zoom in/out with tracking.
- `start_dialog`: Launches dialogue lines or Ink narrative knots.
- `parallel`: Executes multiple child steps simultaneously and waits until all complete.
- `sequential`: Executes multiple child steps in strict order.

---

## 4. Custom Component & Event Implementation Guide (Examples)

### 4.1 Custom Movement Controller
```python
from typing import Literal
from pydantic import BaseModel, Field
from pacframework.core.registries.movement import register_movement
from pacframework.core.navigation.controllers.base import MovementController
from pacframework.core.navigation.geometry import Point


# 1. Define Pydantic configuration model
class ChasePlayerConfig(BaseModel):
    movement_type: Literal["chase_player"] = Field(default="chase_player", alias="type")
    chase_speed: float = Field(default=120.0, description="Speed when pursuing player.")
    model_config = {"populate_by_name": True}


# 2. Define Controller logic and register
@register_movement(type_name="chase_player", config_model=ChasePlayerConfig)
class ChasePlayerController(MovementController):
    def __init__(self, chase_speed: float = 120.0) -> None:
        self.chase_speed = chase_speed
        self._waypoints: list[Point] = []

    @classmethod
    def create_component(cls, *, config: ChasePlayerConfig, **kwargs: object) -> "ChasePlayerController":
        return cls(chase_speed=config.chase_speed)

    def update(self, *, delta_time: float, entity: "MovingEntity") -> None:
        ...

    @property
    def is_moving(self) -> bool:
        return True

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        self._waypoints = value
```

### 4.2 Custom Ink Narrative Event Handler
```python
from pacframework.core.registries.ink_event import register_ink_event


# Register custom game-specific narrative event
@register_ink_event(event_name="SHAKE_SCREEN")
def handle_screen_shake(*, event_arg: str, context: object, **kwargs: object) -> None:
    intensity = float(event_arg) if event_arg else 5.0
    # Custom game screen shake logic
```

### 4.3 Custom Hotspot Action Handler
```python
from pacframework.core.registries.hotspot_action import register_hotspot_action


# Register custom hotspot prefix handler
@register_hotspot_action(prefix="teleport:")
def handle_hotspot_teleport(*, action_arg: str, context: object, **kwargs: object) -> None:
    coords = [float(c.strip()) for c in action_arg.split(",")]
    if len(coords) == 2 and hasattr(context, "player"):
        context.player.position = (coords[0], coords[1])
```

### 4.4 Custom Input Action Handler
```python
from pacframework.core.registries.input import InputActionContext, register_input_action


# Register custom game shortcut (e.g. quick screenshot or custom UI toggle)
@register_input_action(action_name="toggle_journal", default_binding="J")
def handle_toggle_journal(*, action_name: str, context: InputActionContext) -> None:
    if hasattr(context, "journal_ui"):
        context.journal_ui.enabled = not context.journal_ui.enabled
```

