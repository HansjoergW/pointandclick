---
id: GDL-DESIGNER
title: Designer Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category designer.
tags: [guidelines, compliance, designer]
---

## DES-ARC-001 Standalone Scene Designer Layer & Package Isolation
**Description:** The pacdesigner package must remain strictly isolated from pacframework and demo_game.

**Rationale:** pacdesigner is developer tooling and must not leak into the headless engine runtime.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-001-C-01 | No file in src/pacframework/ or demo_game/ imports pacdesigner. | Static | DesignerLayerIsolationRule |

### Examples
❌ **Incorrect:**
```python
from pacdesigner.canvas import CanvasWidget
```
✅ **Correct:**
```python
from pacframework.core.scene.scene_manager import SceneManager
```

---

## DES-ARC-003 Flow Coordinates Persistence & Scene Asset Integrity
**Description:** Scene YAML coordinate lists must use compact flow sequences, and referenced background assets must exist on disk.

**Rationale:** Keeps scene definitions human-readable and prevents runtime asset loading errors.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-003-C-01 | Coordinate lists in YAML use compact flow sequence style [x, y]. | Static | ScenePersistenceRule.check_text |
| DES-ARC-003-C-02 | Background images referenced in scene files exist in demo_game/assets/. | Static | ScenePersistenceRule.check_project |

### Examples
❌ **Incorrect:**
```python
waypoints:
  - 100
  - 200
```
✅ **Correct:**
```python
waypoints:
  - [100, 200]
```
