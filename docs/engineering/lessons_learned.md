---
id: DOC-LESSONS-LEARNED
title: Repository Lessons Learned and Operational Knowledge
type: general
status: approved
description: Fast-cycle operational lessons learned buffer, recurrence counters, and guideline escalation registry.
tags: [lessons-learned, retrospective, efficiency, engineering]
last_audited_task: TASK-218
---

# Repository Lessons Learned & Operational Knowledge

> Fast-cycle buffer for operational learnings, pitfalls, and heuristics before formal graduation into guidelines.

---

## 1. Task Creation & Scoping

---

## 2. Task Review & Architecture Freeze

### LL-REV-001: Prevent Ad-Hoc Pattern Shifts during Review

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-135
- **Tasks:** TASK-135
- **Summary:** Introducing new global design patterns (e.g. event subscriptions) without freezing the exact interfaces leads to implementation friction.
- **Actionable Rule:** In Section I.3, list exact method signatures and event names before approving a task.

### LL-REV-003: Bi-Directional Unit Test Path Mirroring in Task Planning (CDE-TST-001)

- **Status:** [ESCALATE] | **Occurrences:** 3 | **Last Seen:** TASK-198
- **Tasks:** TASK-195, TASK-198
- **Summary:** During task planning and review, test files are often casually placed directly under `tests/functional/<package>/` (e.g. `tests/functional/pacdesigner/test_feature.py`). However, strict compliance rules `CDE-TST-001` and `CDE-TST-002` require all unit tests under `tests/functional/unit/` to strictly mirror the source tree 1:1 (e.g. `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` $\leftrightarrow$ `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py`), and forbid loose files in `tests/functional/<package>/`. Planning flat test directories forces avoidable file relocations and test imports churn at the QA gate.
- **Actionable Rule:** During task creation and review (Section I.3 Pre-Flight table), verify that every planned unit test path under `tests/functional/unit/` strictly mirrors the exact target module's package path in `src/`. Never approve flat test paths under `tests/functional/<package>/`.
- **Examples:**
  - ❌ Bad:
    ```markdown
    | tests/functional/pacdesigner/test_patrol_gizmo.py | Test |
    ```
  - ✅ Good:
    ```markdown
    | tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py | Test |
    ```

---

## 3. Implementation & Verification

### LL-IMP-003: Headless Modals and Native Dialogs in PySide6 Tests

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-162
- **Tasks:** TASK-160, TASK-162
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

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-178
- **Tasks:** TASK-178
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

### LL-IMP-007: Keyword-Only Qt Slot Signatures and Lambda Signal Adapters

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-183
- **Tasks:** TASK-182, TASK-183
- **Summary:** Qt signal emissions pass arguments positionally to connected slots. In our codebase, Ruff enforces strict zero-positional arguments (`COD-PYT-004` / `PLR0913`). Defining internal slot methods with positional arguments (`def _on_event(self, item_id: str)`) triggers lint failures, whereas defining them keyword-only (`def _on_event(self, *, item_id: str)`) breaks direct signal connection syntax (`signal.connect(self._on_event)`).
- **Actionable Rule:** When connecting multi-argument Qt signals to internal receiver methods, always define receiver slots as keyword-only (`*, <param>: <type>`) and connect them via an explicit lambda adapter (`signal.connect(lambda val: self._on_event(param=val))`).
- **Examples:**
  - ❌ Bad:

    ```python
    # Violates Ruff COD-PYT-004 (too many positional arguments):
    def _on_hotspot_changed(self, hotspot_id: str) -> None: ...
    self._context.hotspot_changed.connect(self._on_hotspot_changed)

    # Or breaks at runtime:
    def _on_hotspot_changed(self, *, hotspot_id: str) -> None: ...
    self._context.hotspot_changed.connect(self._on_hotspot_changed)  # TypeError: takes 0 positional arguments but 1 was given
    ```

  - ✅ Good:
    ```python
    # Keyword-only slot with explicit lambda adapter:
    def _on_hotspot_changed(self, *, hotspot_id: str) -> None: ...
    self._context.hotspot_changed.connect(lambda hs_id: self._on_hotspot_changed(hotspot_id=hs_id))
    ```

### LL-IMP-008: Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests

