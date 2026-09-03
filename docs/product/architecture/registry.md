---
id: ARC-REGISTRY
title: Registry
type: architecture
status: approved
description: Architecture specification for Registry.
tags: [architecture, subsystem, registry]
---

# Component Registry Architecture & Extensibility

## 1. Overview & Motivation

The Point & Click Engine framework (`pacframework`) uses the **Component Registry Pattern** to decouple the core game loop and scene loader from concrete component implementations.

Instead of hardcoding supported visual elements or movement patterns via `if/elif` branches, the engine provides central component registries. This enables:
- **Zero-Modification Extensibility:** Game developers and plugins can register custom movement controllers and drawables from `src/game/` without altering engine code in `src/pacframework/`.
- **Co-Location of Models & Logic:** Each component pairs its JSON schema (Pydantic configuration model) with its runtime execution logic (Controller / Renderer).
- **Type-Safe Polymorphic Deserialization:** Scene JSON definitions automatically parse into the correct Pydantic model at load time.

---

## 2. Core Architecture & Mechanisms

### 2.1 ComponentRegistry Infrastructure (`pacframework.core.components.registry`)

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

Components can be registered using the `@registry.register` decorator or directly via method call:

```python
# Decorator registration on component class with factory or direct instantiation
@movement_registry.register("my_movement", config_model=MyMovementConfig)
class MyMovementController(MovementController):
    ...

# Or explicit method registration
movement_registry.register(
    type_name="my_movement",
    config_model=MyMovementConfig,
    factory=MyMovementController.create_component,
)
```

---

## 3. Built-In Registries & Interface Contracts

The framework currently offers two core registries:

| Registry | Global Singleton | Location | Base Model / Interface |
| :--- | :--- | :--- | :--- |
| **Movement Registry** | `movement_registry` | `pacframework.core.components.movement` | Model: `BaseModel`<br>Interface: `MovementController` |
| **Drawable Registry** | `drawable_registry` | `pacframework.core.components.drawable` | Model: `DrawingBaseModel`<br>Interface: `Drawable` (`BaseDrawableRenderer`) |

---

### 3.1 Movement Registry (`movement_registry`)

Controls how non-player characters and scenery entities move and animate over time.

#### Required Interface (`MovementController`):
Located in `pacframework.core.navigation.controllers.base`:

```python
class MovementController(ABC):
    @abstractmethod
    def update(self, delta_time: float, entity: "MovingEntity") -> None:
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
    def update(self, delta_time: float) -> None:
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
- `"static_img_object"`: Draws a static image texture at a fixed coordinate (`StaticImageDrawable`).
- `"moving_image"`: Draws a static image texture moving along a controller path (`MovingImageDrawable`).
- `"animated_sprite"`: Draws an animated sprite/character driven by an assigned `movement_registry` controller (`AnimatedSpriteDrawable`).

---

## 4. Custom Component Implementation Guide (Example)

### 4.1 Custom Movement Controller (Model + Controller Co-Located)

To add a new custom movement controller (e.g. `chase_player`) from game code:

```python
from typing import Literal
from pydantic import BaseModel, Field
from pacframework.core.components.movement import movement_registry
from pacframework.core.navigation.controllers.base import MovementController
from pacframework.core.navigation.geometry import Point


# 1. Define Pydantic configuration model
class ChasePlayerConfig(BaseModel):
    movement_type: Literal["chase_player"] = Field(default="chase_player", alias="type")
    chase_speed: float = Field(default=120.0, description="Speed when pursuing player.")
    model_config = {"populate_by_name": True}


# 2. Define Controller logic and register
@movement_registry.register("chase_player", config_model=ChasePlayerConfig)
class ChasePlayerController(MovementController):
    def __init__(self, chase_speed: float = 120.0) -> None:
        self.chase_speed = chase_speed
        self._waypoints: list[Point] = []

    @classmethod
    def create_component(cls, config: ChasePlayerConfig, **kwargs: object) -> "ChasePlayerController":
        return cls(chase_speed=config.chase_speed)

    def update(self, delta_time: float, entity: "MovingEntity") -> None:
        # Custom chase logic targeting player position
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
### 4.2 Custom Drawable Component (Model + Renderer Co-Located)

To add a new custom visual element (e.g. `particle_emitter`) from game code:

```python
from typing import Literal
from pydantic import Field
from pacframework.core.components.drawable import drawable_registry
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.base import BaseDrawableRenderer


# 1. Define Pydantic configuration data model
class ParticleEmitterDrawingModel(DrawingBaseModel):
    draw_type: Literal["particle_emitter"] = Field(default="particle_emitter", alias="type")
    particle_count: int = Field(default=50, description="Number of emitted particles.")
    emission_rate: float = Field(default=10.0, description="Particles per second.")


# 2. Define Renderer / runtime logic in the same module and register
@drawable_registry.register("particle_emitter", config_model=ParticleEmitterDrawingModel)
class ParticleEmitterRenderer(BaseDrawableRenderer):
    def __init__(self, model: ParticleEmitterDrawingModel, **kwargs: object) -> None:
        self.model = model

    @classmethod
    def create_component(cls, config: ParticleEmitterDrawingModel, **kwargs: object) -> "ParticleEmitterRenderer":
        return cls(model=config)

    def draw(self) -> None:
        # Custom Arcade particle rendering
        ...
```

Scene JSON files can now immediately reference `"type": "chase_player"` or `"type": "particle_emitter"` without modifying any framework source files.
