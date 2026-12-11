---
id: GDL-ARCHITECTURE
title: Architecture Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category architecture.
tags: [guidelines, compliance, architecture]
---

## Built-in Framework Rules

### ARC-LAY-007 Semantic Class Naming Suffixes
**Description:** Classes inheriting from key architectural base types must follow consistent semantic suffixes.

**Rationale:** Consistent suffixes communicate architectural role at a glance without inspecting implementations.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-007-C-01 | Subclasses of configured base classes use matching semantic suffixes (e.g. *Error, *Rule). | Static | SemanticClassSuffixRule |

#### Examples
❌ **Incorrect:**
```python
class InvalidScene(EngineError): pass
```
✅ **Correct:**
```python
class InvalidSceneError(EngineError): pass
```

---

## Project-Specific Rules

### P-ARC-LAY-001 Framework Cleanliness and Isolation
**Description:** Verify framework code does not import demo_game or contain hardcoded data paths.

**Rationale:** Framework engine must remain reusable and 100% agnostic to any specific game application.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-001-C-01 | Framework root cleanliness: no game imports in src/pacframework/. | Static | FrameworkCleanlinessRule |
| P-ARC-LAY-002-C-01 | Zero hardcoded asset data paths in framework code. | Static | FrameworkCleanlinessRule |

#### Examples
❌ **Incorrect:**
```python
from demo_game.src import ...
```
✅ **Correct:**
```python
Inject dependencies and paths via configuration protocols.
```

---

### P-ARC-LAY-002 Framework and Game Layer Isolation
**Description:** Framework engine code under src/pacframework/ must never import from or reference demo_game.

**Rationale:** The framework engine must remain reusable and 100% agnostic to any specific game implementation.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-002-C-01 | Zero imports or literal references to 'demo_game' in src/pacframework/. | Static | FrameworkGameIsolationRule |

#### Examples
❌ **Incorrect:**
```python
from demo_game.src.game import main
```
✅ **Correct:**
```python
# Framework operates exclusively on abstract configurations and injected interfaces
```

---

### P-ARC-LAY-003 Generic Resource Loading
**Description:** Framework code in src/pacframework/ must not hardcode game-specific scene or asset filenames.

**Rationale:** The engine framework must load all scenes and assets declaratively from GameConfig.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-003-C-01 | src/pacframework/ contains no hardcoded demo_game asset or room_*.yaml paths. | Static | GenericResourceLoadingRule |

#### Examples
❌ **Incorrect:**
```python
load_scene("assets/data/scenes/room_street.yaml")
```
✅ **Correct:**
```python
load_scene(config.starting_scene)
```

---

### P-ARC-LAY-004 Separation of Model, Entity, Drawable, and Renderer
**Description:** Core scene models and entities under src/pacframework/core/scene/ must not import Arcade or rendering.

**Rationale:** Headless data models and entities must remain decoupled from OpenGL/Arcade rendering.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-004-C-01 | src/pacframework/core/scene/ does not import arcade or pacframework.rendering. | Static | ModelEntityRendererSeparationRule |

#### Examples
❌ **Incorrect:**
```python
import arcade  # inside src/pacframework/core/scene/models.py
```
✅ **Correct:**
```python
from pacframework.core.navigation.geometry import Point
```

---

### P-ARC-LAY-005 Strict Layer Dependency Flow
**Description:** Core layer cannot import Presentation or CLI; core must not import rendering.

**Rationale:** Preserves clean architectural boundaries and prevents circular dependencies.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-005-C-01 | Core layer modules import only exceptions or standard library. | Static | FrameworkLayerDependenciesRule |

#### Examples
❌ **Incorrect:**
```python
from pacframework.presentation.views import GameplayView  # in core/scene
```
✅ **Correct:**
```python
from pacframework.core.scene import SceneManager  # in presentation/views
```

---

### P-ARC-LAY-008 CLI Layer Decoupling
**Description:** Core and presentation layers must never import click, paccli, or pacframework.cli.

**Rationale:** Runtime engine execution must not depend on developer CLI tooling.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-008-C-01 | src/pacframework/core/ and presentation/ do not import click or CLI packages. | Static | CliLayerDecouplingRule |