- **Status:** [ESCALATE] | **Occurrences:** 6 | **Last Seen:** TASK-206
- **Tasks:** TASK-185, TASK-194, TASK-195, TASK-206
- **Summary:** PySide6 `QGraphicsScene` / `QGraphicsItem` interactions reconcile Arcade Game Space (origin bottom-left, Y up) and Qt Space (origin top-left, Y down) by flipping Y against scene height: $y_{\text{qt}} = H_{\text{scene}} - y_{\text{game}}$. In tests, simulating mouse events with naive game coordinates (e.g. `(100, 10)`) triggers assertion mismatches against Qt item positions (e.g. `QPointF(100, 710)`).
- **Actionable Rule:** When authoring canvas item tests involving coordinate conversion, always use `scene.to_qt_coords(x=..., y=...)` or explicitly calculate with the mock's `scene_height` when constructing `QGraphicsSceneMouseEvent` positions, rather than hardcoding raw numbers.
- **Examples:**
  - ❌ Bad:
    ```python
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(100.0, 10.0))  # Game space coord used in Qt scene space!
    ```
  - ✅ Good:
    ```python
    qt_x, qt_y = scene.to_qt_coords(x=100.0, y=10.0)
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(qt_x, qt_y))
    ```

### LL-IMP-009: Two-Tier Dispatch for Responsive Qt Spinners with Atomic Undo

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-186
- **Tasks:** TASK-185, TASK-186
- **Summary:** Binding numeric property fields (`QDoubleSpinBox`) solely to `editingFinished` guarantees atomic `QUndoCommand` entries, but produces sluggish UI feedback because clicking up/down arrow buttons or typing does not update the visual canvas until focus is lost. Conversely, binding `valueChanged` directly to commands floods the undo history.
- **Actionable Rule:** Implement a two-tier dispatch pattern for inspector spinners:
  1. **Visual Tier (`valueChanged`):** Dispatches real-time visual updates to the document context / canvas without pushing commands.
  2. **Commit Tier (`editingFinished`):** Compares start vs. end values and pushes a single `QUndoCommand` onto `QUndoStack`.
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

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-186
- **Tasks:** TASK-186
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

### LL-IMP-011: Explicit Redo/Undo Declarations for AST-Checked Command Classes

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-186
- **Tasks:** TASK-186
- **Summary:** Static AST compliance tests (such as `test_qundo_command_classes_inherit_and_implement_methods`) inspect individual `ast.ClassDef` bodies without resolving runtime Python class inheritance hierarchies. Subclassing a command from an intermediate parent command that already implements `redo()` and `undo()` causes the AST rule to fail if the subclass does not explicitly define those functions.
- **Actionable Rule:** Whenever defining subclasses in AST-monitored packages (`src/pacdesigner/commands`), explicitly define `redo()` and `undo()` (calling `super().redo()` and `super().undo()`), or update the compliance test to inspect the class inheritance tree.
- **Examples:**
  - ❌ Bad:
    ```python
    class MoveWalkboxVertexCommand(MoveMultipleVerticesCommand):
        # Relies entirely on parent implementation of redo() and undo()
        # Fails AST compliance check because 'redo' and 'undo' are not in ClassDef.body!
        def __init__(self, ...):
            super().__init__(...)
    ```
  - ✅ Good:
    ```python
    class MoveWalkboxVertexCommand(MoveMultipleVerticesCommand):
        def __init__(self, ...):
            super().__init__(...)

        @override
        def redo(self) -> None:
            super().redo()

        @override
        def undo(self) -> None:
            super().undo()
    ```

### LL-IMP-012: Decompose Qt Event Overrides to Prevent Deep Nesting and Coordinate Multi-Selection

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-190
- **Tasks:** TASK-190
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

### LL-IMP-013: Avoid Global Pytest Entrypoint in Framework Packages

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-194
- **Tasks:** TASK-194
- **Summary:** Registering framework pytest plugins under `[project.entry-points.pytest11]` causes pytest to load the entire framework before `pytest-cov` starts tracing, skewing coverage reports down to ~58% or 68%.
- **Actionable Rule:** Never register testing plugins as global pytest11 entrypoints in library packages. Require consuming applications or test suites to load them explicitly via `pytest_plugins = [...]` in `conftest.py`.

### LL-IMP-014: Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance (CDE-PYT-007)

