---
id: GDL-PYTHON-PYSIDE6
title: Guidelines for PySide6 Desktop Applications
type: guideline
status: approved
description: Guidelines and lifecycle invariants for PySide6 applications in pacdesigner.
tags: [guidelines, engineering, python, pyside6, qt6, pacdesigner]
enforcement: [tool, test, agent]
prefix: CDE-QT6
---

# PySide6 Desktop Application Guidelines

## CDE-QT6-001 In-Place Widget Update & Signal Blocking
**Description:** Dynamic property inspectors and form editors must update existing form widgets in-place with `blockSignals(True)` rather than destroying or removing layout rows inside signal callbacks. Tearing down child widgets during active Qt event dispatch causes fatal application crashes.

### Examples
#### Good
> [!TIP]
> Updating spinner values in-place with signal blocking.
```python
for (x_spin, y_spin), vertex in zip(self._spinners, walkbox.vertices):
    x_spin.blockSignals(True)
    x_spin.setValue(vertex.x)
    x_spin.blockSignals(False)
```

#### Bad
> [!WARNING]
> Tearing down form layout rows inside signal handlers.
```python
while self._layout.rowCount() > 0:
    self._layout.removeRow(0)  # Deletes active widget handling event!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-001-C-01 | Verify property inspectors update matching widget collections in-place with signals blocked. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-002 GraphicsItem Coordinate Origin Discipline
**Description:** Custom interactive polygon/shape items representing scene entities must maintain their `pos()` at scene origin `(0, 0)` and store coordinates on polygon vertices. Accumulating continuous relative translations on `pos()` causes exponential offset drift during drags.

### Examples
#### Good
> [!TIP]
> Maintaining item position at scene origin and calculating net polygon translation.
```python
self.setPos(0.0, 0.0)
new_poly = [QPointF(x + dx, y + dy) for x, y in self._initial_vertices]
self.setPolygon(QPolygonF(new_poly))
```

#### Bad
> [!WARNING]
> Accumulating translation onto already-shifted polygon vertices.
```python
# offset is added to already shifted pos() repeatedly
coords = [(x + self.pos().x(), y + self.pos().y()) for x, y in self._current_poly]
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-002-C-01 | Verify interactive canvas items keep pos at origin or decouple relative drag deltas. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-003 Interactive GraphicsItem In-Flight Tear-Down Guard
**Description:** Scene model rebuild callbacks must check whether graphics items and child vertex handles already exist and update them in-place when vertex counts match. Re-creating handles while Qt is in the middle of dispatching mouse grab events breaks drag gestures and leads to orphaned items.

### Examples
#### Good
> [!TIP]
> Reusing existing handles when count matches during model synchronisation.
```python
if len(self._handles) == len(vertices):
    for handle, pt in zip(self._handles, vertices):
        handle.setPos(pt)
    return
```

#### Bad
> [!WARNING]
> Unconditionally removing and re-creating handles on every model update.
```python
for h in self._handles:
    self.scene().removeItem(h)
self._handles = [VertexHandleItem(...) for pt in vertices]
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-003-C-01 | Verify graphics items update handle positions in-place when vertex count is invariant. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-004 Native Signals Over Manual Callback Lists
**Description:** State managers, document contexts, and controllers in `pacdesigner` must inherit from `QObject` and use native Qt `Signal`s for event dispatch instead of custom Python callback lists. Native signals enable queued thread connections, automatic lifetime/disconnection handling upon widget destruction, and idiomatic Qt event delivery.

### Examples
#### Good
> [!TIP]
> Subclassing QObject and exposing class-level typed Qt Signals.
```python
class DocumentContext(QObject):
    scene_loaded = Signal()
    selection_changed = Signal(object)  # payload: str | None
    dirty_changed = Signal(bool)
```

#### Bad
> [!WARNING]
> Maintaining manual callback lists and bespoke subscriber methods.
```python
class DocumentContext:
    def __init__(self):
        self._on_scene_changed_callbacks: list[Callable[[], None]] = []

    def subscribe_scene_changed(self, callback: Callable[[], None]) -> None:
        self._on_scene_changed_callbacks.append(callback)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-004-C-01 | Verify state managers and context classes inherit QObject and use Qt Signals instead of callback lists. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-005 Granular Model Notifications Over ResetModel
