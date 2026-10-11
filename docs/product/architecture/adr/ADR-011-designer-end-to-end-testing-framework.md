---
id: ARC-ADR-011-DESIGNER-END-TO-END-TESTING-FRAMEWORK
title: "ADR-011: pacdesigner End-to-End Testing Framework with pytest-qt and Action-State DSL Driver"
type: architecture
status: approved
description: "Architectural Decision Record establishing the End-to-End (E2E) testing framework for pacdesigner using pytest-qt and a Page Object Action-State DSL Driver over external GUI automation tools."
date: 2026-10-11
tags: [adr, architecture, testing, e2e, pacdesigner, pyside6, pytest-qt, driver, automation]
---

# ADR-011: pacdesigner End-to-End Testing Framework with pytest-qt and Action-State DSL Driver

## Context & Problem Statement

`pacdesigner` is a desktop application combining a PySide6 GUI with an interactive `QGraphicsView` 2D canvas, a central `DocumentContext` state store, and a `QUndoStack` command pattern.
While isolated unit tests verify individual classes, regressions frequently occur at the integration seams:
- Mouse gestures on `SceneCanvasView` not triggering correct `QUndoCommand` pushes.
- Inspector widget updates desynchronizing from canvas handle selections.
- Coordinate transformations between Arcade game space (origin bottom-left) and Qt scene space (origin top-left) breaking under pan/zoom operations.

To guarantee overall editor stability, we require an **End-to-End (E2E) testing system** capable of running full application user journeys.

---

## Decision Drivers

1. **Determinism & Stability:** No flaky tests due to timing race conditions, arbitrary sleeps, or OS window focus stealing.
2. **Headless CI & Local Visual Debugging:** Must execute seamlessly in headless environments (`QT_QPA_PLATFORM=offscreen`) while allowing developers to watch the actual GUI in action when debugging locally.
3. **Decoupled Test Readability:** Test scripts should describe user intent (Action-State DSL) rather than raw widget hierarchies or low-level pixel coordinates.
4. **Tooling Consistency:** Leverage the project's existing Python / Pytest stack without introducing heavy external runtime dependencies (e.g., Squish, Appium, PyAutoGUI).

---

## Considered Options

1. **Option A: External OS GUI Automation (e.g. PyAutoGUI / PyWinAuto)**
   - *Pros:* Tests the application completely from the outside via OS mouse/keyboard events.
   - *Cons:* Extremely brittle; requires active desktop focus; cannot run headless in offscreen Linux/CI; cannot inspect in-memory Qt state or signals directly.
2. **Option B: Specialized Commercial Tooling (e.g. Froglogic Squish)**
   - *Pros:* Native Qt object inspection and recording.
   - *Cons:* Commercial license requirement; external DSL; heavy integration overhead; out of scope for open-source framework.
3. **Option C: Native PySide6 QtTest + `pytest-qt` with a Page Object Driver (Selected)**
   - *Pros:* Already integrated in `pyproject.toml`; direct access to `QTest`, `qtbot`, and Qt signals; flawless headless offscreen execution; allows wrapping complex interactions into a clean `DesignerAppDriver`.

---

## Decision Outcome

We adopt **Option C: Native PySide6 `QtTest` + `pytest-qt` with an Action-State DSL Page Object Driver (`DesignerAppDriver`)**:

1. **Harness Integration:**
   - E2E tests live in `tests/functional/e2e/pacdesigner/`.
   - `tests/functional/e2e/pacdesigner/conftest.py` provides:
     - Headless offscreen by default, with `--designer-headed` to open visible desktop windows.
     - `--slowmo <ms>` flag to throttle actions for human visual inspection.
     - `designer_sandbox(tmp_path)` fixture creating an isolated project workspace.
     - `pytest_runtest_makereport` hook to capture offscreen screenshots on failure to `build/e2e_failures/`.
2. **Action-State DSL Driver:**
   - Tests interact exclusively through `DesignerAppDriver`, mapping human-readable Use Case steps directly to code (`driver.select_tool()`, `driver.select_vertices()`, `driver.drag_selection()`, `driver.undo()`).
   - Dynamic coordinate resolution maps graphics items from scene to viewport coordinates (`canvas_view.mapFromScene()`), completely eliminating DPI and zoom flakiness.
3. **Use Case Catalog:**
   - User workflows are cataloged in `docs/product/usecases/` with fixed domain categories and verifiable acceptance criteria.
