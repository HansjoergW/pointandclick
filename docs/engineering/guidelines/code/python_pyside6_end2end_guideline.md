---
id: GDL-PYTHON-PYSIDE6-E2E
title: Guidelines for PySide6 End-to-End Testing
type: guideline
status: approved
description: Guidelines and architectural discipline for PySide6 End-to-End (E2E) automated tests in pacdesigner.
tags: [guidelines, engineering, python, pyside6, qt6, e2e, testing, pacdesigner]
prefix: CDE-E2E
enforcement: [tool, test, agent]
---

# PySide6 End-to-End Testing Guidelines

## CDE-E2E-001 Page Object Facade Discipline
**Description:** E2E test functions under `tests/functional/e2e/` must interact with the application exclusively through a high-level driver facade (`DesignerAppDriver`). Direct imports or direct calls to `PySide6.QtTest.QTest` inside E2E test modules are strictly forbidden to ensure UI interaction decoupling.

### Examples
#### Good
> [!TIP]
> Test drives interaction via driver facade methods.
```python
driver.select_walkbox()
driver.drag_selection(primary_index=0, delta_dx=20.0, delta_dy=-15.0)
driver.undo()
```

#### Bad
> [!WARNING]
> Direct QTest invocation in test function body.
```python
from PySide6.QtTest import QTest

QTest.mousePress(window._canvas_view.viewport(), Qt.MouseButton.LeftButton)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-001-C-01 | Verify no E2E test module directly imports or calls `QTest`. | Test | `tests/compliance/code/test_pyside6_e2e_guideline.py::test_e2e_modules_do_not_import_qtest` |

---

## CDE-E2E-002 Mandatory Step Announcements in E2E Scenarios
**Description:** Every discrete interaction step in an E2E test scenario corresponding to a documented Use Case must be announced via `driver.step("Step X: ...")`. This ensures clear live console output during interactive `--slowmo` observation and structured diagnostics.

### Examples
#### Good
> [!TIP]
> Every step announces narrative intent before executing action.
```python
driver.step("Step 1: Select walkbox entity and inspect initial coordinates")
driver.select_walkbox()
driver.step("Step 2: Drag selection by delta (dx=+20, dy=-15)")
driver.drag_selection(primary_index=0, delta_dx=20.0, delta_dy=-15.0)
```

#### Bad
> [!WARNING]
> Test executes actions silently without step announcements.
```python
driver.select_walkbox()
driver.drag_selection(primary_index=0, delta_dx=20.0, delta_dy=-15.0)
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-002-C-01 | Verify that every E2E test function invokes `driver.step(...)` at least once per scenario step. | Test | `tests/compliance/code/test_pyside6_e2e_guideline.py::test_e2e_functions_announce_steps` |

---

## CDE-E2E-003 Mandatory E2E Traceability Markers
**Description:** Every test function under `tests/functional/e2e/` must be decorated with both `@pytest.mark.e2e` and `@pytest.mark.usecase("UC-...")`. This guarantees bidirectional traceability between product Use Case specifications and automated test execution.

### Examples
#### Good
> [!TIP]
> Test decorated with both e2e and usecase markers.
```python
@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-001")
def test_walkbox_multi_vertex_drag_and_undo(designer_driver: DesignerAppDriver) -> None:
    ...
```

#### Bad
> [!WARNING]
> Missing e2e or usecase marker decoration.
```python
def test_walkbox_drag(designer_driver: DesignerAppDriver) -> None:
    ...
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-003-C-01 | Verify that all test functions under `tests/functional/e2e/` have `@pytest.mark.e2e` and `@pytest.mark.usecase`. | Test | `tests/compliance/code/test_pyside6_e2e_guideline.py::test_e2e_functions_have_traceability_markers` |

---

## CDE-E2E-004 Headed and Slow-Motion Compatibility
**Description:** All E2E test drivers and fixtures must execute in headless offscreen mode by default and support transparent interactive inspection via `--designer-headed` and `--slowmo <ms>`. Drivers must process Qt events and suspend capture during slow-motion logs to stream real-time visual progress without requiring manual flags.

### Examples
#### Good
> [!TIP]
> Driver paces operations, processes events, and suspends capture for live progress.
```python
if self._slowmo_ms > 0:
    with self._capsys.disabled():
        print(f"[E2E SlowMo] {message}", flush=True)
    self._qtbot.wait(self._slowmo_ms)
QApplication.processEvents()
```

#### Bad
> [!WARNING]
> Driver performs raw time.sleep() or blocks the Qt event thread without event pumping.
```python
time.sleep(1.0)  # Blocks Qt event loop and freezes UI window
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-004-C-01 | Verify driver uses QtBot pacing and processEvents rather than time.sleep in test harness. | Test | `tests/compliance/code/test_pyside6_e2e_guideline.py::test_driver_uses_qtbot_pacing` |

---

## CDE-E2E-005 Sub-Pixel Quantization Tolerance in UI Drag Assertions
**Description:** Assertions on geometric coordinates resulting from interactive mouse drag gestures must account for discrete viewport pixel quantization under arbitrary zoom transforms by using a realistic tolerance ($\le 1.0\text{ px}$). Strict floating-point equality (`< 1e-3`) is forbidden for UI-driven mouse drags as integer screen movement maps fractionally across zoom scaling.

### Examples
#### Good
> [!TIP]
> Assert coordinate displacement with realistic 1.0 pixel quantization tolerance.
```python
assert abs(v0_moved[0] - (v0_init[0] + 20.0)) <= 1.0
assert abs(v0_moved[1] - (v0_init[1] + 15.0)) <= 1.0
```

#### Bad
> [!WARNING]
> Exact sub-millimeter float equality on interactive UI drag gestures.
```python
assert abs(v0_moved[0] - (v0_init[0] + 20.0)) < 1e-3  # Fails due to zoom quantization!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-005-C-01 | Verify that E2E geometric drag assertions avoid strict `< 1e-3` float checks on mouse-displaced coordinates. | Agent | Verified in E2E test reviews and test suites. |

---

## CDE-E2E-006 Synthetic Texture & Asset Integrity
**Description:** Synthetic fixtures generating temporary images or background textures for E2E sandbox projects must create fully valid binary images verified via `QImage.isNull() == False`. Truncated, hand-crafted, or invalid base64 payloads trigger silent Qt `libpng` read errors and leave viewports empty.

### Examples
#### Good
> [!TIP]
> Generate valid PNG programmatically via QImage or verified base64 payload.
```python
img = QImage(320, 180, QImage.Format.Format_RGB32)
img.fill(QColor(60, 60, 80))
img.save(str(bg_dir / "room_test.png"), "PNG")
```

#### Bad
> [!WARNING]
> Hand-crafted truncated base64 string causing libpng read error.
```python
with open("bg.png", "wb") as f:
    f.write(base64.b64decode("iVBORw0KGgoAAAANSUh...truncated"))  # libpng read error!
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-E2E-006-C-01 | Verify that synthetic image files generated in test fixtures produce non-null QImage instances. | Test | `tests/compliance/code/test_pyside6_e2e_guideline.py::test_synthetic_textures_are_valid` |