- **Status:** [ESCALATE] | **Occurrences:** 4 | **Last Seen:** TASK-213
- **Tasks:** TASK-195, TASK-198, TASK-205, TASK-213
- **Summary:** Native PySide6 C++ binding methods (such as `QPainterPath.moveTo`, `lineTo`, `QGraphicsItemGroup.removeFromGroup`, `QBoxLayout.takeAt`, `removeWidget`, or `QPainter.drawText`) do not support Python keyword arguments at runtime and fail if invoked with kwargs or raise `[CDE-PYT-007]` positional call violations in static AST compliance tests if called positionally. When implementing new Qt graphics/inspector subsystems, forgetting to register these C++ methods in `pyproject.toml` results in late compliance failures during the QA gate.
- **Actionable Rule:** When a task introduces new Qt visual or layout APIs (e.g. `QPainterPath`, `QGraphicsItemGroup`, `QBoxLayout`), check whether the required native methods are already listed under `[tool.compliance.keyword_only_calls]` `pyside6_qt` in `pyproject.toml`. If missing, whitelist them during task preparation/review before writing implementation code.
- **Examples:**
  - ❌ Bad:
    ```python
    # Raises [CDE-PYT-007] because moveTo / lineTo are called positionally and missing in pyproject.toml whitelist:
    path.moveTo(pt1)
    path.lineTo(pt2)
    ```
  - ✅ Good:
    ```toml
    # pyproject.toml
    [tool.compliance.keyword_only_calls]
    pyside6_qt = [
        ..., "moveTo", "lineTo", "removeWidget", "takeAt", "removeFromGroup", "drawText"
    ]
    ```

### LL-IMP-015: Pure Layout Geometry Extraction for UI and Editor Parity

- **Status:** [ESCALATE] | **Occurrences:** 3 | **Last Seen:** TASK-207
- **Tasks:** TASK-206, TASK-207
- **Summary:** When implementing visual scene tools (such as Scene Designer or editors), developers or agents tend to re-implement or approximate sprite bounding boxes, vertical offsets (`ground_offset`, `render_y_offset`), or drop shadow dimensions in editor/canvas code. This causes subtle visual divergence (e.g. altitude offsets scaled incorrectly, character feet floating above shadows) and high inspection thrashing.
- **Actionable Rule:** Never approximate or duplicate visual entity placement geometry in editor presenter code. Extract canonical, pure mathematical layout functions into `pacframework` (e.g. `pacframework.rendering.layout`) returning bottom-left game rectangles, and transform them deterministically into Qt canvas space ($y_{\text{qt}} = \text{scene\_height} - (y + h)$) in editor components.

### LL-IMP-016: Defensive Companion Manifest Resolution in Asset Loaders

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-212
- **Tasks:** TASK-208, TASK-212
- **Summary:** When migrating or supporting sprite and animation manifests (`.yaml`/`.json`), scene files or legacy configurations may still reference raw image paths (`.png`). Attempting to load binary image files directly with text parsers (`load_data_file`) causes sudden `UnicodeDecodeError` crashes at runtime.
- **Actionable Rule:** In asset loaders and drawing adapters expecting manifests, defensively probe for a companion `.yaml`, `.yml`, or `.json` file sharing the stem before opening files as text. If no manifest is found and a binary image was passed, raise a descriptive domain error (e.g. `InvalidAssetManifestError`) instead of allowing raw text decoders to crash.

### LL-IMP-017: Anti-Over-Analysis on Frozen Task Designs

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-217
- **Tasks:** TASK-217
- **Summary:** When a task has an approved, frozen design specification in Section I (WHAT), agents frequently stall by running dozens of exploratory AST caller/symbol/schema queries (>70 tool calls) before editing any code. This analysis paralysis delays implementation without altering the design.
- **Actionable Rule:** When implementing a task whose design is already specified under Section I:
  1. **Strict 5-Call Exploration Cap:** Do not execute more than 5 read-only orientation tool calls before writing the initial code or test files.
  2. **Scaffold First:** Immediately create or update the specified target modules based on the task specification.
  3. **Targeted Verification:** Let static analysis (`run_qa.py --preflight`) and targeted unit tests reveal missing imports or type errors rather than pre-exploring hypothetical call-graph dependencies.
- **Examples:**
  - ❌ Bad: Running 70+ AST queries across all scene files and drawing models before writing `tree_node.py` when Section I already defined its exact structure.
  - ✅ Good: Moving the task to active, checking out the branch, and immediately writing the planned `tree_node.py` and `tree_builder.py` files.

