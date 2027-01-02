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

### P-CDE-QT6-012 Headless Qt Modal and Native Dialog Isolation in Tests
**Description:** PySide6 tests must never invoke blocking native QFileDialog or QMessageBox static dialogs directly; always monkeypatch dialog methods in headless CI.

**Rationale:** Native OS modal dialogs stall headless pytest/CI runs indefinitely when triggered unmocked.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-012-C-01 | No direct QFileDialog.get* or QMessageBox modal calls inside tests/functional/. | Static | QtHeadlessModalDialogRule |

#### Examples
❌ **Incorrect:**
```python
QFileDialog.getOpenFileName(window, 'Open')
```
✅ **Correct:**
```python
monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *a, **kw: (str(p), ''))
```

---

### P-CDE-QT6-013 Two-Tier Qt Spinner Dispatch and Preview Reentrancy Guard
**Description:** Inspector widgets must not push QUndoCommands directly from valueChanged slots, and classes using _is_previewing must guard refresh() against overwriting committed snapshots.

**Rationale:** Pushing undo commands on valueChanged floods QUndoStack; omitting _is_previewing in refresh() overwrites _committed_snapshot and silently drops Tier-2 undo commits.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-013-C-01 | Slots connected to valueChanged do not invoke push_command directly. | Static | QtSpinnerTwoTierDispatchRule |
| P-CDE-QT6-013-C-02 | Inspector classes using _is_previewing check _is_previewing inside refresh(). | Static | QtSpinnerTwoTierDispatchRule |

#### Examples
❌ **Incorrect:**
```python
def refresh(self): self._committed = self._read()  # misses self._is_previewing guard
```
✅ **Correct:**
```python
def refresh(self):
    if not shiboken6.isValid(self) or self._is_previewing:
        return
```

---

### P-CDE-QT6-014 PySide6 Shiboken Child Lifecycle Guarding in Inspectors
**Description:** Concrete QWidget inspector classes under src/pacdesigner/inspector/ must guard refresh() with shiboken6.isValid(self) to prevent RuntimeError when C++ widgets are replaced dynamically.

**Rationale:** Replacing inspector widgets inside QScrollArea deletes underlying C++ child widgets; deferred refresh() calls crash with libshiboken RuntimeError without shiboken6.isValid(self).

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-014-C-01 | Concrete inspector widget refresh() methods check shiboken6.isValid(self). | Static | QtShibokenLifecycleGuardRule |

#### Examples
❌ **Incorrect:**
```python
def refresh(self) -> None:
    self._spin.setValue(0)  # crashes if C++ widget deleted
```
✅ **Correct:**
```python
def refresh(self) -> None:
    if not shiboken6.isValid(self):
        return
```

---

### P-CDE-QT6-015 Headless Qt Widget Visibility Discipline in Tests
**Description:** Headless pacdesigner tests must assert 'not widget.isHidden()' instead of 'widget.isVisible()', because unshown parent windows cause isVisible() to return False.

**Rationale:** In headless PySide6 tests where MainWindow is not explicitly show()n, widget.isVisible() evaluates to False even after setVisible(True).

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-015-C-01 | No .isVisible() calls in pacdesigner test suites under tests/functional/. | Static | QtHeadlessVisibilityRule |

#### Examples
❌ **Incorrect:**
```python
assert section.isVisible() is True
```
✅ **Correct:**
```python
assert not section.isHidden()
```

---

### P-CDE-QT6-016 Canvas Element State Preservation and In-Place Visibility Updates
**Description:** Geometry rebuild methods under src/pacdesigner/canvaspane/ must preserve sub-entity vertex selection via VertexSelectableElement, and visibility callbacks must mutate visibility in-place.

