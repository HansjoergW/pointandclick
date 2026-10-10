---
id: DOC-LESSONS-LEARNED
title: Repository Lessons Learned and Operational Knowledge
type: general
status: approved
description: Fast-cycle operational lessons learned buffer, recurrence counters, and guideline escalation registry.
tags: [lessons-learned, retrospective, efficiency, engineering]
last_audited_task: TASK-185
---

# Repository Lessons Learned & Operational Knowledge

> Fast-cycle buffer for operational learnings, pitfalls, and heuristics before formal graduation into guidelines.

---

## 1. Task Creation & Scoping

### LL-TSK-001: Upfront Module Size Check Must Include Test Files
- **Status:** [GRADUATED] | **Occurrences:** 6 | **Last Seen:** TASK-176
- **Tasks:** TASK-160, TASK-161, TASK-162, TASK-175, TASK-179, TASK-176
- **Summary:** Pre-flight sizing checks in Section I.3 often inspected `src/` modules but overlooked target test files, causing test modules to exceed 400 LOC unexpectedly (`CDE-TST-011`).
- **Actionable Rule:** When planning tests in Section I.3, verify and record existing target test file line counts in the `Module Size Pre-Flight Check` table; decompose upfront into dedicated test scenario files if approaching $\ge 200$ LOC.
- **Graduated By:** [TASK-179](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/archive/TASK-179-enforce-upfront-test-module-size-checks-and-graduate-ll-tsk-001.md), updating canonical [`task_template.md`](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/task_template.md), `.agents/skills/create-task/SKILL.md`, and `.agents/skills/review-task/SKILL.md`.

---

## 2. Task Review & Architecture Freeze

### LL-REV-001: Prevent Ad-Hoc Pattern Shifts during Review
- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-135
- **Tasks:** TASK-135
- **Summary:** Introducing new global design patterns (e.g. event subscriptions) without freezing the exact interfaces leads to implementation friction.
- **Actionable Rule:** In Section I.3, list exact method signatures and event names before approving a task.

### LL-REV-002: Visual Geometry and Virtual Resolution Parity in UI Tools
- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-162
- **Tasks:** TASK-160, TASK-162
- **Summary:** Background/foreground assets authored at high resolutions (e.g. 2752x1536) must immediately be scaled to virtual scene resolution (`scenery.world_bounds`) with smooth transformation (`Qt.TransformationMode.SmoothTransformation`). Never assume visual assets match geometric world units 1:1 natively.
- **Actionable Rule:** In scene/designer specs, define image scaling to virtual canvas coordinates upfront before placing walkboxes or hotspots.

---

## 3. Implementation & Verification

### LL-IMP-001: Central Resource Path Constant in Test Fixtures
- **Status:** [GRADUATED] | **Occurrences:** 6 | **Last Seen:** TASK-169
- **Tasks:** TASK-159, TASK-161, TASK-162, TASK-168, TASK-169
- **Summary:** Test files computing relative resources via multiple `.parents[N]` break when reorganized or moved across subdirectories.
- **Actionable Rule:** Always import and use `SUPPORT_RESOURCES_DIR` from test fixtures or support modules rather than computing directory ancestry.
- **Examples:**
  - ❌ Bad:
    ```python
    sample_path = Path(__file__).resolve().parent.parent.parent / "resources" / "test.png"
    ```
  - ✅ Good:
    ```python
    from tests.support.paths import SUPPORT_RESOURCES_DIR
    sample_path = SUPPORT_RESOURCES_DIR / "test.png"
    ```

### LL-IMP-002: Proactive Method Decomposition in Qt/UI Code
- **Status:** [GRADUATED] | **Occurrences:** 4 | **Last Seen:** TASK-180
- **Tasks:** TASK-160, TASK-162, TASK-178, TASK-180
- **Summary:** Appending layer rendering, coordinate transformation, walkbox updates, and hotspot item updates inside a single monolithic method (e.g. `rebuild_scene_items()`) quickly breaches the 12-branch and 50-statement thresholds in Ruff.
- **Actionable Rule:** Decompose UI rebuild routines upfront into small, focused private helper methods (e.g. `_load_background_layer()`, `_load_foreground_layer()`, `_update_walkbox_item()`, `_update_hotspot_items()`).
- **Graduated By:** [TASK-180](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-180-graduate-lessons-learned-ll-imp-002-and-ll-imp-004.md), adding guideline rule `CDE-PYT-021` to `python_coding_guideline.md` and updating `.agents/skills/pyside6-guide/SKILL.md`.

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

### LL-IMP-004: Direct Target Module Invocations in Unit Tests
- **Status:** [GRADUATED] | **Occurrences:** 6 | **Last Seen:** TASK-176
- **Tasks:** TASK-171, TASK-175, TASK-172, TASK-174, TASK-180, TASK-176
- **Summary:** Unit tests complying with `CDE-TST-004-C-01` (target module import rule) that test solely through higher-level facades (such as `cli` or `MainWindow`) do not actively reference the imported target symbols. Running `run_qa.py` triggers `ruff check --fix`, which prunes the imports as unused (`F401`), immediately breaking compliance checks on subsequent runs in an iterative loop.
- **Actionable Rule:** When authoring unit tests, always explicitly invoke, instantiate, or type-assert the target class or function directly (e.g. `assert isinstance(coord, PreviewActionsCoordinator)`, `runner.invoke(target_cmd, ...)`). Never leave imported target symbols unreferenced in the test body.
- **Graduated By:** [TASK-180](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-180-graduate-lessons-learned-ll-imp-002-and-ll-imp-004.md), updating guideline `CDE-TST-004`, enhancing compliance test `CDE-TST-004-C-01` with AST usage checks, and updating `.agents/skills/implement-functional-test/SKILL.md`.
- **Examples:**
  - ❌ Bad:
    ```python
    from pacframework.cli.commands.preview import preview_cmd
    from pacframework.cli.main import cli

    def test_preview(runner):
        # Target preview_cmd is imported but never referenced in the test body; ruff --fix removes it!
        runner.invoke(cli, ["preview", ...])
    ```
  - ✅ Good:
    ```python
    from pacframework.cli.commands.preview import preview_cmd

    def test_preview(runner):
        runner.invoke(preview_cmd, [...])
    ```


### LL-IMP-005: Declarative Engine Configuration Over Runtime Event Mutation
- **Status:** [GRADUATED -> CDE-PYT-020] | **Occurrences:** 3 | **Last Seen:** TASK-174
- **Tasks:** TASK-171, TASK-173, TASK-174
- **Summary:** Intercepting or suppressing core engine behavior (e.g. room transitions during scene preview) by mutating `frozen=True` dataclass event instances via `object.__setattr__` or subscription priority hacks breaks domain immutability and causes runtime fragility.
- **Actionable Rule:** Expose declarative configuration flags on the engine configuration models (`GameplayConfig`, `AssetConfig`) and enforce them centrally in domain coordinators (`SceneTransitionCoordinator`), rather than mutating events in transit.
- **Examples:**
  - ❌ Bad:
    ```python
    # Mutating a frozen domain event via object.__setattr__
    object.__setattr__(event, "is_suppressed", True)
    ```
  - ✅ Good:
    ```python
    # Configure behavior declaratively via configuration
    config.gameplay.allow_scene_transitions = False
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
- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-185
- **Tasks:** TASK-185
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
- **Status:** [ACTIVE] | **Occurrences:** 1 | **Last Seen:** TASK-185
- **Tasks:** TASK-185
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
- **Status:** [ACTIVE] | **Occurrences:** 2 | **Last Seen:** TASK-170
- **Tasks:** TASK-169, TASK-170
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