### LL-IMP-018: Disable stretchLastSection for Fixed Trailing Columns in Qt TreeViews

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-218
- **Tasks:** TASK-218
- **Summary:** In `QTreeView` / `QHeaderView`, `stretchLastSection` is enabled (`True`) by default. When configuring multi-column tree views with trailing fixed-width columns (e.g. Game and Guide visibility toggle columns), the final column will stretch to fill the viewport and silently ignore `setSectionResizeMode(Fixed)` and `resizeSection()` unless `setStretchLastSection(False)` is explicitly called on the header.
- **Actionable Rule:** When designing multi-column tree views where intermediate or leading columns stretch (e.g. item label) while trailing columns must remain fixed:
  1. Always call `header.setStretchLastSection(False)` before configuring column resize modes.
  2. Set `QHeaderView.ResizeMode.Stretch` on the expanding column (`COL_LABEL`) and `QHeaderView.ResizeMode.Fixed` with explicit `resizeSection(col, width)` on trailing columns.
- **Examples:**
  - ❌ Bad:
    ```python
    header.setSectionResizeMode(col_label, QHeaderView.ResizeMode.Stretch)
    header.setSectionResizeMode(col_guide, QHeaderView.ResizeMode.Fixed)
    header.resizeSection(col_guide, 50)
    # col_guide still stretches to fill viewport because stretchLastSection is True by default!
    ```
  - ✅ Good:
    ```python
    header.setStretchLastSection(False)
    header.setSectionResizeMode(col_label, QHeaderView.ResizeMode.Stretch)
    header.setSectionResizeMode(col_guide, QHeaderView.ResizeMode.Fixed)
    header.resizeSection(col_guide, 50)
    ```

---

## 4. Tooling & Agent Execution

### LL-TOL-001: Favor Dedicated Python Helper Scripts on Windows

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-161
- **Tasks:** TASK-125, TASK-161
- **Summary:** Complex PowerShell string replacement or file piping commands frequently fail or mangle UTF-8 encodings in Windows CI and local shells.
- **Actionable Rule:** When batch-processing files or running multi-file migrations, write and execute a temporary Python script in `scratch/` rather than complex inline PowerShell commands.
- **Examples:**
  - ❌ Bad:
    ```powershell
    Get-ChildItem -Recurse *.py | ForEach-Object { (Get-Content $_) -replace 'old','new' | Set-Content $_ }
    ```
  - ✅ Good:
    ```python
    # Run a scratch Python script with pathlib and utf-8 encoding:
    # python scratch/migrate_files.py
    ```

### LL-TOL-002: AST-First on Compliance Test Files

- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-161
- **Tasks:** TASK-158, TASK-161
- **Summary:** Viewing large (>300 LOC) compliance test suites directly with `view_file` wastes token budget and triggers anti-loop constraints.
- **Actionable Rule:** Use `inspect_ast.py test-func` or `inspect_ast.py tests <RULE-ID>` instead of reading entire compliance test files.

### LL-TOL-003: Targeted Search and Test Index Lookups for Batch Migrations

- **Status:** [ESCALATE] | **Occurrences:** 3 | **Last Seen:** TASK-203
- **Tasks:** TASK-169, TASK-170, TASK-203
- **Summary:** Broad exploratory file view calls across dozens of test files during cross-suite migrations create high orientation overhead (>20 tool calls).
- **Actionable Rule:** When discovering target test locations or pattern usages for batch migration, use `test_index.json` or `grep_search` with targeted path globs rather than full-file exploratory reads.

### LL-TOL-004: Parse and Preserve Existing Custom Learnings in Auto-Formatters

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-170
- **Tasks:** TASK-170
- **Summary:** Automated task retrospective generators clobbered human/agent-written findings with default placeholders when calculating metrics.
- **Actionable Rule:** Auto-formatters that replace task sections must parse and preserve existing non-default bullet items from the target markdown block before rewriting it.

### LL-TOL-005: Explicit Sub-Project PYTHONPATH in Root Pytest Invocations

- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-178
- **Tasks:** TASK-178
- **Summary:** Invoking `poetry run pytest demo_game/tests/...` from the workspace root fails with `ModuleNotFoundError: No module named 'game'` because `demo_game/src` is a standalone project structure and is not in the default pythonpath.
- **Actionable Rule:** Always pass `-o pythonpath=demo_game/src` when running targeted pytest commands against `demo_game/tests/`, or configure it centrally in pytest options.
- **Examples:**
  - ❌ Bad:
    ```bash
    poetry run pytest demo_game/tests/
    ```
  - ✅ Good:
    ```bash
    poetry run pytest -o pythonpath=demo_game/src demo_game/tests/
    ```
