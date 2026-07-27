---
description: "Guidelines for Game Architecture"
prefix: "ARC-GAM"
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
| ARC-GAM-001-C-01 | Ensure no game state updates or gameplay logic resides within `on_draw` methods. | Agent | Verify draw calls contain no mutations or state logic |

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
| ARC-GAM-002-C-01 | Ensure scene changes verify the player is at the hotspot's walk-to point. | Agent | Verify scene loading calls are preceded by player position checks |
