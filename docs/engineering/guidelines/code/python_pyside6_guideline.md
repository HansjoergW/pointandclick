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

---

## CDE-QT6-008 Keyword-Only Qt Slot Signatures and Lambda Signal Adapters
**Description:** Qt signal emissions pass arguments positionally to connected slots. In our codebase, zero-positional argument policies (`COD-PYT-004`) forbid positional parameter declarations on methods. Defining internal slot methods with positional arguments violates linter rules, whereas defining them keyword-only (`def _on_event(self, *, item_id: str)`) raises runtime `TypeError` when connected directly to Qt signals (`signal.connect(self._on_event)`). When connecting Qt signals to internal receiver methods, always declare receiver slots as keyword-only (`*, <param>: <type>`) and connect them via an explicit lambda adapter (`signal.connect(lambda val: self._on_event(param=val))`).

### Examples
#### Good
> [!TIP]
> Keyword-only slot definition paired with an explicit lambda signal adapter.
```python
def _on_hotspot_changed(self, *, hotspot_id: str) -> None:
    ...

self._context.hotspot_changed.connect(lambda hs_id: self._on_hotspot_changed(hotspot_id=hs_id))
```

#### Bad
> [!WARNING]
> Positional slot definitions or connecting keyword-only slots directly to positional Qt signals.
```python
# Fails Ruff PLR0913 / COD-PYT-004:
def _on_hotspot_changed(self, hotspot_id: str) -> None: ...
self._context.hotspot_changed.connect(self._on_hotspot_changed)

# Or raises runtime TypeError:
def _on_hotspot_changed(self, *, hotspot_id: str) -> None: ...
self._context.hotspot_changed.connect(self._on_hotspot_changed)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-008-C-01 | Verify receiver slots connected via lambdas maintain keyword-only declarations. | Test | `tests/compliance/code/test_pyside6_guidelines.py::test_lambda_signal_adapters_use_keyword_arguments` |

---

## CDE-QT6-009 Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests
**Description:** PySide6 `QGraphicsScene` / `QGraphicsItem` interactions reconcile bottom-left game space ($Y$ up) and top-left Qt space ($Y$ down) by inverting $Y$ against scene height: $y_{\text{qt}} = H_{\text{scene}} - y_{\text{game}}$. Unit and functional tests simulating mouse events or asserting scene positions must NEVER hardcode raw bottom-left game coordinates into Qt event fixtures. Tests must convert coordinates using `scene.to_qt_coords(x=..., y=...)` or explicitly calculate with the mock scene height ($H - y$).

### Examples
#### Good
> [!TIP]
> Converting game coordinates to Qt space before constructing mouse press events.
```python
qt_x, qt_y = scene.to_qt_coords(x=100.0, y=10.0)
press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
press_event.setScenePos(QPointF(qt_x, qt_y))
```

#### Bad
> [!WARNING]
> Hardcoding game-space coordinates directly into Qt scene event positions.
```python
press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
press_event.setScenePos(QPointF(100.0, 10.0))  # Mismatches inverted Qt coordinates!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-009-C-01 | Verify canvas mouse interaction tests perform coordinate inversion via scene converter or scene height. | Agent | Test review & QA gate |

---

## CDE-QT6-010 Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance
**Description:** Native PySide6 C++ binding methods (such as `QPainterPath.moveTo`, `lineTo`, `QGraphicsItemGroup.removeFromGroup`, `QBoxLayout.takeAt`, `removeWidget`, `QPainter.drawText`, `setSectionResizeMode`, or `resizeSection`) do not accept Python keyword arguments at runtime and fail if invoked with kwargs, but raise `[CDE-PYT-007]` positional call violations in static compliance tests if invoked positionally without whitelisting. Whenever new native Qt methods are introduced, verify and register them upfront in `pyproject.toml` under `[tool.compliance.keyword_only_calls]` `pyside6_qt`.

### Examples
#### Good
> [!TIP]
> Whitelisting native C++ methods in pyproject.toml under pyside6_qt.
```toml
# pyproject.toml
[tool.compliance.keyword_only_calls]
pyside6_qt = [
    ..., "moveTo", "lineTo", "removeWidget", "takeAt", "removeFromGroup", "drawText"
]
```

#### Bad
> [!WARNING]
> Calling unwhitelisted native Qt methods positionally, failing CDE-PYT-007.
```python
path.moveTo(pt1)  # Violates CDE-PYT-007 if moveTo is missing from pyproject.toml
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-010-C-01 | Verify native Qt methods called positionally are registered in pyproject.toml whitelist. | Test | `tests/compliance/code/test_python_guidelines.py::test_parameter_encapsulation_zero_positional_calls` |

---

## CDE-QT6-011 Disable stretchLastSection for Fixed Trailing Columns in Multi-Column TreeViews
**Description:** In `QTreeView` / `QHeaderView`, `stretchLastSection` is enabled (`True`) by default. When configuring multi-column tree views with trailing fixed-width columns (e.g. Game and Guide visibility toggle columns), the trailing columns will silently ignore `setSectionResizeMode(ResizeMode.Fixed)` and `resizeSection()` unless `setStretchLastSection(False)` is explicitly called on the header before setting section modes.

### Examples
#### Good
> [!TIP]
> Disabling stretchLastSection before configuring fixed trailing columns.
```python
header = self.header()
header.setStretchLastSection(False)
header.setSectionResizeMode(COL_LABEL, QHeaderView.ResizeMode.Stretch)
header.setSectionResizeMode(COL_GAME, QHeaderView.ResizeMode.Fixed)
header.resizeSection(COL_GAME, 50)
header.setSectionResizeMode(COL_GUIDE, QHeaderView.ResizeMode.Fixed)
header.resizeSection(COL_GUIDE, 50)
```

#### Bad
> [!WARNING]
> Setting fixed resize modes while stretchLastSection remains True, causing columns to stretch.
```python
header = self.header()
# Missing header.setStretchLastSection(False)!
header.setSectionResizeMode(COL_GUIDE, QHeaderView.ResizeMode.Fixed)
header.resizeSection(COL_GUIDE, 50)  # Ignored; trailing column stretches to fill viewport!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-QT6-011-C-01 | Verify multi-column tree views with fixed trailing columns explicitly disable stretchLastSection. | Test | `tests/compliance/code/test_pyside6_guidelines.py` |

