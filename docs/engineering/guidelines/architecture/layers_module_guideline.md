---
description: "Guidelines for Architectural Layering and Module Separation"
prefix: "ARC-LAY"
---

# Architectural Layering and Module Separation

## ARC-LAY-001 Reusable Framework vs. Game Application
**Description:** The core point-and-click engine functions must reside in a completely generic `framework` package. All game-specific logic, asset configurations, and run scripts must reside in the `game` package.

### Examples
#### Good
> [!TIP]
> Narrative runner only depends on abstract Ink output and is completely game-independent.
```python
# In src/framework/narrative/ink_runner.py
class InkRunner:
    def load_story(self, path: str): ...
```

#### Bad
> [!WARNING]
> Framework narrative code directly loads hardcoded game files or references specific scenes.
```python
# In src/framework/narrative/ink_runner.py
class InkRunner:
    def load_street_scene(self):  # ERROR: Game-specific logic
        self.load("data/scenes/room_street.json")
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-001-C-01 | Ensure `src/framework/` contains no hardcoded references to specific game scenes or story files. | Agent | Check code for hardcoded paths outside generic config loader |

---

## ARC-LAY-002 Dependency Direction Flow
**Description:** Dependencies must flow downwards (Game -> Framework). Modules in the framework must never import from the game application layer.

### Examples
#### Good
> [!TIP]
> Game main imports from the framework modules to run the loop.
```python
# In src/game/main.py
from framework.scene.scene_manager import SceneManager
```

#### Bad
> [!WARNING]
> Framework scene manager imports the game application entry or state.
```python
# In src/framework/scene/scene_manager.py
from game.main import GameWindow  # ERROR: Circular dependency / wrong direction
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-002-C-01 | Check that no file under `src/framework/` imports anything from `src/game/`. | Test | tests/compliance/architecture/test_layers.py |
