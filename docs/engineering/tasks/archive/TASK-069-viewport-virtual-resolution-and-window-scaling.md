---
id: TASK-069
title: Viewport, Virtual Resolution, Window Scaling & Fullscreen
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Implement a configurable virtual base resolution (default: 1280x720) with clean separation between world camera and GUI camera. The engine must support proper aspect ratio preservation (letterboxing/p."
tags: [task, feature_implementation, viewport, virtual, resolution, window]
conversation_id: a3ade4c1-1a4d-490c-be25-d031022307e2
---

# TASK-069: Viewport, Virtual Resolution, Window Scaling & Fullscreen

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Branch Strategy:** Shared feature branch for viewport/scrolling/parallax roadmap (`feat/viewport-scrolling-camera`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a3ade4c1-1a4d-490c-be25-d031022307e2`
  - **Design & Thought Log:** [TASK-069-thoughts.md](../../../scratch/TASK-069-thoughts.md)
  - **Execution Logs Archive:** [TASK-069-logs.zip](./TASK-069-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a configurable virtual base resolution (default: 1280x720) with clean separation between world camera and GUI camera. The engine must support proper aspect ratio preservation (letterboxing/pillarboxing on non-16:9 displays), fullscreen toggling (F11 key and programmatic API), pixel-art friendly texture filtering (Nearest Neighbor), and bidirectional coordinate transformations (screen-to-world and screen-to-gui unprojecting) so mouse interactions remain accurate regardless of window size.

### 2. Functional & Technical Acceptance Criteria
- [x] **Resolution Separation in Config:** `PACGameConfig` distinguishes between `virtual_width`/`virtual_height` (fixed game coordinate space, default 1280x720) and `window_width`/`window_height` (initial physical window size) plus a `fullscreen` boolean.
- [x] **Dual Camera Setup:**
  - `world_camera`: Renders game world, backgrounds, entities, and walkboxes in virtual world coordinates.
  - `gui_camera`: Renders HUD, inventory bar, dialog boxes, and menu UI scaled to virtual resolution bounds.
- [x] **Aspect Ratio Preservation (Letterboxing / Pillarboxing):**
  - When the physical window is resized or in fullscreen, the 16:9 virtual canvas is scaled uniformly and centered in the window with black margins.
- [x] **Pixel Texture Filtering:**
  - Configurable texture filtering mode (defaulting to Nearest-Neighbor / pixel-art crispness to avoid blurry upscaling on high-DPI / 4K displays).
- [x] **Fullscreen Toggling:**
  - Fullscreen mode can be toggled via `F11` key and via `set_fullscreen(bool)` API on the game view/window.
- [x] **Mouse Coordinate Mapping (Unproject Pipeline):**
  - All mouse events (`on_mouse_press`, `on_mouse_motion`, `on_mouse_release`) correctly translate physical screen pixels `(x, y)` to virtual world coordinates `(world_x, world_y)` for entity/hotspot picking and walk destinations, and to `(gui_x, gui_y)` for UI interactions.
- [x] **Headless Testability:**
  - Viewport calculation and coordinate transformation logic are pure/decoupled functions, fully testable in headless unit tests without an active OpenGL window context.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `PACGameConfig`: Add `virtual_width: int = 1280`, `virtual_height: int = 720`, `pixel_perfect_filter: bool = True`, `fullscreen: bool = False`. Retain `screen_width`/`screen_height` as fallback/window dimensions for backwards compatibility.
- **Interface & API Changes:**
  - `PACGameplayView`:
    - `screen_to_world(screen_x: float, screen_y: float) -> tuple[float, float]`
    - `screen_to_gui(screen_x: float, screen_y: float) -> tuple[float, float]`
    - `on_resize(width: int, height: int) -> None`
    - `toggle_fullscreen() -> None`
  - Introduce `ViewportManager` under `src/pacframework/presentation/viewport.py` to compute letterbox viewports and coordinate transformations independently of OpenGL context.
- **Design Decisions & Patterns:**
  - Use Arcade 3.x Camera APIs (`arcade.camera.Camera2D`) when running in a live window, falling back to pure mathematical projection in headless test mode.
  - Ensure all existing UI protocols (Dialog, Inventory, Menu) receive unprojected GUI coordinates.
- **ADR Reference:** None required (aligns with standard 2D multi-camera viewport pattern).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Work Packages

#### 📦 Work Package 1: Config & Pure Viewport Math (`ViewportManager`)
- [x] **Data Model & Config:** Extend `PACGameConfig` in [config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/config.py) with `virtual_width`, `virtual_height`, `pixel_perfect_filter`, `fullscreen`.
- [x] **Viewport Manager:** Create [viewport.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/viewport.py) with pure mathematical calculations:
  - `compute_letterbox_viewport(window_width, window_height, virtual_width, virtual_height) -> ViewportRect`
  - `screen_to_virtual(screen_x, screen_y, viewport, virtual_width, virtual_height) -> tuple[float, float]`
  - `virtual_to_screen(virt_x, virt_y, viewport, virtual_width, virtual_height) -> tuple[float, float]`
- [x] **Unit Tests:** Implement comprehensive headless tests in [test_viewport.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_viewport.py) covering 16:9, 21:9 Ultrawide, 4:3 Letterbox, 4K upscaling, and boundary clipping.

#### 📦 Work Package 2: Dual Camera Setup in `PACGameplayView`
- [x] **Camera Setup:** Initialize `world_camera` and `gui_camera` in [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py) when running in active window context.
- [x] **Render Separation:** Ensure scene rendering binds `world_camera`, and UI rendering (Dialog, Inventory, Menu) binds `gui_camera`.
- [x] **Tests:** Add tests in [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/views/test_pac_gameplay_view.py) verifying camera creation and graceful headless fallback.

#### 📦 Work Package 3: Mouse Coordinate Unprojection Pipeline
- [x] **View API:** Implement `screen_to_world(x, y)` and `screen_to_gui(x, y)` methods in [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py).
- [x] **Event Routing:** Update `on_mouse_press`, `on_mouse_motion`, `on_mouse_release` to unproject screen coordinates before forwarding to scene hotspots, pathfinding, or UI overlays.
- [x] **Tests:** Unit tests verifying that mouse interactions hit the correct virtual targets even when letterboxed or scaled.

#### 📦 Work Package 4: Window Resizing, Fullscreen & Controls
- [x] **Resize Handling:** Implement `on_resize(width, height)` in [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py) to dynamically recalculate viewports and update camera bounds.
- [x] **Fullscreen Controls:** Implement `toggle_fullscreen()` and `on_key_press` (handling `arcade.key.F11`).
- [x] **Tests:** Verify resize and fullscreen toggling behavior under simulated window dimensions.

#### 📦 Work Package 5: QA Gate, Regression Verification & Documentation
- [x] Execute full QA suite: `poetry run python run_qa.py` (Formatting, Linting, Pyright, 100% Tests Pass, Coverage >= 90%).
- [x] Verify game execution via `poetry run python src/game/main.py`.
- [x] Complete Section III (QA) and Section IV (Archiving).

### 3. Execution Log / Notes
- Set `zoom = self.viewport_rect.scale` on `arcade.camera.Camera2D` instances so that rendered scenes fill the scaled letterbox viewport correctly when running in fullscreen/4K.
- Forwarded `on_resize` in `GameWindow` in `src/game/main.py` directly to `current_view.on_resize(width, height)`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/ -v`
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — QA Check
========================================================================

========================================================================
  Ruff Format Check
========================================================================
  -> Ruff Format Check: PASSED

========================================================================
  Ruff Lint Check
========================================================================
  -> Ruff Lint Check: PASSED

========================================================================
  Pyright Type Check
========================================================================
  -> Pyright Type Check: PASSED

========================================================================
  Pytest Execution
========================================================================
  -> Pytest Execution: PASSED (182 passed, 120 warnings in 15.36s)

========================================================================
  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  Total Coverage: 92.07% (Target: > 90%)
  [PASS] All modules meet or exceed 80% coverage.

  -> Coverage Thresholds (Per-Module >= 80%, Total > 90%): PASSED

========================================================================
  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  [PASS] Branch 'feat/viewport-scrolling-camera' satisfies safety rules.

  -> Branch Safety Check: PASSED

========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-069-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
