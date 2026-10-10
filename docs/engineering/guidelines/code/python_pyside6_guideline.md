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
