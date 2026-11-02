---
id: TASK-231
title: fix-scene-designer-inspector-inputs-and-asset-navigation
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-231: Fix Scene Designer UI bugs: waypoint coordinate spinner focus loss, canvas refresh synchronization on inspector edits, volume slider initial position, and asset file picker directory navigation flexibility."
tags: [task, bug_fix, pacdesigner, inspector, canvas, asset_picker, ui]
---

# TASK-231: Fix Scene Designer Inspector Inputs, Canvas Sync, and Asset Picker Flexibility

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:**
  - Requirement: None
  - Bug Report: User reported in session `2591e31f-a5a7-45cc-8cc8-2e52c8cbc3da`
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [task_workflow_guideline.md](../../guidelines/document/task_workflow_guideline.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md), [test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `2591e31f-a5a7-45cc-8cc8-2e52c8cbc3da`
  - **Implementation Conversation ID:** `2591e31f-a5a7-45cc-8cc8-2e52c8cbc3da`
  - **Retrospective Conversation ID:** `2591e31f-a5a7-45cc-8cc8-2e52c8cbc3da`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-231-preparation-logs.zip](./TASK-231-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-231-logs.zip](./TASK-231-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-231-retro-logs.zip](./TASK-231-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via AST MCP tools (`ast_find_symbol`, `ast_get_outline`, `ast_get_body`, etc.) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fix four reported usability and synchronization defects in `pacdesigner`:
1. **Waypoint Coordinate Spinner Focus Loss:** When editing coordinates directly in `CoordinateListWidget` spinboxes, typing triggers a feedback loop (`valueChanged` $\rightarrow$ `_adapter.update_coordinate` $\rightarrow$ `drawing_changed` / `walkbox_changed` $\rightarrow$ `refresh` $\rightarrow$ row restyling / re-focus or widget rebuild) that steals input focus, preventing subsequent digit entry without clicking again.
2. **Guide-Pane / Canvas Update Synchronization Lag:** Inspector edits to geometry or properties do not immediately trigger a canvas repaint in `CanvasPaneWidget` unless an explicit mouse click on the canvas occurs. `CanvasPaneWidget` lacks reactive connections to `walkbox_changed`, `hotspot_changed`, and `drawing_changed` signals from `DocumentContext` and `SceneProjectionBuilder`.
3. **Volume Slider Initial Position at Zero:** In `AudioInspector`, `_refresh_channel` updates the `QDoubleSpinBox` for volume (`track.volume`) but fails to synchronize the corresponding `QSlider`, leaving the slider stuck at 0 (or default) upon initial scene load.
4. **Asset File Picker Directory Scope Limitation:** `ScopedAssetPicker` is hard-coded or constrained to single subfolders (e.g. `assets/objects` or `assets/sprites`), with no directory navigation or folder dropdown. Users cannot select sprite animations, character assets, or items located elsewhere in `assets/`. The picker must provide flexible directory navigation or root browsing within `assets/` and its subdirectories.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Continuous Keyboard Input in Waypoint Spinners):** In `CoordinateListWidget`, typing multiple digits into either the X or Y `QDoubleSpinBox` retains widget focus. The user can type consecutive digits (e.g. `1`, `2`, `0`) without focus being stolen or requiring mouse re-focusing.
- [ ] **AC2 (Immediate Canvas Refresh on Inspector / Guide-Pane Changes):** Modifying any entity property or coordinate in an inspector (walkbox, hotspot, drawing, environment) immediately causes `CanvasPaneWidget` to re-project and repaint (`update()`), without requiring a canvas mouse click or focus change.
- [ ] **AC3 (Accurate Volume Slider Initial Value):** When `AudioInspector.refresh()` runs, both the volume spinbox and the volume slider are initialized to the model's volume value (e.g., `1.0` $\rightarrow$ `100`, `0.75` $\rightarrow$ `75`).
- [ ] **AC4 (Flexible Asset Picker Subdirectory Navigation):** `ScopedAssetPicker` provides folder navigation (e.g. directory selector combo/tree or folder breadcrumb/list) allowing users to navigate and pick valid image assets across any subfolder under `assets/` (e.g. `assets/objects`, `assets/sprites`, `assets/characters`, etc.).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Root Cause Analysis & Detailed Fix Strategy:

