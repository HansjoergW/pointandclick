---
id: TASK-075
title: Streamline GameWindow & Encapsulate High-DPI Viewport Logic in Framework
type: task
status: completed
task_type: REFACTORING
description: "Simplify and streamline `src/game/main.py` (`GameWindow`) so that it contains 0% legacy viewport boilerplate and perfectly matches the minimal reference implementation defined in `docs/product/archite."
tags: [task, refactoring, streamline, game, main]
conversation_id: b40571c3-2939-4373-affe-e89214a06b9c
---

# TASK-075: Streamline GameWindow & Encapsulate High-DPI Viewport Logic in Framework

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [ADR-005: Layer-First Package Taxonomy & Multi-View Architecture](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-005-package-taxonomy-and-multi-view.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b40571c3-2939-4373-affe-e89214a06b9c`
  - **Design & Thought Log:** [TASK-075-thoughts.md](../../../scratch/TASK-075-thoughts.md)
  - **Execution Logs Archive:** [TASK-075-logs.zip](./TASK-075-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Simplify and streamline `src/game/main.py` (`GameWindow`) so that it contains 0% legacy viewport boilerplate and perfectly matches the minimal reference implementation defined in `docs/product/architecture/subsystems/engine_config_and_assets.md`. Encapsulate any high-DPI framebuffer and default camera viewport adjustments internally inside `PACGameplayView`.

### 2. Functional & Technical Acceptance Criteria
- [x] `GameWindow` in `src/game/main.py` contains only:
  - `__init__`: JSON config loading and `super().__init__(...)` with window dimensions/title/fullscreen from `PACGameConfig`.
  - `setup()`: `self.show_view(self.gameplay_view)` followed by `self.gameplay_view.setup()`.
- [x] Remove redundant manual `update_camera_viewport()` and manual `on_resize()` forwarding from `GameWindow`.
- [x] `PACGameplayView.setup()` gracefully defaults to `self.config.starting_scene` when called without arguments.
- [x] Ensure `PACGameplayView._setup_cameras()` / `on_resize()` properly sets up cameras regardless of DPI scaling.
- [x] Unit tests for `GameWindow` and `main.py` updated and passing cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Game Application Layer (`src/game/main.py`):**
  - Pure bootstrap orchestrator without internal OpenGL/framebuffer mechanics.
- **Presentation Layer (`src/pacframework/presentation/views/gameplay_view.py`):**
  - Handles window resize and viewport camera updates self-contained.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Game Application Entry (`src/game/main.py`)**
  - [MODIFY] [main.py](file:///c:/ieu/projects/pointAndClick/src/game/main.py)

#### Test Code Changes
- [x] **Unit Tests**
  - [MODIFY] [test_main.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/game/test_main.py)

### 3. Execution Log / Notes
- Streamlined `GameWindow` in `src/game/main.py` to remove `update_camera_viewport()` and redundant `on_resize()` forwarding.
- `GameWindow` now purely loads JSON config, sets window parameters, and displays the setup `PACGameplayView`.
- Verified against all 210 unit and compliance tests with 92.49% coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/ -v --tb=short` -> 210 passed
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/ -v` -> 17 passed
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py` -> All checks passed

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets framework threshold (> 90% total: 92.49%, >= 80% per module).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (210 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 92.49% > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-075-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-075-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
