---
id: TASK-063
title: Configure Code Complexity and Function Metrics in Ruff
type: task
status: completed
task_type: HARNESS_OPTIMIZATION
description: "Integrate and enforce static code complexity metrics and structure rules tailored for Agentic Coding / LLMs via Ruff and the QA check suite (`run_qa.py`). The settings are optimized for LLM readabilit."
tags: [task, refactoring, configure, code, complexity, function]
conversation_id: cc4043e3-ad2c-411f-9a2e-3dbf04d2505d
---

# TASK-063: Configure Code Complexity and Function Metrics in Ruff

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cc4043e3-ad2c-411f-9a2e-3dbf04d2505d`
  - **Design & Thought Log:** [TASK-063-thoughts.md](../../../scratch/TASK-063-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-063-logs.zip](./TASK-063-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Integrate and enforce static code complexity metrics and structure rules tailored for Agentic Coding / LLMs via Ruff and the QA check suite (`run_qa.py`). The settings are optimized for LLM readability and safe automated code editing (e.g., strict argument limits to prevent hallucinated parameter positions, moderate Cyclomatic Complexity and statement limits to keep methods modular, while explicitly omitting `max-returns` to encourage guard clauses and early exits). Establish a baseline first and refactor identified hotspots.

### 2. Functional & Technical Acceptance Criteria
- [x] Baseline analysis completed and documented in the task log.
- [x] Formal complexity rules (e.g. `CDE-PYT-006 Code Complexity and Metrics Limits`) added to [`docs/engineering/guidelines/code/python_coding_guideline.md`](../../guidelines/code/python_coding_guideline.md) with verifiable checklist items.
- [x] `pyproject.toml` enables LLM-optimized Ruff complexity and metric lint rule sets (`C901`, `PLR0912`, `PLR0913`, `PLR0915`, `PLR0917`, `PLR1702`).
- [x] `PLR0911` (too-many-returns) is explicitly disabled/omitted to support guard clauses and early return patterns.
- [x] Concrete thresholds for McCabe complexity, maximum arguments, branch counts, statement limits, and nested block depth are defined and documented in `pyproject.toml`.
- [x] Complex hotspots identified during baseline (e.g. `cutscene_runner._execute_current_step`, `pathfinding.py`, `scene_section.draw_debug`, `gameplay_view.py`, entity constructor parameter lists) are refactored into focused helpers, state handlers, or parameter/config models.
- [x] The full QA suite (`run_qa.py`) executes cleanly with zero complexity warnings/errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Ruff Configuration (`pyproject.toml`):**
  - Activate `C901` (McCabe complexity) with threshold (e.g. `max-complexity = 12` to allow structured dispatchers while keeping methods LLM-parsable).
  - Activate Pylint Refactor rules:
    - `PLR0913` / `PLR0917` (`max-args = 5` or `6`) to enforce clean parameter objects / dataclasses.
    - `PLR0912` (`max-branches = 12` to `14`).
    - `PLR0915` (`max-statements = 50`).
  - Explicitly omit `PLR0911` (Max returns) to favor guard clauses.
- **Baseline & Refactoring Strategy:**
  - Step 1: Execute initial baseline run across `src/` to collect violation metrics.
  - Step 2: Refactor long multi-branch functions (e.g. cutscene step execution, debug draw routines) into state/handler dictionaries or sub-methods.
  - Step 3: Bundle excessive constructor parameters (e.g. in `MovingEntity`, `GameplayView`, `CameraController`) using dataclasses/config models where suitable or keyword-only groupings.
- **Design Decisions & Patterns:**
  - Preserve all existing public APIs and behavioral contracts.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Guidelines & Documentation**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md`
- [x] **Component: Tooling & Config**
  - [MODIFY] `pyproject.toml`
- [x] **Component: Framework Refactoring**
  - [MODIFY] `src/pacframework/core/narrative/cutscene_runner.py`
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py`
  - [MODIFY] `src/pacframework/core/scene/entities.py`
  - [MODIFY] `src/pacframework/core/scene/scene_manager.py`
  - [MODIFY] `src/pacframework/presentation/camera_controller.py`
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`
  - [MODIFY] `src/pacframework/presentation/viewport.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [MODIFY] `src/pacframework/rendering/animation/lpc.py`
  - [MODIFY] `src/pacframework/rendering/drawables/animated_sprite.py`
  - [MODIFY] `src/pacframework/rendering/drawables/moving_image.py`
  - [MODIFY] `src/pacframework/rendering/entity_sprite_renderer.py`
  - [MODIFY] `src/pacframework/testing/validators.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance & Functional Tests**
  - [NEW] `tests/compliance/code/test_code_complexity.py`
  - [MODIFY] `tests/compliance/architecture/test_layers.py`
  - [MODIFY] `tests/compliance/test_guideline_coverage.py`
  - [MODIFY] `tests/functional/presentation/test_viewport.py`
  - [MODIFY] `tests/resources/generator.py`

### 3. Execution Log / Notes

#### Baseline-Messung (src/)
Initialer Lauf mit `C901`, `PLR0912`, `PLR0913`, `PLR0915`, `PLR0917` lieferte 44 Verstöße.

