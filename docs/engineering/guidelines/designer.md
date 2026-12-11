---
id: GDL-DESIGNER
title: Designer Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category designer.
tags: [guidelines, compliance, designer]
---

## Project-Specific Rules

### P-CDE-E2E-001 PySide6 End-to-End Testing Guidelines
**Description:** E2E test files must not directly import QTest, must announce steps, and must declare traceability markers.

**Rationale:** Prevents flaky Qt event loops and guarantees full scenario traceability in E2E tests.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-E2E-001-C-01 | E2E tests do not import or call QTest directly. | Static | PySide6E2ETestingRule |
| P-CDE-E2E-002-C-01 | E2E test functions announce scenario steps via driver.step(...). | Static | PySide6E2ETestingRule |
| P-CDE-E2E-003-C-01 | E2E test functions carry @pytest.mark.e2e and @pytest.mark.usecase markers. | Static | PySide6E2ETestingRule |

#### Examples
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

### P-CDE-E2E-004 Headed and Slow-Motion Compatibility
**Description:** E2E tests must not hardcode QT_QPA_PLATFORM or raw time.sleep() calls.

**Rationale:** Headed (--designer-headed) and pacing (--slowmo) are controlled centrally by conftest.py and driver.step().

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-E2E-004-C-01 | E2E tests do not hardcode QT_QPA_PLATFORM or call time.sleep() directly. | Static | E2EHeadedCompatibilityRule |

#### Examples
❌ **Incorrect:**
```python
os.environ["QT_QPA_PLATFORM"] = "offscreen"
time.sleep(0.5)
```
✅ **Correct:**
```python
driver.step("Wait for layout settle")
```

---

### P-CDE-E2E-005 Sub-Pixel Quantization Tolerance in UI Drag Assertions
**Description:** E2E drag coordinate assertions should tolerate sub-pixel Qt viewport quantization.

**Rationale:** Qt viewport transforms quantize mouse drag deltas; exact float equality causes flaky tests.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-E2E-005-C-01 | E2E float coordinate comparisons in drag tests use tolerance or pytest.approx. | Static | E2EQuantizationToleranceRule |

#### Examples
❌ **Incorrect:**
```python
assert point.x == 123.456
```
✅ **Correct:**
```python
assert abs(point.x - 123.456) <= 2.0
```

---

### P-CDE-E2E-006 Synthetic Texture & Asset Integrity
**Description:** E2E tests must use synthetic assets in designer_sandbox/tmp_path and never load demo_game/localtools assets.

**Rationale:** E2E suites must remain hermetic and independent of demo_game or localtools downloads.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-E2E-006-C-01 | E2E tests do not reference demo_game or localtools asset paths. | Static | E2ESyntheticAssetIntegrityRule |

#### Examples
❌ **Incorrect:**
```python
context.load_scene(path="demo_game/assets/data/scenes/room_street.yaml")
```
✅ **Correct:**
```python
context.load_scene(path=str(designer_sandbox / "assets/data/scenes/room_test.yaml"))
```

---

### P-CDE-QT6-001 PySide6 Desktop Application Guidelines
**Description:** Enforces signals over callbacks, model notification discipline, undo/redo completeness, and signal adapter keywords.

**Rationale:** Guarantees UI responsiveness, zero memory leaks, and stable PySide6 event loop integration.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-004-C-01 | DocumentContext uses Qt signals instead of manual callback lists. | Static | PySide6DesktopGuidelinesRule |
| P-CDE-QT6-005-C-01 | SceneTreeModel avoids beginResetModel in fine-grained updates. | Static | PySide6DesktopGuidelinesRule |
| P-CDE-QT6-007-C-01 | Concrete QUndoCommand subclasses implement undo() and redo(). | Static | PySide6DesktopGuidelinesRule |
| P-CDE-QT6-008-C-01 | Signal lambda adapters pass explicit keyword arguments. | Static | PySide6DesktopGuidelinesRule |
| P-CDE-QT6-011-C-01 | SceneTreeView disables stretchLastSection with fixed columns. | Static | PySide6DesktopGuidelinesRule |

#### Examples
❌ **Incorrect:**
```python
signal.connect(lambda val: handler(val))
```
✅ **Correct:**
```python
signal.connect(lambda val: handler(value=val))
```

---

### P-CDE-QT6-002 GraphicsItem Coordinate Origin Discipline
**Description:** Canvas elements must not mix ItemIsMovable with raw scene-space boundingRect offsets.

**Rationale:** ItemIsMovable mutates QGraphicsItem.pos() independently of virtual-pixel model coordinates.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-002-C-01 | Canvas elements under src/pacdesigner/canvaspane/ do not enable QGraphicsItem.ItemIsMovable. | Static | QtGraphicsOriginRule |

#### Examples
❌ **Incorrect:**
```python
self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
```
✅ **Correct:**
```python
Coordinate drag updates are routed through EditorPane manipulator commands.
```

---

