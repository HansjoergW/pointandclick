---
name: implement-e2e-test
description: Use this skill to implement or modify End-to-End (E2E) automated tests under tests/functional/e2e/pacdesigner/ (UC-DSN-XXX, PySide6 DesignerAppDriver) and tests/functional/e2e/pacframework/ (UC-FW-XXX, GameplayAppDriver / BootstrapAppDriver / CliAppDriver) following the Action-State DSL pattern, Page Object facade discipline, mandatory step announcements, and traceability markers.
---

# Implement E2E Test Skill

This skill guides the implementation of high-quality, maintainable, and compliant End-to-End (E2E) automated tests for `pacdesigner` (`tests/functional/e2e/pacdesigner/`, `UC-DSN-XXX`) and `pacframework` (`tests/functional/e2e/pacframework/`, `UC-FW-XXX`).

## 1. Architectural Principles & Guidelines

E2E tests must strictly follow `GDL-PYTHON-PYSIDE6-E2E` (`docs/engineering/guidelines/code/python_pyside6_end2end_guideline.md`):
- **Page Object Facade Exclusivity (`P-CDE-E2E-001`):** Tests interact with the application *only* through `designer_driver` (`DesignerAppDriver`). Never import or call `PySide6.QtTest.QTest` directly inside test files — always route `QTest.keyClick` (e.g., `press_delete_on_tree()`) and tree context-menu `QMenu`/`QAction` triggers (e.g., `add_walkbox_via_tree_context_menu()`) through `DesignerAppDriver` / `HierarchyDriverMixin` helpers so `P-CDE-E2E-001` and `P-CDE-E2E-007` pass on the first attempt.
- **Mandatory Step Announcements (`P-CDE-E2E-002`):** Every scenario step must begin with `driver.step("Step X: <action & expected intent>")`. In `--slowmo` mode, this streams live progress to the console.
- **Traceability Markers (`P-CDE-E2E-003`):** Every test function must be decorated with `@pytest.mark.e2e` and `@pytest.mark.usecase("UC-DSN-XXX")`.
- **E2E Fidelity & Anti-Bypass Discipline (`P-CDE-E2E-007`):** Both E2E tests and shared drivers under `tests/functional/e2e/` must drive real UI actions, shortcuts, and input events:
  - Never call `*.push_command(...)` or `*.undo_stack.undo()/redo()` directly (`C-001`) — trigger `MainWindow._undo_action` / `_redo_action` or dispatch real `Ctrl+Z` / `Ctrl+Y` `QKeyEvent`s.
  - Never invoke private production handlers (`._on_*()`, `._create_*()`, `._delete_*()`, `._add_*()`, `._prompt_*()`, `._set_dirty()`, `._undo_filter.eventFilter()`) or mutate `._manipulator.*` / `._preview_config` directly (`C-002`) — click real widgets, trigger `QMenu` actions, or dispatch canvas mouse/key events.
  - Never bypass Framework UI/event dispatch via `*.choose_choice_index()`, `*.ink_event_registry.dispatch()`, `*.hotspot_action_registry.dispatch()`, `*.inventory_ui.select_item()`, or `*.trigger_dialog_or_knot()` (`C-003`).
- **Coordinate Space Handling:**
  - Game coordinates: Origin `(0, 0)` is at bottom-left, Y points **UP**.
  - Qt scene coordinates: Origin `(0, 0)` is at top-left, Y points **DOWN** ($y_{\text{qt}} = H - y_{\text{game}}$).
  - High-level queries on `driver` (e.g. `driver.get_walkbox_coordinates()`) return game coordinates. Low-level driver displacement methods accept scene deltas ($dy < 0$ moves UP in Qt).
- **Sub-Pixel Quantization Tolerance (`P-CDE-E2E-005`):**
  - When asserting coordinates after interactive mouse drag gestures, always allow a realistic tolerance ($\le 1.0\text{ px}$) rather than exact `< 1e-3` checks. Under viewport zoom scaling, discrete integer screen moves map fractionally into scene coordinates.
  ```python
  assert abs(v0_moved[0] - (v0_init[0] + 20.0)) <= 1.0  # Correct (accounts for zoom quantization)
  ```
- **Viewport Visibility & Auto-Fit:**
  - When loading scenes in tests, ensure `zoom_to_fit()` is invoked to guarantee graphics items and background pixmaps are scaled into view without white canvas borders.
- **Synthetic Texture Integrity (`P-CDE-E2E-006`):**
  - Fixtures generating images/textures must produce valid binary files loadable into non-null `QImage`s. Corrupt or truncated base64 payloads trigger silent Qt `libpng` read errors.
- **Root-Level pytest_plugins Exclusivity (`CDE-TST-015`):**
  - `pytest_plugins` must be declared exclusively in root `tests/conftest.py`. Never declare `pytest_plugins` in sub-directory test conftests.
- **Module Size Limits (`CDE-TST-011`):** All E2E test files must remain $\le 400$ lines of code.

---

## 2. Implementation Workflow

### Step 1: Read the Source Use Case
1. Locate the target Use Case under `docs/product/usecases/<context>/` (e.g., `docs/product/usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md`).
2. Read the Use Case metadata, preconditions, scenario steps, and boundary scenarios.
3. Verify its Spec-to-E2E mapping in `docs/product/usecases/<context>/e2e_coverage.yaml` (the hash-verified SSOT for `covered`, `implicit`, and `skipped` Spec Features/Constraints).

### Step 2: Verify Driver Capabilities
1. Inspect `tests/functional/e2e/pacdesigner/support/designer_driver.py`.
2. Check if the required user actions (e.g. `select_tool`, `select_vertices`, `drag_selection`, `undo`) already exist on `DesignerAppDriver`.
3. If new driver methods are required:
   - Implement them on `DesignerAppDriver`.
   - Wrap interactive user pacing with `self._pace("<Action description>")`.
   - Use dynamic scene-to-viewport coordinate mapping (`mapFromScene`) for mouse clicks and drags.
   - Commit atomic operations through `QApplication.processEvents()`.

### Step 3: Scaffold Test File
Create the test module under `tests/functional/e2e/pacdesigner/test_e2e_<scenario_slug>.py` using the template below:

```python
"""End-to-End test for <scenario_name>."""

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-XXX")
def test_<scenario_name>(designer_driver: DesignerAppDriver) -> None:
    """UC-DSN-XXX: <Scenario Title>.

    Steps:
    1. <Step 1 description>
    2. <Step 2 description>
    """
    driver = designer_driver

    # Step 1: ...
    driver.step("Step 1: <Description>")
    # ... driver actions & assertions ...

    # Step 2: ...
    driver.step("Step 2: <Description>")
    # ... driver actions & assertions ...
```

### Step 4: Verification & Slow-Mo Observation
1. **Targeted Fast Headless Verification:**
   ```powershell
   poetry run pytest tests/functional/e2e/pacdesigner/test_e2e_<scenario_slug>.py -v
   ```
2. **Interactive Visual Pacing Check (Optional / Developer Inspection):**
   ```powershell
   poetry run pytest tests/functional/e2e/pacdesigner/test_e2e_<scenario_slug>.py -v --designer-headed --slowmo 1000
   ```
3. **Verify Compliance:**
   ```powershell
   poetry run python -m tools.ase_compliance check --stage qa
   poetry run python -m tools.ase_compliance e2e-coverage --context dsn
   ```

---

## 3. Framework E2E Tests (`pacframework`, `UC-FW-XXX`)

Framework E2E tests under `tests/functional/e2e/pacframework/` follow the same Action-State DSL, `e2e_coverage.yaml` SSOT, and Driver Facade discipline (`P-CDE-FW-E2E-001` in `docs/engineering/guidelines/tests.md`, enforced by `rules/compliance/framework/e2e_rules.py`):

- **Three-Actor Driver Facades (`tests/functional/e2e/pacframework/support/`):**
  - **Player (`GameplayAppDriver`):** Boots `PACGameplayView` + `GameContext` + `HeadlessAudioDriver` inside an offscreen `arcade.Window(visible=False)` (closing `win.close()` in fixture teardown). Dispatches user input via `ViewportManager`/`CameraController` through `view.on_mouse_press`/`on_mouse_release`.
  - **Game Developer (`BootstrapAppDriver`):** Scaffolds a synthetic `PACGameConfig` in `tmp_path`, builds `PACGameplayView` via `GameEnvironmentBuilder`, and registers custom `EventBus` subscribers or commands.
  - **CLI User (`CliAppDriver`):** Wraps `click.testing.CliRunner` against a sandboxed `tmp_path` project for `FW-CLI` / `FW-LPC-CLI` scenarios.
- **Strict Prohibitions (`P-CDE-FW-E2E-001` / `P-CDE-FW-E2E-002`):**
  - Never import `arcade` directly inside `tests/functional/e2e/pacframework/test_*.py`.
  - Never bypass drivers to call `view.scene_section.on_mouse_press(...)` or `view.on_update(...)`; always use `driver.click_world(...)`, `driver.click_hotspot(...)`, `driver.advance_frames(...)`, and `driver.advance_until(...)`.
  - Never reference `demo_game/` or `localtools/` paths; clone `tests/functional/support/resources/` into `tmp_path` via `create_synthetic_game_sandbox`.
- **Verification Commands (run in separate processes from `pacdesigner` Qt E2E tests to avoid Pyglet/Qt OpenGL conflicts on Windows):**
  ```powershell
  poetry run pytest tests/functional/e2e/pacframework/ -v
  poetry run pytest tests/functional/e2e/pacframework/ -v --game-headed --slowmo 500
  poetry run python -m tools.ase_compliance e2e-coverage --context fw
  ```