1. **Issue 1: Focus Loss in `CoordinateListWidget`**
   - **Root Cause:** In `CoordinateListWidget._create_realtime_handler`, `valueChanged` triggers `self._selected_index = index`, `self._apply_row_selection_styles()`, and `self._adapter.update_coordinate(...)`. The signal emission from the adapter causes context signals (`drawing_changed` / `walkbox_changed`), which in turn triggers `CoordinateListWidget.refresh()` or re-selection handlers. Even during partial refresh, modifying styles on parent widgets or emitting selection events while the line edit has active focus disrupts Qt's internal focus state.
   - **Fix:** In `CoordinateListWidget`, check if the active spinbox or its child `QLineEdit` currently has focus (`spin.hasFocus()` or `spin.findChild(QLineEdit).hasFocus()`). When updating values programmatically or in realtime handlers, preserve and restore focus. Furthermore, in `_create_realtime_handler`, do not re-apply styles or emit selection changes if `self._selected_index == index` already. In `refresh()`, skip row re-styling if the active child spinbox has focus.

2. **Issue 2: Canvas Update Lag on Inspector Edits**
   - **Root Cause:** `CanvasPaneWidget.__init__` connects to `self._context.selection_changed`, `entity_visibility_changed`, `layer_visibility_changed`, and `item_visibility_changed`. It does **not** connect to `self._context.walkbox_changed`, `self._context.hotspot_changed`, or `self._context.drawing_changed`. Furthermore, `SceneProjectionBuilder` updates the internal `CanvasSceneModel` on `drawing_changed`, but `CanvasPaneWidget` was never informed that geometry or element state changed unless a click happened (which triggers selection / mouse event handlers that repaint).
   - **Fix:** Connect `CanvasPaneWidget` to `self._context.walkbox_changed`, `self._context.hotspot_changed`, and `self._context.drawing_changed` to immediately trigger `self.update()`. Also connect `CanvasSceneModel.element_added`, `element_removed`, and `model_reset` in `CanvasPaneWidget` so any projection update immediately schedules a repaint. Additionally, ensure `SceneProjectionBuilder` handles `walkbox_changed` and `hotspot_changed` to re-project geometry in real-time.

3. **Issue 3: Volume Slider Initial Position at Zero**
   - **Root Cause:** In `AudioInspector._refresh_channel` (lines 173–216), `spin.setValue(...)` is called inside `spin.blockSignals(True) ... spin.blockSignals(False)`. Because signals are blocked, the `_make_spin_sync` slot is never triggered to synchronize `slider.setValue(...)`. The slider is never directly set in `_refresh_channel`!
   - **Fix:** In `AudioInspector._refresh_channel`, explicitly set `slider.blockSignals(True)`, `slider.setValue(int(volume * 100))`, `slider.blockSignals(False)` alongside `spin.setValue(volume)`.

4. **Issue 4: Asset Picker Subfolder Scope**
   - **Root Cause:** `ScopedAssetPicker.__init__` accepts a single `scope_dir` (e.g. `"assets/objects"`) and strictly searches `target_dir = root / self._scope_dir`. Callers in `DrawingVisualSection._on_browse_asset` hardcode `scope_dir="assets/objects"`. There is no mechanism in `ScopedAssetPicker` to change directory or view sibling/sub folders.
   - **Fix:** In `ScopedAssetPicker`, add a subdirectory selector dropdown (`QComboBox`) at the top of the dialog populated with all subdirectories under `assets/` (or relative to `assets/`), defaulting to the caller's suggested scope or the current asset's folder. When the user changes the folder combo, refresh `_populate_assets()` for the selected subfolder. Also allow navigating up/into directories or defaulting base root to `assets/`.

