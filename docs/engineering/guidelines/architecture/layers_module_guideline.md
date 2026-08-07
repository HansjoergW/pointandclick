---
description: "Guidelines for Architectural Layering and Module Separation"
prefix: "ARC-LAY"
---

# Architectural Layering and Module Separation

## ARC-LAY-001 Reusable Framework vs. Game Application
**Description:** The core point-and-click engine functions must reside in a completely generic `pacframework` package. All game-specific logic, asset configurations, and run scripts must reside in the `game` package.

### Examples
#### Good
> [!TIP]
> Narrative runner only depends on abstract Ink output and is completely game-independent.
```python
# In src/pacframework/narrative/ink_runner.py
class InkRunner:
    def load_story(self, path: str): ...
```

#### Bad
> [!WARNING]
> Framework narrative code directly loads hardcoded game files or references specific scenes.
```python
# In src/pacframework/narrative/ink_runner.py
class InkRunner:
    def load_street_scene(self):  # ERROR: Game-specific logic
        self.load("data/scenes/room_street.json")
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-001-C-01 | Ensure `src/pacframework/` contains no hardcoded references to specific game scenes or story files. | Agent | Check code for hardcoded paths outside generic config loader |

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
| ARC-LAY-002-C-01 | Check that no file under `src/pacframework/` imports anything from `src/game/`. | Test | tests/compliance/architecture/test_layers.py |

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

## ARC-LAY-004 Separation of Data/JSON and Rendering
**Description:** Pydantic models (data schemas) and JSON parsing modules must be completely decoupled from active UI and graphics rendering libraries like Arcade. They must act as pure data containers.

### Examples
#### Good
> [!TIP]
> The Pydantic model is a pure data class without Arcade imports, rendering logic, or texture caching.
```python
# In src/pacframework/core/json/models.py
class StaticImageDrawingModel(BaseModel):
    image: str
    drawbox: BoundingBox
```

#### Bad
> [!WARNING]
> The Pydantic model imports Arcade and implements rendering/texture caching logic inside its definition.
```python
# In src/pacframework/core/json/models.py
import arcade
class StaticImageDrawingModel(BaseModel):
    image: str
    _texture: arcade.Texture | None = None
    def draw(self) -> None:
        arcade.draw_texture_rect(...)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-004-C-01 | Pydantic model source files must not import `arcade` or contain UI rendering side-effects. | Test | tests/compliance/architecture/test_layers.py::test_json_models_have_no_arcade_dependency |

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
| ARC-LAY-005-C-01 | Verify no file under `src/pacframework/core/` imports `arcade` or anything from `pacframework/rendering/` or `pacframework/presentation/`. | Test | tests/compliance/architecture/test_layers.py |


