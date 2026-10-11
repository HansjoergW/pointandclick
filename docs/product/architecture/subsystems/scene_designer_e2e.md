---
id: ARC-SCENE-DESIGNER-E2E
title: "Scene Designer End-to-End Testing Architecture (pacdesigner E2E)"
type: architecture
status: approved
description: "Architectural specification for pacdesigner End-to-End (E2E) testing, covering PySide6 QtTest/pytest-qt harness, headless vs. headed execution with slow-motion, sandbox isolation, Action-State DSL Page Object driver, and QA failure diagnostics."
tags: [architecture, testing, e2e, pacdesigner, pyside6, pytest-qt, harness, usecases]
---

# Scene Designer End-to-End Testing Architecture (`pacdesigner` E2E)

## 1. Overview & Objectives

The `pacdesigner` suite is an interactive desktop authoring tool with rich presentation state, bi-directional signal synchronization, graphics-view coordinate mapping, and modal dialogs.
Unit tests isolate individual widgets and controllers, but **End-to-End (E2E) tests** validate complete user workflows across the full application stack:
`MainWindow` $\longleftrightarrow$ `SceneCanvasView` / `SceneGraphicsScene` $\longleftrightarrow$ `DocumentContext` $\longleftrightarrow$ `QUndoStack` $\longleftrightarrow$ Inspector Panels $\longleftrightarrow$ File IO.

### Architectural Goals:
1. **Flake-Free Determinism:** Test execution relies on Qt signal spying, condition waits, and event loop draining (`pytest-qt`) rather than arbitrary sleeps.
2. **Dual-Mode Execution (Headless & Headed):**
   - **Headless Mode (`QT_QPA_PLATFORM=offscreen`):** Default execution mode for automated QA gates and continuous integration, executing without stealing desktop focus or opening visible windows.
   - **Headed Mode (`--designer-headed`):** Developer visual debug mode rendering visible windows, combined with `--slowmo <ms>` pacing to watch mouse gestures, selection boxes, and coordinate changes in real-time.
3. **Sandbox Isolation:** Tests run against isolated, synthetic file system environments (`tmp_path`) and never pollute project repositories or demo game assets.
4. **Action-State DSL (Page Object Pattern):** High-level semantic driver (`DesignerAppDriver`) provides a readable facade over raw Qt event simulation, matching declarative Use Case definitions 1:1.

---

## 2. Core Architecture & Component Diagram

```mermaid
graph TD
    subgraph TestRunner["Pytest E2E Execution Layer"]
        TestFunc["Test Function (@pytest.mark.usecase)"]
        Driver["DesignerAppDriver (Page Object / DSL)"]
        Conftest["conftest.py (Sandbox & Qt Fixtures)"]
    end

    subgraph PacDesignerApp["pacdesigner Application Under Test"]
        Win["MainWindow (PySide6)"]
        Canvas["SceneCanvasView & SceneGraphicsScene"]
        Inspectors["InspectorPanel & PolygonDetailWidget"]
        DocCtx["DocumentContext & SceneIO"]
        Undo["QUndoStack"]
    end

    subgraph SandBoxEnv["Isolated Sandbox File System"]
        TempProject["tmp_path / synthetic_project"]
        SceneFiles["room_test.yaml & game_config.yaml"]
    end

    TestFunc --> Driver
    Conftest --> Win
    Conftest --> TempProject
    Driver --> Win
    Driver --> Canvas
    Driver --> Inspectors
    Driver --> DocCtx
    Driver --> Undo
    DocCtx --> SceneFiles
```

### Component & Signal Data-Flow Map (Load, Rebuild & Viewport Lifecycle)

To eliminate exploratory call-graph inspection overhead during test authoring and maintenance, this map details the exact sequence triggered by `context.load_scene(...)`:

```text
[ Test / Conftest Setup ]
        │
        ▼
DocumentContext.load_scene(path)
        │
        ├─► SceneIO.load_scene(path) -> SceneModel
        │
        ├─► Sets self._current_scene = scene_model
        │
        └─► Emits scene_loaded(SceneModel)
                │
                ├────────────────────────────────────────┐
                ▼                                        ▼
   MainWindow._on_scene_loaded()          SceneGraphicsScene._on_scene_loaded()
        │                                        │
        ├─► Sets window title (scene id)          ├─► Clears existing QGraphicsItems
        │                                        │
        ├─► Updates Inspector / Tree panels      ├─► SceneLayerManager.rebuild_scene_items()
        │                                        │      ├─► Background QGraphicsPixmapItem
        │                                        │      ├─► Scenery / Drawings QGraphicsItems
        │                                        │      ├─► Walkbox QGraphicsPolygonItem & handles
        │                                        │      └─► Hotspot QGraphicsPolygonItems & handles
        │                                        │
        │                                        └─► Updates scene rect bounds (320x180)
        │
        ▼
   SceneCanvasView.zoom_to_fit()
        │
        ├─► Computes scale factor to fit sceneRect into viewport widget
        ├─► Centers viewport on scene center (QGraphicsView.centerOn)
        └─► Ready for QTest / DesignerAppDriver interaction
```