### P-CDE-QT6-003 Interactive GraphicsItem In-Flight Tear-Down Guard
**Description:** Inspector and canvas modules must not call deleteLater() inside mouse event handlers.

**Rationale:** Deleting a Qt item or widget during mousePress/Move/Release causes Shiboken C++ use-after-free.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-003-C-01 | Mouse event handlers in pacdesigner do not call deleteLater() on active items. | Static | QtTeardownGuardRule |

#### Examples
❌ **Incorrect:**
```python
def mousePressEvent(self, event): self.deleteLater()
```
✅ **Correct:**
```python
Update handles in-place or defer teardown outside event dispatch.
```

---

### P-CDE-QT6-006 Canvas Tool Lifecycle & Preview Encapsulation
**Description:** Canvas paint routines must not pump the Qt event loop via processEvents().

**Rationale:** Pumping processEvents() inside paint/draw causes reentrant Qt repaints and crashes.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-006-C-01 | Canvaspane modules do not invoke QApplication.processEvents() inside paint/draw methods. | Static | CanvasToolLifecycleRule |

#### Examples
❌ **Incorrect:**
```python
def paint(self, ...): QApplication.processEvents()
```
✅ **Correct:**
```python
Keep paint() pure and schedule updates via update().
```

---

### P-CDE-QT6-009 Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests
**Description:** Qt canvas unit tests instantiating QGraphicsScene should configure explicit scene bounds.

**Rationale:** Y-inversion mapping depends on deterministic scene height; unconfigured scenes yield 0-height artifacts.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-009-C-01 | Canvas unit tests using QGraphicsScene configure setSceneRect or virtual dimensions. | Static | QtCanvasTestCoordinateRule |

#### Examples
❌ **Incorrect:**
```python
scene = QGraphicsScene()  # without sceneRect or pane coordinate context
```
✅ **Correct:**
```python
scene = QGraphicsScene(0, 0, 1920, 1080)
```

---

### P-CDE-QT6-010 Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance
**Description:** PySide6 C++ binding method whitelists in pyproject.toml must remain deduplicated.

**Rationale:** Duplicate whitelist entries clutter compliance configuration and mask genuine C++ binding additions.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-010-C-01 | pyproject.toml pyside6_qt whitelist contains no duplicate method names. | Static | QtWhitelistHygieneRule |

#### Examples
❌ **Incorrect:**
```python
pyside6_qt = ["show", "show"]
```
✅ **Correct:**
```python
pyside6_qt = ["show", "hide"]
```

---

### P-DES-ARC-001 Standalone Scene Designer Layer & Package Isolation
**Description:** The pacdesigner package must remain strictly isolated from pacframework and demo_game.

**Rationale:** pacdesigner is developer tooling and must not leak into the headless engine runtime.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-001-C-01 | No file in src/pacframework/ or demo_game/ imports pacdesigner. | Static | DesignerLayerIsolationRule |
| P-DES-ARC-001-C-02 | No file in src/pacframework/, src/pacdesigner/, or demo_game/ imports paccli. | Static | DesignerLayerIsolationRule |

#### Examples
❌ **Incorrect:**
```python
from pacdesigner.canvas import CanvasWidget
```
✅ **Correct:**
```python
from pacframework.core.scene.scene_manager import SceneManager
```

---

### P-DES-ARC-002 Scene Designer Model Immutability
**Description:** Verify designer UI modifies scenes exclusively through commands and coordinators.

**Rationale:** Direct model mutations bypass the undo/redo stack and canvas dirty notifications.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-002-C-01 | Scene Designer UI never mutates scene models directly without undoable commands. | Static | DesignerArchitectureRule |

#### Examples
❌ **Incorrect:**
```python
scene.hotspots.append(item)
```
✅ **Correct:**
```python
command_stack.execute(AddHotspotCommand(hotspot=item))
```

---

### P-DES-ARC-003 Flow Coordinates Persistence & Scene Asset Integrity
**Description:** Scene YAML coordinate lists must use compact flow sequences, and referenced background assets must exist on disk.

**Rationale:** Keeps scene definitions human-readable and prevents runtime asset loading errors.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-003-C-01 | Coordinate lists in YAML use compact flow sequence style [x, y]. | Static | ScenePersistenceRule.check_text |
| P-DES-ARC-003-C-02 | Background images referenced in scene files exist in demo_game/assets/. | Static | ScenePersistenceRule.check_project |

#### Examples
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

---

### P-DES-ARC-004 Framework Layout Calculation Reuse (Single Source of Truth)
**Description:** Scene Designer must reuse pacframework.rendering drawbox/shadow math instead of duplicating it.

**Rationale:** Duplicating entity layout math causes editor-vs-runtime visual drift.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-004-C-01 | pacdesigner does not redefine calculate_drawbox_rect or calculate_entity_shadow_rect. | Static | DesignerLayoutReuseRule |

#### Examples
❌ **Incorrect:**
```python
def calculate_drawbox_rect(...): ...
```
✅ **Correct:**
```python
from pacframework.rendering import calculate_drawbox_rect
```
