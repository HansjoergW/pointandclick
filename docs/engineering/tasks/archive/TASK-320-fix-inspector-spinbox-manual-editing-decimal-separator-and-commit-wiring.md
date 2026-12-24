---
id: TASK-320
title: Fix Inspector SpinBox Manual Editing, Decimal Separator, and Commit Wiring
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-320: Fix Inspector SpinBox Manual Editing, Decimal Separator, and Commit Wiring."
tags: [task, bug_fix]
---

# TASK-320: Fix Inspector SpinBox Manual Editing, Decimal Separator, and Commit Wiring

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Specifications: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md)
  - Active Guidelines: [docs/engineering/guidelines/designer.md](../../guidelines/designer.md) (`P-CDE-QT6-001`, `P-CDE-QT6-010`, `P-CDE-QT6-013`, `P-CDE-QT6-014`), [docs/engineering/guidelines/code.md](../../guidelines/code.md) (`CDE-PYT-018`), [docs/engineering/guidelines/tests.md](../../guidelines/tests.md) (`CDE-TST-001`, `CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `94fabac3-fe8d-448a-8e03-cf050a81c505`
  - **Implementation Conversation ID:** `94fabac3-fe8d-448a-8e03-cf050a81c505`
  - **Retrospective Conversation ID:** `94fabac3-fe8d-448a-8e03-cf050a81c505`
  - **Design & Thought Log:** [TASK-320-thoughts.md](../../../scratch/TASK-320-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-320-preparation-logs.zip](./TASK-320-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-320-logs.zip](./TASK-320-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-320-retro-logs.zip](./TASK-320-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Eliminate erratic manual keyboard editing across all Scene Designer (`pacdesigner`) inspector spinboxes by introducing unified `InspectorSpinBox` and `InspectorDoubleSpinBox` widgets with `keyboardTracking=False`, dual decimal separator support (`.` and `,`), permissive intermediate editing (`Backspace`/`Delete`, clearing, and inserting digits beyond `decimals()`), and clean commit-on-`Enter`/focus-out wiring compliant with `P-CDE-QT6-013`.

### 2. Functional & Technical Acceptance Criteria
- [x] Typing into any integer or float inspector spinbox does not trigger mid-typing canvas refreshes, `setValue()` overwrites, or cursor jumps; values commit on `Enter`/`Return`, `Tab`, or focus-out (`editingFinished`).
- [x] Clicking spinner up/down buttons, pressing Up/Down arrows, or using the mouse wheel continues to update values immediately (live preview where wired, atomic `QUndoCommand` on `editingFinished`).
- [x] Float inspector spinboxes accept both `.` and `,` as the decimal separator regardless of OS locale, normalizing display to canonical `.` formatting (`QLocale.c()`).
- [x] `Backspace` and `Delete` cleanly remove characters (including clearing the field to an empty string or lone `-` when negative values are allowed) without snapping or rejecting intermediate states.
- [x] Typing/inserting additional digits into a float spinbox that already has `decimals()` fractional digits (e.g., typing `5` into `1.00`) is permitted as an intermediate state and rounded/clamped cleanly on commit.
- [x] All `QSpinBox` / `QDoubleSpinBox` instances across `src/pacdesigner/inspector/` and `src/pacdesigner/preview/run_dialog.py` use `InspectorSpinBox` / `InspectorDoubleSpinBox`.
- [x] Remaining single-tier `valueChanged` direct-commit handlers (`DrawingVisualSection`, `DrawingInspector`, `EllipseMovementSection`, `EntranceDetailInspector`) commit via `editingFinished` (and do not push `QUndoCommand`s per keystroke).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Bug Reproduction & Root Cause
- **Observed Behavior:**
  1. Typing a single digit into integer or float inspector fields suddenly replaces the field with a different value or jumps the cursor.
  2. Entering floats is confusing due to OS locale `.` vs `,` mismatch.
  3. `Delete`/`Backspace` fails to cleanly clear or edit numbers.
  4. Inserting digits into a float spinbox that already shows 2 decimal places is rejected outright.
- **Expected Behavior:**
  - Manual typing behaves like a predictable text field: accept `.` and `,` for decimals, allow `Backspace`/`Delete` and temporary extra decimal digits, and commit cleanly on `Enter`, `Tab`, or clicking outside (Option A, user-approved). Spinner up/down buttons and wheel remain instant.
- **Root Cause Hypothesis:**
  1. Only `CoordinateListWidget` calls `setKeyboardTracking(False)`; all other ~17 modules leave Qt's default `keyboardTracking=True`, firing `valueChanged` on every keystroke.
  2. Several inspectors (`DrawingVisualSection`, `DrawingInspector`, `EllipseMovementSection`, `EntranceDetailInspector`) commit directly in `valueChanged`, emitting `drawing_changed`/`scene_changed` -> `InspectorPanel.refresh()` -> `setValue()` mid-typing.
  3. Default `QDoubleSpinBox` relies on the system `QLocale` (rejecting `.` on German Windows) and its default `validate()` rejects strings exceeding `decimals()` digits or empty/sign-only intermediate text.

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - New module `src/pacdesigner/inspector/numeric_spinbox.py` exporting:
    - `InspectorSpinBox(QSpinBox)` with keyword-only `__init__(self, *, parent: QWidget | None = None) -> None`.
    - `InspectorDoubleSpinBox(QDoubleSpinBox)` with keyword-only `__init__(self, *, parent: QWidget | None = None) -> None`.
  - Re-export `InspectorSpinBox` and `InspectorDoubleSpinBox` from `src/pacdesigner/inspector/__init__.py`.
- **Design Decisions & Patterns:**
  - **Option A (User-Approved):** Commit manual keyboard edits on `Enter`/`Return`, `Tab`, or focus-out (`setKeyboardTracking(False)` by default on both classes). No debounce timer. Spinner buttons/wheel remain immediate.
  - **`InspectorSpinBox` Validation & Fixup:**
    - `setKeyboardTracking(False)`.
    - `validate(self, input: str, pos: int)`: allow empty string `""` and (when `minimum() < 0`) lone `"-"` as `QValidator.State.Intermediate`; allow valid integer strings (even temporarily outside `[minimum(), maximum()]` while typing a multi-digit number, returning `Intermediate` if out of range and `Acceptable` if in range); reject non-numeric characters (`Invalid`).
    - `fixup(self, input: str)`: strip whitespace; if empty or lone `"-"`, return `str(self.value())` (restores last committed value safely); otherwise parse integer and clamp to `[minimum(), maximum()]`.
  - **`InspectorDoubleSpinBox` Validation, Parsing & Fixup:**
    - `setKeyboardTracking(False)` and `setLocale(QLocale.c())` for canonical `.` formatting.
    - Helper `_normalize_decimal_text(*, text: str) -> str`: strips whitespace and replaces `,` with `.`.
    - `validate(self, input: str, pos: int)`: normalize `,` -> `.`; reject multiple decimal points or invalid characters (`Invalid`); allow `""`, lone `"-"` (when `minimum() < 0`), trailing `"."`, `"-."`, and any finite decimal string with arbitrary fractional digits as `Intermediate` (or `Acceptable` when within `[minimum(), maximum()]` and fractional digits `<= decimals()`).
    - `valueFromText(self, text: str) -> float`: normalize `,` -> `.` and parse `float`, falling back to `self.value()` on empty/incomplete input.
    - `fixup(self, input: str) -> str`: normalize `,` -> `.`, parse `float`, clamp to `[minimum(), maximum()]`, and format rounded to `decimals()` via `self.textFromValue(...)`.
  - **Two-Tier Commit Cleanup (`P-CDE-QT6-013`):**
    - `DrawingVisualSection`: connect drawbox (`_x1_spin`, `_y1_spin`, `_x2_spin`, `_y2_spin`), `_ground_offset_spin`, `_scale_spin`, `_speed_spin` to `editingFinished` for atomic command commits (keeping aspect-ratio preview calculation on `valueChanged` with signal blocking so spinner buttons still stay synchronized).
    - `DrawingInspector`: connect `_obstacle_depth_spin` and `_obstacle_width_spin` to `editingFinished` for committing updates.
    - `EllipseMovementSection`: connect center, radius, altitude, and drift spinboxes to `editingFinished` for pushing `ModifyEllipseGeometryCommand` / `UpdateDrawingPropertyCommand`.
    - `EntranceDetailInspector`: connect `_x_spin` and `_y_spin` to `editingFinished` instead of `valueChanged`.
  - **PySide6 C++ Override & Keyword-Only Compliance (`pyproject.toml`):**
    - Add `"src/pacdesigner/inspector/numeric_spinbox.py" = ["too-many-positional-arguments"]` to `[tool.ruff.lint.per-file-ignores]` for Qt C++ virtual overrides (`validate`, `valueFromText`, `fixup`).
    - Whitelist any required Qt C++ method names (`c`, `textFromValue`, `valueFromText`, `fixup`, `validate`) in `[tool.compliance.keyword_only_calls.allowed_methods] pyside6_qt` if invoked positionally.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Bug Reproduction & Regression Tests (`DOC-TSK-005`)**
    - Source: None
    - Tests:
      - `[NEW]` `tests/functional/unit/pacdesigner/inspector/test_numeric_spinbox.py` (reproducing `.`/`,` decimal input, extra-decimal insertion, `Backspace`/empty clearing, and `keyboardTracking=False` behavior)
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` (reproducing mid-typing `valueChanged` commit / overwrite)
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` (reproducing obstacle spinbox `editingFinished` commit discipline)
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` (reproducing ellipse spinbox `editingFinished` commit discipline)
      - `[MODIFY]` `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` (reproducing entrance spinbox `editingFinished` commit discipline)
    - Gate: Confirm new reproduction tests fail before fix (`poetry run pytest ...`) -> `git commit`
  - [x] **WP2: Implement `InspectorSpinBox` & `InspectorDoubleSpinBox`**
    - Source:
      - `[NEW]` `src/pacdesigner/inspector/numeric_spinbox.py`
      - `[MODIFY]` `src/pacdesigner/inspector/__init__.py`
      - `[MODIFY]` `pyproject.toml` (Ruff per-file-ignores + PySide6 whitelist if needed)
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_numeric_spinbox.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Migrate All Inspector SpinBoxes & Fix Single-Tier Commit Wiring**
    - Source:
      - `[MODIFY]` `src/pacdesigner/inspector/coordinate_list_widget.py`
      - `[MODIFY]` `src/pacdesigner/inspector/cutscene_step_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/drawing_audio_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/drawing_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/drawing_perspective_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/drawing_visual_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/hotspot_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/layer_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/environment/audio_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/environment/scene_environment_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/movement/ellipse_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/movement/stationary_section.py`
      - `[MODIFY]` `src/pacdesigner/inspector/player/entrances_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/player/entrance_detail_inspector.py`
      - `[MODIFY]` `src/pacdesigner/inspector/player/player_inspector.py`
      - `[MODIFY]` `src/pacdesigner/preview/run_dialog.py`
    - Tests:
      - All `tests/functional/unit/pacdesigner/inspector/` and `tests/functional/unit/pacdesigner/preview/` tests (adapting existing `setValue(...)` calls in `test_drawing_visual_section.py`, `test_drawing_inspector.py`, `test_ellipse_section.py`, and `test_entrance_detail_inspector.py` to emit `editingFinished.emit()` for two-tier commit compliance)
      - `[MODIFY]` `tests/functional/e2e/pacdesigner/support/inspector_driver.py` (emit `editingFinished.emit()` on Entrance, Obstacle, Drawbox, and Ellipse spinboxes in E2E driver helper; verify `tests/functional/e2e/pacdesigner/`)
    - Gate: Targeted pytest (unit + E2E) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + independent read-only audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**

  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/inspector/numeric_spinbox.py` | Source | 0 (NEW) | ~140 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/__init__.py` | Source | 1 | +5 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/coordinate_list_widget.py` | Source | 384 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/cutscene_step_inspector.py` | Source | 545 | ~0 | Keep (Advisory Zone; swap constructor only, 0 net LOC) |
  | `src/pacdesigner/inspector/drawing_audio_section.py` | Source | 303 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/drawing_inspector.py` | Source | 414 | +5 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/drawing_perspective_section.py` | Source | 297 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 373 | +15 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 215 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/layer_inspector.py` | Source | 333 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/audio_inspector.py` | Source | 251 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/scene_environment_inspector.py` | Source | 303 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py` | Source | 378 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 113 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/movement/ellipse_section.py` | Source | 211 | +10 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/movement/stationary_section.py` | Source | 128 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/entrances_inspector.py` | Source | 165 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 109 | +5 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 341 | ~0 | Keep (Green Zone) |
  | `src/pacdesigner/preview/run_dialog.py` | Source | 344 | ~0 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_numeric_spinbox.py` | Test | 0 (NEW) | ~180 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 228 | +35 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 190 | +25 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py` | Test | 74 | +25 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` | Test | 78 | +25 | Keep (Green Zone) |
  | `tests/functional/e2e/pacdesigner/support/inspector_driver.py` | Test Support | 756 | +14 (or net -20 via helper) | Keep (Advisory Zone; <= 800 hard ceiling) |

- **ADR Reference:** None (self-contained UI widget refinement aligned with `P-CDE-QT6-013`).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/designer.md).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Reusable Numeric SpinBoxes (`pacdesigner.inspector`)**
  - [NEW] [numeric_spinbox.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/numeric_spinbox.py)
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/__init__.py)
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml)
- [x] **Component: Inspector & Preview SpinBox Migration + Two-Tier Commit Wiring**
  - [MODIFY] [coordinate_list_widget.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/coordinate_list_widget.py)
  - [MODIFY] [cutscene_step_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/cutscene_step_inspector.py)
  - [MODIFY] [drawing_audio_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_audio_section.py)
  - [MODIFY] [drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py)
  - [MODIFY] [drawing_perspective_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_perspective_section.py)
  - [MODIFY] [drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_visual_section.py)
  - [MODIFY] [hotspot_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot_inspector.py)
  - [MODIFY] [layer_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/layer_inspector.py)
  - [MODIFY] [audio_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/audio_inspector.py)
  - [MODIFY] [scene_environment_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/scene_environment_inspector.py)
  - [MODIFY] [static_audio_emitter_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/static_audio_emitter_inspector.py)
  - [MODIFY] [embedded_hotspot_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py)
  - [MODIFY] [ellipse_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/ellipse_section.py)
  - [MODIFY] [stationary_section.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/movement/stationary_section.py)
  - [MODIFY] [entrances_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/entrances_inspector.py)
  - [MODIFY] [entrance_detail_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/entrance_detail_inspector.py)
  - [MODIFY] [player_inspector.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/player/player_inspector.py)
  - [MODIFY] [run_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacdesigner/preview/run_dialog.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] [test_numeric_spinbox.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_numeric_spinbox.py)
  - [MODIFY] [test_layer_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_layer_inspector.py)
  - [MODIFY] [test_drawing_visual_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py)
  - [MODIFY] [test_drawing_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py)
  - [MODIFY] [test_ellipse_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/movement/test_ellipse_section.py)
  - [MODIFY] [test_entrance_detail_inspector.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py)
