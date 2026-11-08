---
id: GDL-ARCHITECTURE
title: Architecture Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category architecture.
tags: [guidelines, compliance, architecture]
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
