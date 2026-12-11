---
name: pyside6-guide
description: Quick reference, ground-truth rules, and runtime introspection helper for PySide6 in pacdesigner.
---

# PySide6 Guide & Runtime Introspection Helper

This skill provides ground-truth guidance for writing PySide6 (Qt 6.10+) applications in `pacdesigner`.

## Core Guidelines
1. **Keyword-Only Contracts:** Use keyword arguments where possible; adhere to clean architecture.
2. **Signals & Slots:** Prefer modern Qt signal connection syntax: `sender.signal_name.connect(receiver_slot)`.
3. **GraphicsView Framework:**
   - Backgrounds: Use `QGraphicsPixmapItem`.
   - Polygons/Shapes: Subclass `QGraphicsPolygonItem` or `QGraphicsItem` with custom `paint()` and `boundingRect()`.
   - Interactive vertex handles: Subclass `QGraphicsEllipseItem` with `ItemIsMovable` and `ItemSendsGeometryChanges` flags.
4. **Introspection Script:**
   - Run `poetry run python .agents/skills/pyside6-guide/scripts/inspect_pyside6.py <module>.<class>` to verify methods and signatures.
5. **UI Method Decomposition & Helper Patterns (CDE-PYT-021):**
   - Canvas/Inspector update routines (e.g. `rebuild_scene_items()`) must proactively decompose layer loading, item creation, and coordinate transforms into dedicated private helper methods (e.g. `_load_background_layer()`, `_update_walkbox_item()`, `_update_hotspot_items()`).
   - Monolithic render methods combining multiple visual concerns violate Ruff complexity rules (max 12 branches `PLR0912`, max 50 statements `PLR0915`).
6. **PySide6 Coding Standards & Lifecycle Invariants (CDE-QT6):**
   - Adhere to [python_pyside6_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/code/python_pyside6_guideline.md).
   - **`P-CDE-QT6-001`**: Update inspector widgets in-place with `blockSignals(True)` rather than removing layout rows inside signal callbacks.
   - **`P-CDE-QT6-002`**: Keep interactive canvas item `pos()` at `(0, 0)` scene origin to prevent runaway offset accumulation during drags.
   - **`P-CDE-QT6-003`**: In model synchronization routines, update existing vertex handles in-place when vertex counts match rather than tearing down active items during mouse interactions.
   - **`P-CDE-QT6-004`**: Use native Qt `Signal`s on `QObject` subclasses instead of manual callback lists; use `Signal(object)` for nullable parameters (`str | None`, `Path | None`).
   - **`P-CDE-QT6-005`**: Restrict `beginResetModel()` strictly to whole-document resets; emit `dataChanged` or row operations for granular updates.
   - **`P-CDE-QT6-006`**: Canvas tools / interaction modes must implement explicit `activate()` / `deactivate()` lifecycles, manage viewport cursor shapes cleanly, and isolate temporary drawing previews from persistent state.
   - **`P-CDE-QT6-007`**: Execute scene mutations via `QUndoCommand`s on a central `QUndoStack`; commit discrete commands on mouse release (`mouseReleaseEvent`), preventing intermediate drag coordinates from flooding the undo stack. Symmetrically implement `redo()` and `undo()`, emitting `DocumentContext` signals to synchronize canvas and inspector views.
   - **Slot Adapters & Zero-Positional Args (`LL-IMP-007` / `COD-PYT-004`)**: Define multi-argument receiver slots as keyword-only (`*, param: type`) and connect Qt signals via lambda adapters (`signal.connect(lambda val: self._slot(param=val))`).

## Coordinate System Mapping (Arcade vs. Qt)
- **Arcade / Game Space:** Bottom-left origin `(0, 0)`, Y axis points **UP**.
- **Qt GraphicsView Space:** Top-left origin `(0, 0)`, Y axis points **DOWN**.
- **Transformation Formulae:**
  ```python
  def to_qt_coords(x: float, y: float, scene_height: float) -> tuple[float, float]:
      """Convert Arcade bottom-left game coords to Qt top-left canvas coords."""
      return (x, scene_height - y)

  def to_game_coords(x: float, y: float, scene_height: float) -> tuple[float, float]:
      """Convert Qt top-left canvas coords to Arcade bottom-left game coords."""
      return (x, scene_height - y)
  ```
- **Origin Invariant:** Always anchor interactive `QGraphicsItem` instances at `(0, 0)` in scene space (`P-CDE-QT6-002`) and compute polygon/vertex coordinates in absolute scene coordinates.

## Headless Testing Patterns (`pytest-qt`)
- **Fixtures:** Always use `qapp` and `qtbot` fixtures from `pytest-qt` in tests under `tests/functional/unit/pacdesigner/`.
- **Headless Environment:** Ensure tests run cleanly in headless CI without display errors (`QT_QPA_PLATFORM=offscreen`).
- **Modal Dialog Mocking (`LL-IMP-003`):**
  - Never call blocking modal `exec()` methods (like `QFileDialog.getOpenFileName`, `QMessageBox.warning`, or `QDialog.exec()`) directly in automated test paths.
  - Mock native dialogs using `unittest.mock.patch.object` returning predictable responses (e.g. `mock_box.warning.return_value = QMessageBox.StandardButton.Ok`).
- **Signal Verification:** Use `qtbot.waitSignal()` or `with qtbot.waitSignals([...]):` to assert asynchronous Qt signal emission deterministically.

## Teardown & Memory Safety
- **Signal Callback Re-entrancy:** Never delete (`deleteLater()`), remove from layout, or destroy widgets/items directly from inside their own signal callbacks or while an event loop cycle is active.
- **Block Signals During Programmatic Updates:** When updating forms/inspectors from model events, wrap assignments with `widget.blockSignals(True)` / `widget.blockSignals(False)` to avoid firing unintended feedback loops (`P-CDE-QT6-001`).
