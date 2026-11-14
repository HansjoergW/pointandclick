---
id: GDL-DESIGNER
title: Designer Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category designer.
tags: [guidelines, compliance, designer]
---

## CDE-E2E-001 PySide6 End-to-End Testing Guidelines
**Description:** E2E test files must not directly import QTest, must announce steps, and must declare traceability markers.

**Rationale:** Prevents flaky Qt event loops and guarantees full scenario traceability in E2E tests.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-001-C-01 | E2E tests do not import or call QTest directly. | Static | PySide6E2ETestingRule |
| CDE-E2E-002-C-01 | E2E test functions announce scenario steps via driver.step(...). | Static | PySide6E2ETestingRule |
| CDE-E2E-003-C-01 | E2E test functions carry @pytest.mark.e2e and @pytest.mark.usecase markers. | Static | PySide6E2ETestingRule |

### Examples
❌ **Incorrect:**
```python
from PySide6.QtTest import QTest
QTest.mouseClick(button)
```
✅ **Correct:**
```python
driver.step('Click button')
driver.click_button('ok')
```

---

## CDE-QT6-001 PySide6 Desktop Application Guidelines
**Description:** Enforces signals over callbacks, model notification discipline, undo/redo completeness, and signal adapter keywords.

**Rationale:** Guarantees UI responsiveness, zero memory leaks, and stable PySide6 event loop integration.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-004-C-01 | DocumentContext uses Qt signals instead of manual callback lists. | Static | PySide6DesktopGuidelinesRule |
| CDE-QT6-005-C-01 | SceneTreeModel avoids beginResetModel in fine-grained updates. | Static | PySide6DesktopGuidelinesRule |
| CDE-QT6-007-C-01 | Concrete QUndoCommand subclasses implement undo() and redo(). | Static | PySide6DesktopGuidelinesRule |
| CDE-QT6-008-C-01 | Signal lambda adapters pass explicit keyword arguments. | Static | PySide6DesktopGuidelinesRule |
| CDE-QT6-011-C-01 | SceneTreeView disables stretchLastSection with fixed columns. | Static | PySide6DesktopGuidelinesRule |

### Examples
❌ **Incorrect:**
```python
signal.connect(lambda val: handler(val))
```
✅ **Correct:**
```python
signal.connect(lambda val: handler(value=val))
```

---

## DES-ARC-001 Standalone Scene Designer Layer & Package Isolation
**Description:** The pacdesigner package must remain strictly isolated from pacframework and demo_game.

**Rationale:** pacdesigner is developer tooling and must not leak into the headless engine runtime.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-001-C-01 | No file in src/pacframework/ or demo_game/ imports pacdesigner. | Static | DesignerLayerIsolationRule |
| DES-ARC-001-C-02 | No file in src/pacframework/, src/pacdesigner/, or demo_game/ imports paccli. | Static | DesignerLayerIsolationRule |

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

## DES-ARC-002 Scene Designer Model Immutability
**Description:** Verify designer UI modifies scenes exclusively through commands and coordinators.

**Rationale:** Direct model mutations bypass the undo/redo stack and canvas dirty notifications.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DES-ARC-002-C-01 | Scene Designer UI never mutates scene models directly without undoable commands. | Static | DesignerArchitectureRule |

### Examples
❌ **Incorrect:**
```python
scene.hotspots.append(item)
```
✅ **Correct:**
```python
command_stack.execute(AddHotspotCommand(hotspot=item))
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