**Rationale:** Rebuilding canvas elements without restoring VertexSelectableElement indices drops active handle selection after a single nudge, and replacing elements on visibility toggles destroys state.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-016-C-01 | Geometry rebuild methods (_rebuild_geometry or _rebuild_* invoking project_geometry_elements) capture VertexSelectableElement / selected_vertex_indices and call restore_selected_vertex_indices. | Static | CanvasStatePreservationRule |
| P-CDE-QT6-016-C-02 | Visibility callbacks (_on_*visibility*, _update_*visibility*) under src/pacdesigner/canvaspane/ mutate visibility in-place without calling _rebuild_all, _rebuild_geometry, remove_element, add_element, or clear. | Static | CanvasStatePreservationRule |

#### Examples
❌ **Incorrect:**
```python
def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:
    self._rebuild_all()  # tears down existing elements and selection
```
✅ **Correct:**
```python
def _on_layer_visibility_changed(self, *, layer_name: str, visible: bool) -> None:
    elem.set_visible_in_guide_pane(visible=visible)
```

---

### P-CDE-QT6-017 Unified Inspector SpinBox Usage in Scene Designer
**Description:** Modules under src/pacdesigner/ must instantiate InspectorSpinBox or InspectorDoubleSpinBox instead of raw QSpinBox or QDoubleSpinBox (except inside numeric_spinbox.py).

**Rationale:** Raw Qt spinboxes enable keyboardTracking by default and enforce OS-locale decimal parsing, causing mid-typing canvas overwrites and broken float editing.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-QT6-017-C-01 | No direct QSpinBox(...) or QDoubleSpinBox(...) instantiation under src/pacdesigner/ outside src/pacdesigner/inspector/numeric_spinbox.py. | Static | InspectorSpinBoxUsageRule |

#### Examples
❌ **Incorrect:**
```python
spin = QDoubleSpinBox(self)
```
✅ **Correct:**
```python
spin = InspectorDoubleSpinBox(parent=self)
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

---

### P-DES-ARC-005 Designer Command Live UI-Wiring Completeness
**Description:** Every concrete BaseCommand subclass under src/pacdesigner/commands/ must be referenced by at least one live UI module in src/pacdesigner/ outside commands/.

**Rationale:** Prevents orphaned QUndoCommand classes that pass isolated unit tests while remaining unwired from context menus, inspectors, or canvas interactions.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-005-C-01 | All concrete BaseCommand subclasses in src/pacdesigner/commands/ have live UI callers. | Static | DesignerCommandWiringRule |

#### Examples
❌ **Incorrect:**
```python
class CreateCutsceneCommand(BaseCommand): ...  # 0 callers in src/pacdesigner/
```
✅ **Correct:**
```python
tree_view.create_cutscene() -> context.push_command(CreateCutsceneCommand(...))
```

---

### P-DES-ARC-006 Inspector Mutations Must Route Through DocumentContext.push_command
**Description:** Modules under src/pacdesigner/inspector/ must dispatch persistent document mutations through context.push_command(command=...) rather than calling raw DocumentContext mutators or undo_stack.push.

**Rationale:** Calling raw DocumentContext mutators bypasses QUndoStack completely, breaking Ctrl+Z/Ctrl+Y, while pushing directly to undo_stack skips DocumentContext's centralized command chokepoint.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DES-ARC-006-C-01 | Forbids calls to raw DocumentContext mutators (update_*, add_*, delete_*, remove_*, move_*) on self._context / context in inspector modules. | Static | InspectorUndoCommandRule |
| P-DES-ARC-006-C-02 | Forbids direct .undo_stack.push(...) calls in inspector modules; use context.push_command(command=...) instead. | Static | InspectorUndoCommandRule |

#### Examples
❌ **Incorrect:**
```python
self._context.update_drawing_properties(drawing_id=self._id, drawbox=box)
self._context.undo_stack.push(cmd)
```
✅ **Correct:**
```python
cmd = UpdateDrawingDrawboxCommand(context=self._context, drawing_id=self._id, new_drawbox=box)
self._context.push_command(command=cmd)
```