- [x] **E2E Test Support**
  - [MODIFY] [inspector_driver.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/support/inspector_driver.py)

### 3. Execution Log / Notes
- **WP1:** Added 5 reproduction tests across `test_layer_inspector.py`, `test_drawing_visual_section.py`, `test_drawing_inspector.py`, `test_ellipse_section.py`, and `test_entrance_detail_inspector.py`. Confirmed all 5 fail against current production code (`5 failed` in 1.33s).
- **WP2:** Implemented `InspectorSpinBox` and `InspectorDoubleSpinBox` in `src/pacdesigner/inspector/numeric_spinbox.py`, exported from `src/pacdesigner/inspector/__init__.py`, updated `pyproject.toml` Qt override/whitelist entries and docstring audit cache. Verified `test_numeric_spinbox.py` (`7 passed`) and full `--preflight` (`8/8 PASS`).
- **WP3:** Migrated all 18 `pacdesigner` files to `InspectorSpinBox`/`InspectorDoubleSpinBox`, switched `DrawingVisualSection`, `DrawingInspector`, `EllipseMovementSection`, and `EntranceDetailInspector` spinboxes to `editingFinished` commits, and updated unit tests + `inspector_driver.py`. Verified `147 passed` across all inspector/preview unit + E2E tests and full `--preflight` (`8/8 PASS`).
- **WP4:** Synchronized indexes (`tools.indexing`) and executed full monolithic QA gate (`poetry run python run_qa.py`): 15/15 checks passed (`89.74s`). Ready for user review and `/finalize-task`.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & E2E Tests:** `poetry run pytest tests/functional/unit/pacdesigner/inspector/ tests/functional/unit/pacdesigner/preview/ tests/functional/e2e/pacdesigner/` (`147 passed`)
- [x] **Static Code Analysis & Full QA Gate:** `poetry run python run_qa.py` (`15/15 PASS`)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Reproduction test confirmed failing before fix and passing after fix

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (89.74s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.34s)
  [PASS]  Ruff Lint Check (Framework) (0.33s)
  [PASS]  Pyright Type Check (Framework) (43.26s)
  [PASS]  ASE Static Compliance Check (46.60s)
  [PASS]  Pytest Functional (Framework) (57.10s)
  [PASS]  Pytest E2E (Scene Designer) (16.83s)
  [PASS]  Pytest E2E (Framework) (13.07s)
  [PASS]  Pytest Tools (47.61s)
  [PASS]  Pytest Repository Scripts (16.45s)
  [PASS]  Pytest Agent Skills (48.64s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.26s)
  [PASS]  Pyright Type Check (Demo Game) (6.75s)
  [PASS]  Pytest Functional (Demo Game) (16.96s)
  [PASS]  Pytest Compliance (Demo Game) (12.29s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 80 agent steps
- **Phases (Tools & Turns):** Prep: 59 tools (5 user turns) | Impl: 114 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 14 calls (before first code edit) | Prep Orient: 59 calls
- **Total Tool Invocations:** 173
- **Top Tools:** `run_command`: 47 (27.2%), `read_file`: 40 (23.1%), `edit_file`: 32 (18.5%), `update_focus`: 27 (15.6%), `call_mcp_tool`: 15 (8.7%)
- **Code Churn:** +1218 / -389 lines (Net: +829, Total: 1607 across 16 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.38 | **Targeted Inspection Ratio:** 0.40

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (14 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Auditing existing unit tests and `tests/functional/e2e/pacdesigner/support/inspector_driver.py` during `/review-task` caught all missing `editingFinished.emit()` calls upfront before implementation, keeping WP3 E2E runs green on the first pass.
- PySide6 `QSpinBox.validate` / `QDoubleSpinBox.validate` virtual overrides must be annotated as returning `tuple[QValidator.State, str, int]` (not `object`) for Pyright compatibility, and complex validation logic should be decomposed into private helpers upfront to satisfy `CDE-PYT-021` and Ruff's 12-branch ceiling.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-320-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