#### Examples
❌ **Incorrect:**
```python
import click  # inside src/pacframework/core/
```
✅ **Correct:**
```python
Keep all CLI commands inside src/paccli/ or src/pacframework/cli/.
```

---

### P-ARC-LAY-009 Event-Driven Architecture and Decoupling
**Description:** Verify core contexts do not expose presentation logic and handlers publish events.

**Rationale:** Keeps core simulation decoupled from rendering views and UI frameworks.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-009-C-01 | No presentation methods on core contexts. | Static | EventDrivenArchitectureRule |

#### Examples
❌ **Incorrect:**
```python
class GameContext:
    def draw_all(self): ...
```
✅ **Correct:**
```python
Dispatch domain events to event bus for presentation layer to handle.
```

---

### P-ARC-LAY-010 Localization of Framework Events in Core
**Description:** All framework Event dataclasses/subclasses must reside under src/pacframework/core/events/.

**Rationale:** Centralizing Event definitions in core/events/ prevents circular imports between subsystems.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-010-C-01 | Event subclasses in src/pacframework/ are defined strictly inside core/events/. | Static | CoreEventLocalizationRule |

#### Examples
❌ **Incorrect:**
```python
class CustomRequestedEvent(BaseEvent): ...  # inside presentation/
```
✅ **Correct:**
```python
Define events in src/pacframework/core/events/ and subscribe via EventBus.
```

---

### P-ARC-LAY-011 Reactive Encapsulation and EventBus Boundary
**Description:** State mutations on coordinators must strictly be triggered via EventBus events, never direct method calls.

**Rationale:** Calling coordinator mutations directly bypasses EventBus audit trails and breaks decoupled state transitions.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-011-C-01 | Zero direct mutation calls on coordinator instances in src/pacframework/. | Static | ReactiveEncapsulationRule |

#### Examples
❌ **Incorrect:**
```python
context.scene_coordinator.change_scene('intro')
```
✅ **Correct:**
```python
event_bus.publish(SceneChangeEvent(target_scene_id='intro'))
```

---

### P-ARC-LAY-012 Codebase and Test Index Synchronization
**Description:** Architectural module map, code index, and test index must match the disk state exactly.

**Rationale:** Guarantees that AI agents and tools navigate an exact, zero-drift architectural model of the repository.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-012-C-01 | code_index.json exists and is synchronized with src/pacframework/. | Static | IndexSynchronizationRule |
| P-ARC-LAY-012-C-02 | module_map.md exists and is synchronized with src/. | Static | IndexSynchronizationRule |
| P-CDE-TST-012-C-01 | test_index.json exists and is synchronized with tests/. | Static | IndexSynchronizationRule |

#### Examples
❌ **Incorrect:**
```python
# Outdated test_index.json with missing new tests or stale hashes
```
✅ **Correct:**
```python
poetry run python -m tools.indexing
```

---

### P-ARC-LAY-013 Submodule Encapsulation and Isolation
**Description:** Verify submodules do not expose internal private symbols or introduce cyclic links.

**Rationale:** Clear boundaries within subsystems prevent tightly coupled dependency knots.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-013-C-01 | Submodule private encapsulation. | Static | SubmoduleEncapsulationRule |

#### Examples
❌ **Incorrect:**
```python
from pacframework.core.scene._private import secret
```
✅ **Correct:**
```python
Import only from public package surface.
```

---

### P-ARC-LAY-014 Bidirectional Dependency Isolation
**Description:** src/pacframework/core/ must never import presentation, rendering, or builder layers.

**Rationale:** Downward-only dependency flow eliminates bidirectional coupling and circular imports.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-ARC-LAY-014-C-01 | src/pacframework/core/ has zero imports from presentation, rendering, or builder. | Static | BidirectionalIsolationRule |

#### Examples
❌ **Incorrect:**
```python
from pacframework.presentation.views import PACGameplayView  # inside core/
```
✅ **Correct:**
```python
Publish a domain event from core/ and handle it in presentation/coordinators/.
```
