---
id: GDL-GAME-ARCHITECTURE
title: Guidelines for Game Architecture
type: guideline
status: approved
description: Guidelines for Game Architecture
tags: [guidelines, engineering, game, architecture]
enforcement: [tool, test, agent]
prefix: ARC-GAM
---

# Game Architecture Guidelines

## ARC-GAM-001 Separation of Render and Game State
**Description:** Rendering code must only read state from narrative runner and scene manager, containing no gameplay logic or mutations. This keeps drawing pure and predictable.

### Examples
#### Good
> [!TIP]
> Read-only rendering from the scene manager without mutations.
```python
def on_draw(self) -> None:
    self.scene_manager.draw_background(800, 600)
```

#### Bad
> [!WARNING]
> Mutating states or checking gameplay thresholds inside the rendering cycle.
```python
def on_draw(self) -> None:
    if self.player.x > 500:
        self.score += 10 # ERROR: gameplay state mutation in draw call
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-001-C-01 | Ensure no game state updates or gameplay logic resides within `on_draw` methods. | Test | tests/compliance/architecture/test_game_architecture_rules.py::test_on_draw_has_no_state_mutations |

---

## ARC-GAM-002 Walk-To Point Scene Transitions
**Description:** Scene transitions must only be triggered once the player character has reached the defined `walk_to_point` of an exit hotspot. This ensures natural player movement before changing locations.

### Examples
#### Good
> [!TIP]
> Triggering the transition only after arriving at the walk-to point.
```python
if player.position == hotspot.walk_to_point:
    scene_manager.load_scene(next_scene)
```

#### Bad
> [!WARNING]
> Triggering transition instantly upon clicking without waiting for player movement.
```python
def on_click(self, hotspot):
    self.load_scene(hotspot.next_scene) # ERROR: transition before walking
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-002-C-01 | Ensure scene changes verify the player is at the hotspot's walk-to point. | Test | tests/compliance/architecture/test_game_architecture_rules.py::test_scene_changes_verify_walk_to_point |

---

## ARC-GAM-003 View and Section Modular Architecture
**Description:** Game screens and UI overlays must be structured using `arcade.View` for game state separation and `arcade.Section` for modular UI & event isolation. This prevents monolithic window event handling and ensures modal UI components isolate input events cleanly.

### Examples
#### Good
> [!TIP]
> Structuring UI overlays as arcade.Section with modal event handling.
```python
class DialogueSection(arcade.Section):
    def __init__(self):
        super().__init__(modal=True)  # Captures input events when active
```

#### Bad
> [!WARNING]
> Manual event interception and rendering directly inside monolithic Window event loops.
```python
def on_mouse_press(self, x, y, button, modifiers):
    if self.dialog_active:  # BAD: manual monolithic event interception
        return
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-003-C-01 | Verify UI overlays use `arcade.Section` and state screens use `arcade.View`. | Test | tests/compliance/architecture/test_game_architecture_rules.py::test_view_and_section_inheritance |

---

## ARC-GAM-004 Component Registry Pattern for Extensibility
**Description:** Extensible engine subsystems (such as Drawables and Movement Controllers) must use the `ComponentRegistry` pattern for registration and dynamic creation instead of hardcoded `if/elif` branches. To maintain high cohesion and clear plugin boundaries, each component's Pydantic configuration data model and its runtime logic (Renderer or MovementController) MUST be co-located within the same module. Core data models only reference the registry and do not import concrete component modules.

### Examples
#### Good
> [!TIP]
> Co-locating Pydantic model and component logic in the same module and registering with the registry.
```python
# In pacframework/rendering/drawables/custom_effect.py
class CustomEffectDrawingModel(DrawingBaseModel):
    draw_type: Literal["custom_effect"] = Field(default="custom_effect", alias="type")
    intensity: float = 1.0

@drawable_registry.register("custom_effect", config_model=CustomEffectDrawingModel)
class CustomEffectRenderer(BaseDrawableRenderer):
    ...
```

#### Bad
> [!WARNING]
> Splitting models and renderers into separate files or hardcoded type checks and manual instantiation branching in framework classes.
```python
# Model in core/scene/drawings.py, Renderer in rendering/drawables/custom_effect.py
if drawing.draw_type == "moving_character":
    renderer = MovingCharacterRenderer(drawing)
elif drawing.draw_type == "static_img":
    renderer = StaticImageSceneryRenderer(drawing)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-004-C-01 | Ensure new extensible components register with `ComponentRegistry` rather than adding `if/elif` branches. | Test | tests/compliance/architecture/test_game_architecture_rules.py::test_component_registry_usage |
| ARC-GAM-004-C-02 | Verify that the component's Pydantic data model and its runtime logic/renderer are co-located in the same module. | Test | tests/compliance/architecture/test_game_architecture_rules.py::test_component_model_and_logic_colocation |

---

## ARC-GAM-005: Unique Scene Drawing Identifiers

Every scenery drawing defined within a scene configuration file (`.yaml`, `.yml`, `.json`) must possess a non-empty, unique identifier (`id`) scoped to that scene.

### Rationale
Drawings represent individual scene elements (static images, stationary sprites, animated entities, or custom renderables). Duplicate or omitted drawing identifiers prevent deterministic object addressing, break inspector selections in Scene Designer, cause ambiguities during runtime entity queries, and complicate delta-saving or state serialization.

### Examples
#### Good
> [!TIP]
> Each drawing in `scenery.drawings` specifies a descriptive, non-empty, unique `id`.
```yaml
scenery:
  drawings:
  - id: street_lantern_left
    type: static_img_object
    image: assets/objects/lantern.png
  - id: street_lantern_right
    type: static_img_object
    image: assets/objects/lantern.png
```

#### Bad
> [!WARNING]
> Omitting the `id` field or duplicating identifiers across drawings in the same scene.
```yaml
scenery:
  drawings:
  - type: static_img_object
    image: assets/objects/lantern.png
  - id: chimney_smoke
    type: animated_sprite
  - id: chimney_smoke
    type: animated_sprite
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-GAM-005-C-01 | Verify all scene drawings have non-empty unique identifiers within their containing scene file. | Test | src/pacframework/testing/pytest_plugin.py::PACComplianceFile |