| Datei | Funktion / Methode | Regel & Messwert | Ursache / Geplantes Refactoring |
| :--- | :--- | :--- | :--- |
| `src/pacframework/core/engine/asset_config.py` | `_resolve_paths` | `C901` (11 > 10) | Geringe Überkomplexität (Loop + Dict Verzweigungen) |
| `src/pacframework/core/engine/game_config.py` | `from_dict` | `C901` (12 > 10) | Parsen vieler Sub-Configs -> Zerlegen in Sub-Parser |
| `src/pacframework/core/narrative/cutscene_runner.py` | `_execute_current_step` | `C901` (24 > 10), `PLR0912` (24 > 12), `PLR0915` (62 > 50) | Riesige Match/If-Kette -> Action-Handler Mapping |
| `src/pacframework/core/navigation/pathfinding.py` | `_is_line_of_sight_clear` | `C901` (12 > 10) | Bounding-Box/Segment-Checks |
| `src/pacframework/core/navigation/pathfinding.py` | `_generate_nav_nodes` | `C901` (13 > 10) | Polygon-/Grid-Knoten-Generierung |
| `src/pacframework/core/navigation/pathfinding.py` | `find_path` | `C901` (19 > 10), `PLR0912` (17 > 12), `PLR0915` (56 > 50) | A*-Algorithmus mit Post-Processing -> Auslagern von Path-Smoothing |
| `src/pacframework/core/navigation/pathfinding.py` | Helper | `PLR0913`/`PLR0917` (6 > 5) | Zu viele Koordinaten-Parameter -> `Point`/`Vector2D` Tupel |
| `src/pacframework/core/scene/entities.py` | `MovingEntity.__init__` | `PLR0913`/`PLR0917` (11 > 5) | Zu viele Parameter -> Parameter-Objekt / Config |
| `src/pacframework/core/scene/entities.py` | `StaticEntity.__init__` | `PLR0913`/`PLR0917` (10 > 5) | Zu viele Parameter -> Parameter-Objekt / Config |
| `src/pacframework/core/scene/scene_manager.py` | `get_hotspot_at` | `C901` (13 > 10), `PLR0912` (16 > 12) | Verzweigte Polygon/BBox Hit-Tests |
| `src/pacframework/presentation/camera_controller.py` | `__init__` | `PLR0913`/`PLR0917` (8 > 5) | Viewport/Bounds Parameter -> `CameraBounds` Dataclass |
| `src/pacframework/presentation/camera_controller.py` | `update` | `C901` (13 > 10), `PLR0912` (15 > 12) | Deadzone-, Bounds- & Smoothing-Logik trennen |
| `src/pacframework/presentation/ui/inventory_ui.py` | `__init__` | `PLR0913`/`PLR0917` (6 > 5) | Config-Parameter bündeln |
| `src/pacframework/presentation/ui/scene_section.py` | `draw_debug` | `C901` (16 > 10), `PLR0912` (17 > 12), `PLR0915` (56 > 50) | Walkbox-, Hotspot- & Node-Zeichnen in Unterfunktionen |
| `src/pacframework/presentation/viewport.py` | `screen_to_virtual` | `PLR0913`/`PLR0917` (6 > 5) | Screen/Virtual Koordinaten bündeln |
| `src/pacframework/presentation/views/gameplay_view.py` | `__init__` | `C901` (12 > 10), `PLR0913`/`PLR0917` (11 > 5), `PLR0912` (14 > 12), `PLR0915` (56 > 50) | Init aufteilen |
| `src/pacframework/presentation/views/gameplay_view.py` | `trigger_dialog_or_knot` | `C901` (11 > 10) | Ink vs Dialog Box Branching |
| `src/pacframework/presentation/views/gameplay_view.py` | `handle_hotspot_action` | `C901` (11 > 10), `PLR0912` (14 > 12) | Action-Typ Handler aufteilen |
| `src/pacframework/rendering/animation/lpc.py` | `_load_textures` | `C901` (11 > 10) | Textur-Slicing vereinfachen |
| `src/pacframework/rendering/drawables/animated_sprite.py` | `_ensure_entity` | `C901` (11 > 10) | Entity Setup Logik trennen |
| `src/pacframework/rendering/entity_sprite_renderer.py` | `draw_entity` | `C901` (12 > 10), `PLR0912` (14 > 12), `PLR0915` (54 > 50) | Shadow, Debug & Sprite Draw trennen |
| `src/pacframework/testing/validators.py` | `validate_i18n_parity` | `C901` (11 > 10) | Key-Vergleich auslagern |
| `src/pacframework/testing/validators.py` | `validate_ink_knots` | `C901` (11 > 10) | Knot-Suche auslagern |

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [x] **Pyright:** `poetry run python -m pyright src/`
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All complexity rules pass without suppressions/ignores unless explicitly justified.
- [x] Code coverage remains >= 90% total and >= 80% per module (Actual: 92.77% total).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework) - 217 passed in 15.54s
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game) - 5 passed in 2.24s
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
          Total Coverage: 92.77% (Target: > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-063-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Move the task markdown file and zipped logs to `docs/engineering/tasks/archive/`.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