**Description:** Implementations of `QAbstractItemModel` must restrict `beginResetModel()` strictly to whole-document resets (loading a new file or clearing the workspace). Granular property and structural modifications must emit `dataChanged`, `beginInsertRows`, or `beginRemoveRows` to prevent collapsing expanded trees and destroying active selections.

### Examples
#### Good
> [!TIP]
> Emitting dataChanged for updated nodes rather than resetting the model.
```python
index = self.createIndex(row, 0, target_node)
self.dataChanged.emit(index, index, [Qt.ItemDataRole.DisplayRole])
```

#### Bad
> [!WARNING]
> Calling beginResetModel() on every minor coordinate or property adjustment.
```python
def update_walkbox(self):
    self.beginResetModel()  # Collapses tree, clears selection!
    self._rebuild_nodes()
    self.endResetModel()
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-005-C-01 | Verify QAbstractItemModel subclasses do not call beginResetModel in fine-grained update methods. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-006 Canvas Tool Lifecycle & Preview Encapsulation
**Description:** Interactive canvas manipulation modes (selection, point manipulation, polygon drawing) must be encapsulated in dedicated tool objects implementing explicit `activate()` and `deactivate()` lifecycle methods. Tools must manage viewport cursor shapes cleanly on transitions, calculate geometry in Scene coordinates, and keep temporary drawing previews out of persistent document state until explicitly committed.

### Examples
#### Good
> [!TIP]
> Encapsulating tool activation with cursor management and cleaning up temporary preview items on deactivation.
```python
class CreateHotspotTool(CanvasTool):
    def activate(self, *, view: SceneCanvasView, scene: SceneGraphicsScene) -> None:
        self._view = view
        self._scene = scene
        self._view.setCursor(Qt.CursorShape.CrossCursor)

    def deactivate(self) -> None:
        self._cleanup_preview_items()
        if self._view is not None:
            self._view.unsetCursor()
        self._view = None
        self._scene = None
```

#### Bad
> [!WARNING]
> Hardcoding disparate mode branches directly inside viewport mouse events or leaving preview items orphaned across mode switches.
```python
def mousePressEvent(self, event):
    if self.mode == "draw":
        # inlined drawing logic inside view without cleanup lifecycle
        pass
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-006-C-01 | Verify canvas tools provide activate/deactivate lifecycle methods and clean up preview items. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

---

## CDE-QT6-007 QUndoCommand Architecture & Discrete Gesture Commit
**Description:** Scene mutations in `pacdesigner` must be executed as reversible command objects inheriting from `QUndoCommand` and managed by a centralized `QUndoStack`. Interactive mouse drags (such as moving vertex handles or translating polygons) must provide continuous visual feedback during movement without pushing commands onto the stack on every mouse-move event. Instead, a single discrete command must be pushed upon mouse button release (`mouseReleaseEvent`), preventing intermediate coordinate shifts from polluting undo history. Undoing or redoing any command must update underlying scene models and emit granular Qt signals to maintain bi-directional synchrony between canvas and inspector panels.

### Examples
#### Good
> [!TIP]
> Recording drag start position and committing exactly one reversible command on mouse release.
```python
def mousePressEvent(self, event: QGraphicsSceneMouseEvent) -> None:
    self._drag_start_pos = self.pos()
    super().mousePressEvent(event)

def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent) -> None:
    super().mouseReleaseEvent(event)
    if self._drag_start_pos is not None and self.pos() != self._drag_start_pos:
        cmd = MoveVertexCommand(
            context=self._context,
            index=self._index,
            old_pos=self._drag_start_pos,
            new_pos=self.pos(),
        )
        self._context.push_command(command=cmd)
        self._drag_start_pos = None
```

#### Bad
> [!WARNING]
> Pushing a new undo command on every single pixel delta during dragging.
```python
def itemChange(self, change, value):
    if change == ItemPositionChange:
        # Floods QUndoStack with hundreds of micro-commands!
        self.context.undo_stack.push(MoveVertexCommand(...))
    return super().itemChange(change, value)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-007-C-01 | Verify command classes inherit from QUndoCommand and implement undo and redo methods. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |
