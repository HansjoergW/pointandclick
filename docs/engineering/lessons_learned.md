---
id: DOC-LESSONS-LEARNED
title: Repository Lessons Learned and Operational Knowledge
type: general
status: approved
description: Fast-cycle operational lessons learned buffer, recurrence counters, and guideline escalation registry.
tags: [lessons-learned, retrospective, efficiency, engineering]
last_audited_task: TASK-302
---

# Repository Lessons Learned & Operational Knowledge

> Fast-cycle buffer for operational learnings, pitfalls, and heuristics before formal graduation into guidelines.

---

## 1. Task Creation & Scoping

*(No active items in buffer)*

---

## 2. Task Review & Architecture Freeze

*(No active items in buffer)*

---

## 3. Implementation & Verification

### LL-IMP-028: UI-Wiring Completeness & E2E Driver Verification

- **Status:** [GRADUATED -> P-DES-ARC-005] | **Occurrences:** 6 | **Last Seen:** TASK-301
- **Tasks:** TASK-294, TASK-297, TASK-299, TASK-300, TASK-301
- **Summary:** In multi-WP `pacdesigner` features, isolated unit tests can pass while new `QUndoCommand`s, canvas pick modes, `QTimer` playback loops, or bidirectional selection signals remain unwired in `SceneTreeView`, `InspectorPanel`, `CutsceneSequencerPanel`, or `MainWindow`. E2E tests that push commands directly or instantiate standalone controllers mask these UI-wiring gaps.
- **Actionable Rule:** Before closing each UI work package, verify that every new `BaseCommand` subclass and interaction signal has at least one live UI caller in `src/pacdesigner/`, and write E2E tests that drive real UI triggers (context menus, buttons, gizmo events, transport controls) rather than invoking backend commands directly.
- **Examples:**
  - ❌ Bad: Creating `CreateCutsceneCommand` with 0 callers in `src/pacdesigner/` and testing E2E via `ctx.push_command(CreateCutsceneCommand(...))`.
  - ✅ Good: Wiring context menu / helper actions in `SceneTreeView` and driving `tree_view.create_cutscene(...)`, `inspector._pick_target_btn.click()`, and `sequencer._play_btn.click()` in E2E tests.


### LL-IMP-027: Headless Qt Widget Visibility & Ephemeral Rebuild State

- **Status:** [GRADUATED -> P-CDE-QT6-015] | **Occurrences:** 4 | **Last Seen:** TASK-300
- **Tasks:** TASK-281, TASK-297, TASK-299, TASK-300
- **Summary:** In headless PySide6 E2E tests where `MainWindow` is not explicitly `show()`n, `widget.isVisible()` returns `False` even after `setVisible(True)` is called. Furthermore, `SceneProjectionBuilder._rebuild_all` replaces `CanvasElement` instances on model/undo signals, invalidating stale element references held across commands (related to `LL-IMP-021`).
- **Actionable Rule:** Assert `not widget.isHidden()` (or explicit widget state) instead of `widget.isVisible()` in headless Qt tests when the parent window is not shown, and re-query `CanvasSceneModel.get_element(...)` after any command or `undo()` that triggers scene projection rebuilds.
- **Examples:**
  - ❌ Bad: `assert w._movement_box.isVisible()` on an unshown `MainWindow`, or reusing `elem = scene_model.get_element(...)` after `driver.undo()`.
  - ✅ Good: `assert not w._movement_box.isHidden()`, and re-fetching `elem = scene_model.get_element(...)` after `driver.undo()`.


### LL-IMP-026: Self-Contained Registry Fixtures for `pytest-xdist` Worker Isolation

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-302
- **Tasks:** TASK-275, TASK-302
- **Summary:** Enabling multi-process parallel execution (`pytest-xdist -n 4 --dist loadscope`) exposed a hidden test-order dependency in `test_drawable_projection.py`, which passed sequentially only because an earlier test module had called `register_default_canvas_projectors()` in the shared Python process.
- **Actionable Rule:** Any unit test module invoking code backed by a global registry (e.g. canvas drawing/movement projectors, component registries) must declare a module-scoped or `autouse=True` fixture that explicitly initializes/resets that registry rather than relying on pytest collection order.
- **Examples:**
  - ❌ Bad: Calling `create_drawable_element(...)` directly in a unit test module without ensuring `reset_canvas_projector_registries()` has run in the current worker process.
  - ✅ Good: Adding `@pytest.fixture(autouse=True) def _ensure_canvas_projectors_registered() -> None: reset_canvas_projector_registries()` at the top of the test module.


### LL-IMP-025: Deferred Host/Config Binding & Headless Arcade Window Isolation

- **Status:** [GRADUATED -> P-CDE-FW-001] | **Occurrences:** 3 | **Last Seen:** TASK-302
- **Tasks:** TASK-270, TASK-301, TASK-302
- **Summary:** Views and canvas panes constructed before their host `arcade.Window` or project `game_config.yaml` is attached (`PACGameplayView` in `launch_preview_window`, `GamePane` in `MainWindow`) retained uninitialized (`None`) or hardcoded (`1280x720`) camera/viewport state. Additionally, an unclosed hidden `arcade.Window` from an earlier pytest test masked the fresh-subprocess `world_camera is None` defect.
- **Actionable Rule:** Explicitly synchronize camera/viewport state during view `setup()` and `project_root_changed` / `scene_loaded` handlers rather than relying solely on `__init__` defaults. In pytest suites testing fresh-process Arcade window initialization, isolate global window state via `arcade.close_window()` before setup and `try/finally: window.close()`.
- **Examples:**
  - ❌ Bad: Initializing `GameplayViewportCoordinator` only in `__init__` and assuming `self.window` is already attached during preview bootstrap.
  - ✅ Good: Re-binding `viewport_coordinator.window` and calling `setup_cameras()` in `PACGameplayView.setup()` when `self.window` becomes available, and closing windows in `try/finally` in tests.


### LL-IMP-024: Enforce LF Line Endings in File Generators on Windows

- **Status:** [GRADUATED] | **Occurrences:** 6 | **Last Seen:** TASK-280
- **Tasks:** TASK-269, TASK-274, TASK-279, TASK-278, TASK-280
- **Summary:** Running `run_qa.py` or CLI documentation generators on Windows dirtied `docs/product/specs/**/README.md` with CRLF-only diffs because `Path.write_text(..., encoding="utf-8")` defaults to platform `os.linesep` (`\r\n`).
- **Actionable Rule:** Every file-writing generator under `tools/`, `scripts/`, or `.agents/skills/` that writes text or Markdown files into the repository must explicitly pass `newline="\n"` to `Path.write_text()` or `open()` so generated files remain LF-clean on Windows.
- **Examples:**
  - ❌ Bad: `readme_path.write_text(content, encoding="utf-8")`
  - ✅ Good: `readme_path.write_text(content, encoding="utf-8", newline="\n")`


### LL-IMP-023: Dynamic Documentation Generator Frontmatter Synchronization

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-239
- **Tasks:** TASK-239
- **Summary:** Automated documentation generators producing Markdown files under `docs/` without valid YAML frontmatter trigger project-wide frontmatter compliance failures (`DOC-GEN-002`).
- **Actionable Rule:** Ensure document-generating CLI tools (such as `ase-compliance docs`) format generated output with compliant YAML frontmatter blocks (including `id`, `title`, `type`, `status`, `description`, and `tags`) out of the box to prevent late QA gate failures.
- **Examples:**
  - ❌ Bad: Outputting raw Markdown headers without frontmatter directly into `docs/engineering/guidelines/*.md`.
  - ✅ Good: Prepending standard YAML frontmatter blocks (`id: GDL-<CAT>`, `type: guideline`, `status: active`, etc.) in the generator output.


### LL-IMP-022: Rule and Test Suite Class Naming Conventions & Root Directory Whitelisting

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-239
- **Tasks:** TASK-238, TASK-239
- **Summary:** Authoring static compliance rule classes with names starting with `Test*` (e.g. `TestModuleSizeRule`) triggers unintended pytest discovery warnings (`cannot collect test class because it has an __init__ constructor`). In addition, placing custom rule tests under new root directories like `tests/rules/` violates root directory whitelist compliance (`test_root_test_directory_whitelist`).
- **Actionable Rule:** Compliance rule classes evaluating test suites must avoid the `Test*` prefix (use `TestSuite*` or explicitly set `__test__ = False`). Unit tests for static compliance rules must be placed under existing whitelisted root directories, specifically `tests/tools/ase_compliance/` (for built-in rules) and `tests/tools/compliance_rules/` (for custom project rules).
- **Examples:**
  - ❌ Bad: Naming a rule `class TestModuleSizeRule(BaseRule):` and creating tests in `tests/rules/test_module_size.py`.
  - ✅ Good: Naming the rule `class TestSuiteModuleSizeRule(BaseRule): __test__ = False` and placing its tests under `tests/tools/compliance_rules/test_module_size.py`.


### LL-IMP-021: Ephemeral Canvas Element Recreation Requires State Preservation Protocol

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-235
- **Tasks:** TASK-234, TASK-235
- **Summary:** When canvas projection builders reconstruct visual elements on domain change signals (e.g. after moving a vertex handle via nudge or drag), sub-entity interaction state such as selected vertex handle indices is lost if new element instances are created with clean state.
- **Actionable Rule:** When a projection builder performs geometry or element reconstruction, extract sub-entity selection states (e.g. active vertex handle indices) prior to rebuild using an explicit protocol (e.g. `VertexSelectableElement`), and restore the selection on the newly instantiated element immediately after re-selecting it in the scene model.
- **Examples:**
  - ❌ Bad: Re-instantiating `WalkboxElement` or `HotspotElement` on `hotspot_changed`/`walkbox_changed` signals without capturing or restoring `selected_vertex_indices`, causing the vertex handle to immediately deselect after a single arrow key nudge.
  - ✅ Good: Introducing `VertexSelectableElement` protocol with `selected_vertex_indices` and `restore_selected_vertex_indices(indices=...)`, and having `SceneProjectionBuilder._rebuild_geometry` restore the handle selection upon reconstruction.


### LL-IMP-020: Phase-Aware Environmental Guardrails & IDE Hook Protobuf Schema Compliance

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-271
- **Tasks:** TASK-229, TASK-271
- **Summary:** Rigid environmental exploration budgets break legitimate research during planning and specification phases when no active task exists. In addition, returning custom non-schema fields in IDE PreToolUse hooks causes proto unmarshaling errors.
- **Actionable Rule:** Condition exploration limits strictly on the presence of an active implementation task file in `docs/engineering/tasks/active/`. Exempt documentation reads (`.md`, `.txt`, `.json`, `/docs/`), AST navigation tools, and git status commands from the consecutive non-edit count. Hook JSON responses must strictly adhere to the supported protobuf schema (`decision`, `reason`).
- **Examples:**
  - ❌ Bad: Enforcing a flat 10-call non-edit limit across all sessions including onboarding and scoping, or returning `{"decision": "allow", "advisory": "..."}` which fails protobuf parsing.
  - ✅ Good: Checking `_has_active_implementation_task()`, exempting safe inspection tools, and returning advisories via `{"decision": "allow", "reason": "..."}`.


### LL-IMP-017: Anti-Scratch Execution and High-Confidence Action Bias

- **Status:** [GRADUATED -> P-CDE-PYT-017] | **Occurrences:** 3 | **Last Seen:** TASK-233
- **Tasks:** TASK-227, TASK-229, TASK-233
- **Summary:** When diagnosing known faults whose failure mechanism has been identified with high confidence, authoring ad-hoc scratch reproduction scripts (`scratch/*.py`) creates cognitive derailment, platform quoting hurdles on Windows PowerShell, and repetitive non-edit tool loops.
- **Actionable Rule:** Never create standalone scratch scripts to reproduce an already identified fault. Apply the minimal targeted fix directly to the target production code, and verify immediately via existing targeted pytest suites (`poetry run pytest tests/path/to/test.py`) and fast static preflight (`poetry run python run_qa.py --preflight`).
- **Examples:**
  - ❌ Bad: Writing temporary Python scripts in scratch/ to simulate scene loading and debugging script import errors.
  - ✅ Good: Editing the target function directly and executing existing pytest files that already configure fixtures, paths, and mocks.


### LL-IMP-003: Headless Modals and Native Dialogs in PySide6 Tests

- **Status:** [GRADUATED -> P-CDE-QT6-012] | **Occurrences:** 13 | **Last Seen:** TASK-301
- **Tasks:** TASK-160, TASK-162, TASK-219, TASK-225, TASK-226, TASK-246, TASK-248, TASK-277, TASK-281, TASK-297, TASK-299, TASK-300, TASK-301
- **Summary:** Native file/folder dialogs (`QFileDialog.getExistingDirectory`, `QFileDialog.getOpenFileName`) can stall test suites if triggered without mocking in headless CI environments.
- **Actionable Rule:** Always patch dialog methods via `monkeypatch.setattr(QFileDialog, "...", ...)` in unit tests. Ensure synthetic scenes created in tests define complete dimensions (`WorldBoundsModel(width=..., height=...)`).
- **Examples:**
  - ❌ Bad:
    ```python
    # Running UI method that directly pops up native QFileDialog
    window.on_open_project_clicked()
    ```
  - ✅ Good:
    ```python
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args, **kwargs: str(tmp_path))
    window.on_open_project_clicked()
    ```

### LL-IMP-006: Comprehensive Primitive Mocking for Headless Arcade Tests

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-219
- **Tasks:** TASK-178, TASK-219
- **Summary:** Unit tests that test rendering logic by patching only high-level texture functions (`arcade.draw_texture_rect`) fail or silently abort on Windows CI/headless subprocesses without a GPU context when the component also draws shadows (`arcade.draw_rect_filled`) or vector geometry, raising `RuntimeError: No window is active`.
- **Actionable Rule:** When authoring headless tests that mock Arcade rendering without the `headless_arcade_window` fixture, always patch both texture drawing and underlying primitive shapes (`arcade.draw_rect_filled`, `arcade.draw_line`, `arcade.draw_circle_filled`) together.
- **Examples:**
  - ❌ Bad:
    ```python
    with patch("arcade.draw_texture_rect") as mock_draw:
        EntitySpriteRenderer.draw_entity(entity=entity)
    ```
  - ✅ Good:
    ```python
    with (
        patch("arcade.draw_rect_filled"),
        patch("arcade.draw_texture_rect") as mock_draw,
    ):
        EntitySpriteRenderer.draw_entity(entity=entity)
    ```

### LL-IMP-009: Two-Tier Dispatch for Responsive Qt Spinners with Atomic Undo

- **Status:** [GRADUATED -> P-CDE-QT6-013] | **Occurrences:** 10 | **Last Seen:** TASK-277
- **Tasks:** TASK-185, TASK-186, TASK-219, TASK-228, TASK-231, TASK-272, TASK-276, TASK-277
- **Summary:** Binding numeric property fields (`QDoubleSpinBox` / `QSpinBox`) solely to `editingFinished` guarantees atomic `QUndoCommand` entries, but produces sluggish UI feedback because clicking up/down arrow buttons or typing does not update the visual canvas until focus is lost. Conversely, binding `valueChanged` directly to commands floods the undo history. Furthermore, when Tier-1 preview emits `drawing_changed` (or equivalent) to update the canvas live, `InspectorPanel` triggers `refresh()` on the active inspector section; without a preview reentrancy guard, `refresh()` overwrites `_committed_snapshot` with the previewed value, causing Tier-2 `editingFinished` to silently skip pushing a `QUndoCommand`.
- **Actionable Rule:** Implement a two-tier dispatch pattern for inspector spinners with a preview reentrancy guard:
  1. **Visual Tier (`valueChanged`):** Mutates live preview state and emits canvas update signals wrapped in `self._is_previewing = True / finally: False` without pushing undo commands.
  2. **Reentrancy Guard (`refresh()`):** Exit early (`if self._is_previewing: return`) so `InspectorPanel` refreshes triggered by Tier-1 preview never overwrite `_committed_snapshot`.
  3. **Commit Tier (`editingFinished` / `sliderReleased`):** Compares `_committed_snapshot` vs. current values and pushes a single `QUndoCommand` onto `QUndoStack`.
  4. **Hosted Unit Test:** Always verify Tier-1 preview + Tier-2 undo commit while the section is hosted inside `InspectorPanel` (not only standalone).
- **Examples:**
  - ❌ Bad:
    ```python
    # Only updates on blur; no real-time visual feedback while clicking arrows
    spin.editingFinished.connect(self._commit_command)
    ```
  - ✅ Good:
    ```python
    # Tier 1: Real-time visual feedback
    spin.valueChanged.connect(self._preview_change)
    # Tier 2: Atomic command commit on blur / Enter
    spin.editingFinished.connect(self._commit_command)
    ```

### LL-IMP-010: Reentrancy Guards on Bidirectional Canvas Handle Synchronization

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-219
- **Tasks:** TASK-186, TASK-219
- **Summary:** When composite graphics items (e.g. `HotspotGraphicsItem`, `WalkboxGraphicsItem`) synchronize handle positions (`VertexHandleItem.setPos`) from external model updates, moving the handle emits `ItemPositionChange`. If handle movement callbacks trigger model updates, an infinite re-entrant cycle occurs, crashing the Qt event loop with `RecursionError: maximum recursion depth exceeded`.
- **Actionable Rule:** Always guard programmatic handle repositioning loops with an explicit reentrancy boolean flag (`self._updating_handles = True/False`). Callbacks triggered during handle movement must exit early when the flag is set.
- **Examples:**
  - ❌ Bad:
    ```python
    def _update_vertex_handles(self) -> None:
        for handle, (x, y) in zip(self._handles, self._current_polygon):
            handle.setPos(QPointF(x, y))  # Triggers handle moved callback -> model update -> recursion loop!
    ```
  - ✅ Good:
    ```python
    def _update_vertex_handles(self) -> None:
        self._updating_handles = True
        try:
            for handle, (x, y) in zip(self._handles, self._current_polygon):
                handle.setPos(QPointF(x, y))
        finally:
            self._updating_handles = False

    def _handle_vertex_moved(self, *, index: int, new_pos: QPointF) -> None:
        if self._updating_handles:
            return
        # Proceed with model update
    ```

### LL-IMP-012: Decompose Qt Event Overrides to Prevent Deep Nesting and Coordinate Multi-Selection

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-219
- **Tasks:** TASK-190, TASK-219
- **Summary:** In `QGraphicsItem` hierarchies, overriding interaction events like `mousePressEvent` to coordinate multi-item states (e.g. iterating sibling handles across `parentItem().childItems()` or `scene().selectedItems()`) quickly exceeds Ruff's nested block complexity threshold (`PLR1702`: >4 nested blocks). Furthermore, using `@property.setter` for coordinate setters often trips zero-positional argument rules or type-checker constraints.
- **Actionable Rule:** When implementing multi-item drag coordination or scene traversals in Qt event overrides:
  1. **Private Helper Extraction:** Immediately extract sibling item traversal loops into dedicated private helper methods (e.g. `_coordinate_selected_sibling_drag()`), keeping the primary event override flat (<= 2 levels).
  2. **Explicit Keyword-Only Setters:** Favor explicit methods like `set_drag_start_pos(*, pos: QPointF | None)` over `@property.setter` when internal item state needs explicit invocation from sibling coordination loops.
- **Examples:**
  - ❌ Bad:
    ```python
    def mousePressEvent(self, event: object) -> None:
        super().mousePressEvent(event)
        if self.isSelected():
            if self.parentItem():
                for child in self.parentItem().childItems():
                    if isinstance(child, VertexHandleItem):
                        if child.isSelected():
                            child.drag_start_pos = child.pos()  # 5 levels of nesting! (PLR1702)
    ```
  - ✅ Good:
    ```python
    def _coordinate_selected_sibling_drag(self) -> None:
        parent = self.parentItem()
        if parent is None:
            return
        for child in parent.childItems():
            if isinstance(child, VertexHandleItem) and child.isSelected():
                child.set_drag_start_pos(pos=child.pos())

    def mousePressEvent(self, event: object) -> None:
        self.set_drag_start_pos(pos=self.pos())
        super().mousePressEvent(event)
        if self.isSelected():
            self._coordinate_selected_sibling_drag()
    ```

### LL-IMP-016: Defensive Companion Manifest Resolution in Asset Loaders

- **Status:** [GRADUATED -> P-DOC-AST-004] | **Occurrences:** 4 | **Last Seen:** TASK-294
- **Tasks:** TASK-208, TASK-212, TASK-219, TASK-294
- **Summary:** When migrating or supporting sprite and animation manifests (`.yaml`/`.json`), scene files or legacy configurations may still reference raw image paths (`.png`). Attempting to load binary image files directly with text parsers (`load_data_file`) causes sudden `UnicodeDecodeError` crashes at runtime.
- **Actionable Rule:** In asset loaders and drawing adapters expecting manifests, defensively probe for a companion `.yaml`, `.yml`, or `.json` file sharing the stem before opening files as text. If no manifest is found and a binary image was passed, raise a descriptive domain error (e.g. `InvalidAssetManifestError`) instead of allowing raw text decoders to crash.

### LL-IMP-019: PySide6 / Shiboken Child Lifecycle Guarding in Replaced Inspector Widgets

- **Status:** [GRADUATED -> P-CDE-QT6-014] | **Occurrences:** 4 | **Last Seen:** TASK-277
- **Tasks:** TASK-228, TASK-236, TASK-276, TASK-277
- **Summary:** In PySide6 inspector panels, dynamically replacing active editor widgets inside container layouts or scroll areas (e.g. `QScrollArea.setWidget()`) causes C++ underlying child widgets (`QDoubleSpinBox`) to be deleted. Any pending event callbacks, signal handlers, or deferred `refresh()` routines accessing deleted child widgets raise `RuntimeError: libshiboken: Internal C++ object already deleted`.
- **Actionable Rule:** In composite editor widgets that can be replaced or cleared dynamically, guard public refresh and synchronization loops by verifying object validity using `shiboken6.isValid(self)`. Additionally, verify `shiboken6.isValid(child)` before blocking signals or reading attributes on cached child references.
- **Examples:**
  - ❌ Bad:
    ```python
    def refresh(self) -> None:
        self.blockSignals(True)  # Crashes with RuntimeError if C++ object deleted!
        for spin in self._spinners:
            spin.setValue(...)
    ```
  - ✅ Good:
    ```python
    import shiboken6

    def refresh(self) -> None:
        if not shiboken6.isValid(self):
            return
        for spin in self._spinners:
            if not shiboken6.isValid(spin):
                continue
            spin.setValue(...)
    ```

---

## 4. Tooling & Agent Execution

*(No active items in buffer)*

---

## 5. Graduated Lessons Learned (Archive)

The following items have graduated into formal engineering guidelines or architecture documentation:

| Lesson ID | Original Title | Graduated To | Note / Rule |
| :--- | :--- | :--- | :--- |
| `LL-REV-003` | Bi-Directional Unit Test Path Mirroring in Task Planning | `CDE-TST-001` (`CDE-TST-001-C-03`) | Pre-flight tables in task planning enforce mirrored paths under `tests/functional/unit/`. |
| `LL-IMP-007` | Keyword-Only Qt Slot Signatures and Lambda Signal Adapters | `CDE-QT6-008` (`CDE-QT6-008-C-01`) | Keyword-only receiver slot declarations with explicit lambda adapters. |
| `LL-IMP-008` | Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests | `CDE-QT6-009` (`CDE-QT6-009-C-01`) | Mandatory scene coordinate converter or scene height calculation in test fixtures. |
| `LL-IMP-014` | Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance | `CDE-QT6-010` (`CDE-QT6-010-C-01`) | Registered native C++ Qt methods in `pyproject.toml` whitelist. |
| `LL-IMP-015` | Pure Layout Geometry Extraction for UI and Editor Parity | `DES-ARC-004` (`DES-ARC-004-C-01`) | Editor elements strictly consume layout math from `pacframework.rendering.layout`. |
| `LL-IMP-018` | Disable stretchLastSection for Fixed Trailing Columns in TreeViews | `CDE-QT6-011` (`CDE-QT6-011-C-01`) | Explicitly call `setStretchLastSection(False)` before configuring fixed trailing columns. |
| `LL-IMP-003` | Headless Modals and Native Dialogs in PySide6 Tests | `P-CDE-QT6-012` (`P-CDE-QT6-012-C-01`) | Forbids direct blocking `QFileDialog.get*` / `QMessageBox.*` calls in `tests/functional/`. |
| `LL-IMP-009` | Two-Tier Dispatch for Responsive Qt Spinners with Atomic Undo | `P-CDE-QT6-013` (`P-CDE-QT6-013-C-01..02`) | Enforces no `push_command` in `valueChanged` slots and `_is_previewing` reentrancy guard in `refresh()`. |
| `LL-IMP-016` | Defensive Companion Manifest Resolution in Asset Loaders | `P-DOC-AST-004` (`P-DOC-AST-004-C-01..02`) | Enforces `BINARY_IMAGE_EXTENSIONS` guard (`InvalidAssetManifestError`) and companion manifest probe. |
| `LL-IMP-017` | Anti-Scratch Execution and High-Confidence Action Bias | `P-CDE-PYT-017` (`P-CDE-PYT-017-C-01`) | Forbids committed standalone scratch scripts (`scratch/*.py`, `repro_*.py`, `tmp_*.py`). |
| `LL-IMP-019` | PySide6 / Shiboken Child Lifecycle Guarding in Replaced Inspector Widgets | `P-CDE-QT6-014` (`P-CDE-QT6-014-C-01`) | Enforces `shiboken6.isValid(self)` guard in `refresh()` on concrete inspector widgets. |
| `LL-IMP-025` | Deferred Host/Config Binding & Headless Arcade Window Isolation | `P-CDE-FW-001` (`P-CDE-FW-001-C-01..02`) | Enforces `visible=False` and `try/finally` `.close()` teardown for `arcade.Window` in tests. |
| `LL-IMP-027` | Headless Qt Widget Visibility & Ephemeral Rebuild State | `P-CDE-QT6-015` (`P-CDE-QT6-015-C-01`) | Forbids `.isVisible()` assertions in headless `pacdesigner` tests (use `not isHidden()`). |
| `LL-IMP-028` | UI-Wiring Completeness & E2E Driver Verification | `P-DES-ARC-005` (`P-DES-ARC-005-C-01`) | Verifies all concrete `BaseCommand` subclasses have at least one live UI caller in `src/pacdesigner/`. |