#### Target Files & Work Packages:
- **WP1: Bug Reproduction & Regression Tests (DOC-TSK-005)**
  - Source: None
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` (Verify focus retention during continuous text input)
    - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` (Verify `walkbox_changed`, `hotspot_changed`, and `drawing_changed` trigger canvas update)
    - `tests/functional/unit/pacdesigner/inspector/environment/test_audio_inspector.py` (Verify slider initial position synchronization in `_refresh_channel`)
    - `tests/functional/unit/pacdesigner/inspector/dialogs/test_scoped_asset_picker.py` (Verify folder switching and asset selection across subdirectories)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP2: Fix Coordinate Spinner Focus & Audio Volume Slider Initialization**
  - Source:
    - `src/pacdesigner/inspector/coordinate_list_widget.py`
    - `src/pacdesigner/inspector/environment/audio_inspector.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`
    - `tests/functional/unit/pacdesigner/inspector/environment/test_audio_inspector.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP3: Fix Canvas Reactive Update on Inspector Edits**
  - Source:
    - `src/pacdesigner/canvaspane/canvas_pane_widget.py`
    - `src/pacdesigner/canvaspane/projection_builder.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP4: Flexible Asset Picker Subdirectory Navigation**
  - Source:
    - `src/pacdesigner/inspector/dialogs/scoped_asset_picker.py`
    - `src/pacdesigner/inspector/drawing_visual_section.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/dialogs/test_scoped_asset_picker.py`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP5: Full Verification & QA Gate**
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate)

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/inspector/coordinate_list_widget.py` | Source | 368 | +15 | **Watch LOC ($\le 400$)**: Minimal surgical edit, do not exceed 400 LOC |
| `src/pacdesigner/inspector/environment/audio_inspector.py` | Source | 238 | +10 | Keep (well below 400 LOC) |
| `src/pacdesigner/canvaspane/canvas_pane_widget.py` | Source | 216 | +15 | Keep (well below 400 LOC) |
| `src/pacdesigner/canvaspane/projection_builder.py` | Source | 215 | +15 | Keep (well below 400 LOC) |
| `src/pacdesigner/inspector/dialogs/scoped_asset_picker.py` | Source | 196 | +35 | Keep (well below 400 LOC) |
| `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 262 | +5 | Keep (well below 400 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py` | Test | 261 | +25 | Keep (well below 400 LOC) |
| `tests/functional/unit/pacdesigner/inspector/environment/test_audio_inspector.py` | Test | 52 | +25 | Keep (well below 400 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py` | Test | 131 | +30 | Keep (well below 400 LOC) |
| `tests/functional/unit/pacdesigner/inspector/dialogs/test_scoped_asset_picker.py` | Test | 78 | +30 | Keep (well below 400 LOC) |

- **ADR Reference:** None

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Coordinate List Widget**
  - [MODIFY] `src/pacdesigner/inspector/coordinate_list_widget.py`
- [x] **Component: Audio Inspector**
  - [MODIFY] `src/pacdesigner/inspector/environment/audio_inspector.py`
- [x] **Component: Canvas Pane Widget & Projection Builder**
  - [MODIFY] `src/pacdesigner/canvaspane/canvas_pane_widget.py`
  - [MODIFY] `src/pacdesigner/canvaspane/projection_builder.py`
- [x] **Component: Scoped Asset Picker & Visual Section**
  - [MODIFY] `src/pacdesigner/inspector/dialogs/scoped_asset_picker.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/test_coordinate_list_widget.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/environment/test_audio_inspector.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/test_canvas_pane_widget.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/dialogs/test_scoped_asset_picker.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented bug reproduction tests across all 4 issue areas in `tests/functional/unit/pacdesigner/`. Verified defect reproduction failures with targeted pytest, and verified clean linting/typing via Ruff and Pyright.
- **WP2 Completed:** Fixed coordinate spinner focus by disabling keyboard tracking (`setKeyboardTracking(False)` on spinbox creation, allowing discrete typing without focus loss), and fixed audio inspector initial slider position in `_refresh_channel`. All targeted tests pass.
- **WP3 Completed:** Connected `CanvasPaneWidget` to `walkbox_changed`, `hotspot_changed`, and `drawing_changed` for immediate reactive repaint, and updated `SceneProjectionBuilder` to reproject geometry on walkbox and hotspot modifications.
- **WP4 Completed:** Enhanced `ScopedAssetPicker` with folder switcher `_dir_combo`, `current_scope_dir` property, and `set_scope_dir` method to discover and traverse all subfolders under `assets/` seamlessly. All unit tests pass.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/` (248 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (All checks passed)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (147.71s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 291 agent steps
- **Phases (Tools & Turns):** Prep: 118 tools (6 user turns) | Impl: 163 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 15 calls (before first code edit) | Prep Orient: 118 calls
- **Total Tool Invocations:** 281
- **Top Tools:** `run_command`: 158 (56.2%), `call_mcp_tool`: 66 (23.5%), `edit_file`: 32 (11.4%), `read_file`: 16 (5.7%), `manage_task`: 7 (2.5%)
- **Code Churn:** +667 / -361 lines (Net: +306, Total: 1028 across 11 files)
- **Read-to-Write Ratio:** 1.10 | **AST-to-View Ratio:** 4.88 | **Targeted Inspection Ratio:** 4.88

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (15 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (13 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (16 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Disable `keyboardTracking` (`setKeyboardTracking(False)`) on `QDoubleSpinBox` for coordinate list editors to prevent immediate re-entrant value/style changes from stealing text focus while typing.
- Always synchronize companion slider controls (`slider.setValue(...)`) with `blockSignals(True)` during programmatic inspector refresh to prevent sliders from being left at 0.
- Connect presentation views (`CanvasPaneWidget`) reactively to all scene mutator signals (`walkbox_changed`, `hotspot_changed`, `drawing_changed`) rather than relying purely on selection or mouse events.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-231-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
