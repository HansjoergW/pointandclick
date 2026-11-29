---
id: GDL-ARCHITECTURE
title: Architecture Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category architecture.
tags: [guidelines, compliance, architecture]
---

## ARC-LAY-001 Framework Cleanliness and Isolation
**Description:** Verify framework code does not import demo_game or contain hardcoded data paths.

**Rationale:** Framework engine must remain reusable and 100% agnostic to any specific game application.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-001-C-01 | Framework root cleanliness: no game imports in src/pacframework/. | Static | FrameworkCleanlinessRule |
| ARC-LAY-002-C-01 | Zero hardcoded asset data paths in framework code. | Static | FrameworkCleanlinessRule |

### Examples
❌ **Incorrect:**
```python
from demo_game.src import ...
```
✅ **Correct:**
```python
Inject dependencies and paths via configuration protocols.
```

---

## ARC-LAY-002 Framework and Game Layer Isolation
**Description:** Framework engine code under src/pacframework/ must never import from or reference demo_game.

**Rationale:** The framework engine must remain reusable and 100% agnostic to any specific game implementation.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-002-C-01 | Zero imports or literal references to 'demo_game' in src/pacframework/. | Static | FrameworkGameIsolationRule |

### Examples
❌ **Incorrect:**
```python
from demo_game.src.game import main
```
✅ **Correct:**
```python
# Framework operates exclusively on abstract configurations and injected interfaces
```

---

## ARC-LAY-005 Strict Layer Dependency Flow
**Description:** Core layer cannot import Presentation or CLI; core must not import rendering.

**Rationale:** Preserves clean architectural boundaries and prevents circular dependencies.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-005-C-01 | Core layer modules import only exceptions or standard library. | Static | FrameworkLayerDependenciesRule |

### Examples
❌ **Incorrect:**
```python
from pacframework.presentation.views import GameplayView  # in core/scene
```
✅ **Correct:**
```python
from pacframework.core.scene import SceneManager  # in presentation/views
```

---

## ARC-LAY-007 Semantic Class Naming Suffixes
**Description:** Classes inheriting from key architectural base types must follow consistent semantic suffixes.

**Rationale:** Consistent suffixes communicate architectural role at a glance without inspecting implementations.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-007-C-01 | Subclasses of configured base classes use matching semantic suffixes (e.g. *Error, *Rule). | Static | SemanticClassSuffixRule |

### Examples
❌ **Incorrect:**
```python
class InvalidScene(EngineError): pass
```
✅ **Correct:**
```python
class InvalidSceneError(EngineError): pass
```

---

## ARC-LAY-009 Event-Driven Architecture and Decoupling
**Description:** Verify core contexts do not expose presentation logic and handlers publish events.

**Rationale:** Keeps core simulation decoupled from rendering views and UI frameworks.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-009-C-01 | No presentation methods on core contexts. | Static | EventDrivenArchitectureRule |

### Examples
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

## ARC-LAY-011 Reactive Encapsulation and EventBus Boundary
**Description:** State mutations on coordinators must strictly be triggered via EventBus events, never direct method calls.

**Rationale:** Calling coordinator mutations directly bypasses EventBus audit trails and breaks decoupled state transitions.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-011-C-01 | Zero direct mutation calls on coordinator instances in src/pacframework/. | Static | ReactiveEncapsulationRule |

### Examples
❌ **Incorrect:**
```python
context.scene_coordinator.change_scene('intro')
```
✅ **Correct:**
```python
event_bus.publish(SceneChangeEvent(target_scene_id='intro'))
```

---

## ARC-LAY-012 Codebase and Test Index Synchronization
**Description:** Architectural module map, code index, and test index must match the disk state exactly.

**Rationale:** Guarantees that AI agents and tools navigate an exact, zero-drift architectural model of the repository.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-012-C-01 | code_index.json exists and is synchronized with src/pacframework/. | Static | IndexSynchronizationRule |
| ARC-LAY-012-C-02 | module_map.md exists and is synchronized with src/. | Static | IndexSynchronizationRule |
| CDE-TST-012-C-01 | test_index.json exists and is synchronized with tests/. | Static | IndexSynchronizationRule |

### Examples
❌ **Incorrect:**
```python
# Outdated test_index.json with missing new tests or stale hashes
```
✅ **Correct:**
```python
poetry run python -m tools.indexing
```

---

## ARC-LAY-013 Submodule Encapsulation and Isolation
**Description:** Verify submodules do not expose internal private symbols or introduce cyclic links.

**Rationale:** Clear boundaries within subsystems prevent tightly coupled dependency knots.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-013-C-01 | Submodule private encapsulation. | Static | SubmoduleEncapsulationRule |

### Examples
❌ **Incorrect:**
```python
from pacframework.core.scene._private import secret
```
✅ **Correct:**
```python
Import only from public package surface.
```