---

## 3. Four Core QA Pillars for UI E2E Testing

Desktop UI automation is prone to unique failure modes. The `pacdesigner` E2E harness addresses these with four foundational pillars:

### Pillar 1: Deterministic Modal Dialog Interception
- **Problem:** Native desktop dialogs (`QFileDialog.getOpenFileName`, `QMessageBox.warning`) block the Qt event thread modally (`exec()`). In headless offscreen environments, this causes tests to freeze indefinitely (`LL-IMP-003`).
- **Architecture:** The E2E harness equips `DesignerAppDriver` with deterministic dialog interceptors. File open/save actions and discard confirmation prompts resolve predetermined paths or standard answers (`Yes` / `No` / `Save` / `Discard`) without blocking the event loop.

### Pillar 2: Dynamic Scene-to-Viewport Coordinate Mapping
- **Problem:** `QGraphicsView` user inputs (`QTest.mouseClick`, `QTest.mousePress`, `QTest.mouseMove`) operate on viewport widget coordinates in pixels. Canvas panning, zoom factors, window resizing, or High-DPI screen scaling make hardcoded pixel coordinates brittle and flaky.
- **Architecture:** `DesignerAppDriver` never uses hardcoded pixel offsets for canvas interactions. All clicks and drag gestures compute coordinates dynamically by querying graphics items in scene space and mapping them through the viewport:
  ```python
  handle_scene_pos = handle_item.scenePos()
  viewport_point = canvas_view.mapFromScene(handle_scene_pos)
  QTest.mousePress(canvas_view.viewport(), Qt.MouseButton.LeftButton, pos=viewport_point)
  ```

### Pillar 3: Discrete Event Queue Pumping during Gestures
- **Problem:** Drag gestures require sequential `mousePressEvent` $\rightarrow$ `mouseMoveEvent` (intermediate drag) $\rightarrow$ `mouseReleaseEvent` (atomic command commit). Firing these events back-to-back without pumping the Qt event loop causes Qt to compress or discard intermediate drag signals.
- **Architecture:** `DesignerAppDriver.drag_selection()` explicitly calls `QApplication.processEvents()` (or `qtbot.wait(10)`) between press, move, and release steps, guaranteeing that handle tracking, scene update signals, and `QUndoStack` commits fire deterministically.

### Pillar 4: Offscreen Failure Capture & Visual Diagnostics
- **Problem:** Headless tests run invisibly. When a coordinate assertion or selection check fails, stack traces reveal what went wrong, but cannot show visual glitches (e.g., misaligned layers, open dialogs, unselected handles).
- **Architecture:** `tests/functional/e2e/pacdesigner/conftest.py` integrates a `pytest_runtest_makereport` hook. Upon test failure, the harness executes `main_window.grab().save("build/e2e_failures/<test_name>.png")`, providing instant visual post-mortem diagnostics.

---

## 4. Headless vs. Headed Execution & Slow-Motion

| Execution Mode | Environment Configuration | Window Visibility | Target Use Case |
| :--- | :--- | :--- | :--- |
| **Headless (Default)** | `QT_QPA_PLATFORM=offscreen` | Hidden (`visible=False` or offscreen surface) | CI Pipelines, `run_qa.py`, automated preflight gates |
| **Headed (`--designer-headed`)** | Native platform (Windows / X11 / Wayland) | Visible desktop window (`show()`, `raise_()`) | Local developer debugging, visual demonstration |

### Slow-Motion Throttling (`--slowmo <ms>`)
When running in headed mode, automated tests execute too rapidly for human visual inspection. The harness supports `--slowmo <ms>` (e.g. `--slowmo 150`), injecting an explicit pacing pause after each driver action, enabling developers to observe selections, mouse drags, and undo steps smoothly.

---

## 5. Directory & File Organization

E2E tests and support infrastructure are strictly segregated from unit and integration tests:

```text
docs/product/
  usecases/                           # Declarative Use Case Catalog
    usecase_template.md               # Standardized frontmatter + Action-State DSL
    UC-DSN-001-*.md                   # Concrete Use Case specifications
tests/functional/
  e2e/
    pacdesigner/
      conftest.py                     # CLI options, sandbox, app, and failure hook fixtures
      support/
        designer_driver.py            # DesignerAppDriver (Page Object / Action DSL)
      test_e2e_walkbox_manipulation.py # Concrete workflow tests (CDE-TST-011 <= 400 LOC)
```
