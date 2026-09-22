---
id: TASK-070
title: Smooth Scrolling Camera & Multi-Screen Scene Boundaries
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Implement smooth camera tracking (lerping / damping) that follows the player or a focus target across wide / multi-screen scenes, clamped to scene boundaries so the camera never scrolls beyond the val.
tags: [task, feature_implementation, smooth, scrolling, camera, multi]
conversation_id: 2e66bbcd-5e8a-436e-86b0-99e1e905e175
---

# TASK-070: Smooth Scrolling Camera & Multi-Screen Scene Boundaries

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `2e66bbcd-5e8a-436e-86b0-99e1e905e175`
  - **Design & Thought Log:** [TASK-070-thoughts.md](../../../scratch/TASK-070-thoughts.md)
  - **Execution Logs Archive:** [TASK-070-logs.zip](./TASK-070-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement smooth camera tracking (lerping / damping) that follows the player or a focus target across wide / multi-screen scenes, clamped to scene boundaries so the camera never scrolls beyond the valid world area.

### 2. Functional & Technical Acceptance Criteria
- [x] **World Boundaries in Scene Definition:**
  - `data/schemas/scene.schema.json` and `SceneModel` support optional `world_bounds` (`width`, `height`).
  - Fallback logic: If `world_bounds` is not specified, it automatically resolves to background texture dimensions or defaults to virtual design resolution (`virtual_width`, `virtual_height`).
- [x] **CameraController & Smooth Tracking:**
  - Dedicated `CameraController` in `pacframework.presentation.camera_controller` with configurable `damping` / `lerp_speed` and optional horizontal/vertical `deadzone`.
  - Supports tracking a target entity (e.g. player) or focusing an arbitrary static coordinate `(x, y)` (for cutscenes / points of interest).
  - Provides `snap_to(x, y)` to immediately reposition without lerping (e.g. on scene entry).
  - Optional pixel-snapping / integer rounding of camera coordinates to prevent subpixel texture jitter.
- [x] **Boundary Clamping:**
  - Camera center `(cam_x, cam_y)` is strictly clamped so the viewport `[cam_x - vw/2, cam_x + vw/2]` and `[cam_y - vh/2, cam_y + vh/2]` stays within `[0, 0, world_width, world_height]`.
  - If `world_width < virtual_width` or `world_height < virtual_height`, the camera remains centered on that axis.
- [x] **Rendering Multi-Screen Backgrounds & Foregrounds:**
  - `SceneSection.draw_background` and `SceneSection.draw_foreground` render textures matching their actual world dimensions (`world_width`, `world_height`) instead of hardcoding `screen_width/height`.
- [x] **Coordinate Transformations & Mouse Interaction:**
  - `PACGameplayView.screen_to_world` transforms physical screen mouse coordinates into virtual design coordinates and adds the camera world offset, ensuring hotspots and pathfinding destinations remain perfectly accurate during camera scrolling.
  - GUI interactions (dialogues, inventory, top menu) remain locked in GUI viewport coordinates (`screen_to_gui`).
- [x] **Scene Transition Alignment & Demo Scene:**
  - `PACGameplayView.change_scene` updates camera world bounds and snaps the camera immediately onto the new player spawn location.
  - **Demo Scene `room_wide_street` (3840x720 / 3 Screens):**
    - Create demo background image (3840x720) with distinguishable landmarks across 3 screen widths.
    - Create `assets/data/scenes/room_wide_street.json` with `world_bounds: { width: 3840, height: 720 }`, continuous walkbox across full width, and return exit to `room_street`.
    - Extend `room_street.json` with a right exit `exit_to_wide_street` (connected to walkbox) leading to `room_wide_street`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Update `data/schemas/scene.schema.json` with optional `world_bounds: { width: integer, height: integer }` in `scenery`.
  - Update `SceneryModel` in `src/pacframework/core/json/models.py` to parse `world_bounds: WorldBoundsModel | None = None`.
  - Extend `SceneManager` / `SceneModel` helper property `world_bounds` returning `(width, height)`.
- **Interface & API Changes:**
  - Create `src/pacframework/presentation/camera_controller.py`:
    - `CameraController(viewport_width: float, viewport_height: float, world_width: float, world_height: float, lerp_speed: float = 5.0, deadzone_width: float = 0.0, deadzone_height: float = 0.0, pixel_snap: bool = True)`
    - Methods: `set_bounds(world_width: float, world_height: float)`, `set_target(target: Any | tuple[float, float])`, `snap_to(x: float, y: float)`, `update(dt: float)`, `get_position() -> tuple[float, float]`, `get_view_offset() -> tuple[float, float]`.
- **View Integration:**
  - `PACGameplayView` instantiates `CameraController` and updates `self.world_camera.position` in `on_update(dt)`.
  - `PACGameplayView.screen_to_world` unprojects via `ViewportManager` and offsets by camera position relative to `virtual_width/2, virtual_height/2`.
  - `SceneSection` draws background/foreground layers with width/height sourced from `scene.world_bounds` or texture size.
- **Design Decisions & Patterns:**
  - Decouple camera logic into a dedicated presentation controller without direct OpenGL/Arcade window dependencies for headless testability.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Work Packages & Implementation Checklist

#### WP 1: Data Model & Schema (World Bounds)
*Goal*: Provide static data basis for variable scene widths and heights.
- [x] **1.1 Schema Update:** Extend [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json) with optional object `world_bounds` (`width: integer, min 1`, `height: integer, min 1`) in `scenery`.
- [x] **1.2 Python Models:** Define `WorldBoundsModel` in [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py) and integrate into `SceneryModel`.
- [x] **1.3 Helper Properties:** Extend `SceneModel` / `SceneManager` with helper to determine effective world bounds (fallback: texture dimensions or virtual design resolution).
- [x] **1.4 Unit Tests:** Deserialization and schema validation tests for scenes with and without `world_bounds`.

#### WP 2: Core CameraController (Logic & Unit Tests)
*Goal*: Pure, decoupled camera mathematics (damping/lerp, deadzone, bounds clamping, pixel snapping, target/coord tracking) without Arcade window dependency.
- [x] **2.1 CameraController Implementation:** Create [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py) with:
  - Configurable damping/lerp speed, deadzone box, and pixel snapping.
  - Tracking of target entities (`x, y`) or static target points.
  - `snap_to(x, y)` for immediate positioning without damping.
  - Strict clamping to defined world bounds.
- [x] **2.2 Presentation Exports:** Export `CameraController` in [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/__init__.py).
- [x] **2.3 Dedicated Unit Tests:** Implement [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_controller.py) with full test coverage (lerp, snap, clamping, deadzone, edge cases like world < viewport).

#### WP 3: Scene Rendering & Gameplay Integration
*Goal*: Connect `CameraController` with Arcade `Camera2D`, `SceneSection` texture rendering, and coordinate transformations.
- [x] **3.1 Multi-Screen Scenery Rendering:** Adapt [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py) so `draw_background` and `draw_foreground` render textures at their actual world size.
- [x] **3.2 CameraController Integration in View:** Update [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py):
  - Instantiate `CameraController` and update in `on_update(dt)`.
  - Synchronize `self.world_camera.position`.
  - Extend `change_scene()` with `camera_controller.set_bounds(...)` and `camera_controller.snap_to(spawn_x, spawn_y)`.
- [x] **3.3 Coordinate Transformation:** Correct `screen_to_world` in `PACGameplayView` (viewport unprojecting + camera offset).
- [x] **3.4 Integration Tests:** Adapt and extend [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/views/test_pac_gameplay_view.py) and [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_section.py).
- [x] **3.5 Demo Scene & Asset Integration:**
  - Create demo background `assets/backgrounds/wide_street_bg.png` (3840x720).
  - Create `assets/data/scenes/room_wide_street.json` (3840x720, walkbox, entrances & exits).
  - Extend `room_street.json` with right exit (`exit_to_wide_street` -> `room_wide_street`).

#### WP 4: QA, Verification & Documentation
*Goal*: Complete quality assurance and synchronization of architecture documentation.
- [x] **4.1 QA Suite:** Run full QA suite (`poetry run python run_qa.py`) ensuring formatting, linting, type safety, and coverage >= 90%.
- [x] **4.2 Architecture Documentation:** Update [viewport_and_cameras.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/viewport_and_cameras.md) (CameraController, world bounds clamping, scrolling, and coordinate transformations).

### 3. Files Changed Summary

#### Source Code & Data
- [x] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
- [x] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
- [x] [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py)
- [x] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/__init__.py)
- [x] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)
- [x] [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py)
- [x] [room_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_street.json)
- [x] [room_wide_street.json](file:///c:/ieu/projects/pointAndClick/assets/data/scenes/room_wide_street.json)
- [x] `assets/backgrounds/wide_street_bg.png`

#### Test Code
- [x] [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_controller.py)
- [x] [test_pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/views/test_pac_gameplay_view.py)
- [x] [test_scene_section.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/scene/test_scene_section.py)
- [x] [test_models.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/json/test_models.py)

#### Documentation
- [x] [viewport_and_cameras.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/viewport_and_cameras.md)

### 4. Execution Log / Notes
- Implemented `WorldBoundsModel` and integrated into `SceneryModel` and JSON schema.
- Built decoupled `CameraController` in `pacframework.presentation` supporting exponential smoothing, deadzones, boundary clamping, and pixel snapping.
- Connected `CameraController` into `PACGameplayView.on_update` and synced `world_camera.position`.
- Fixed `screen_to_world` mouse coordinate unprojection with camera scroll offset.
- Added 3-screen demo scene `room_wide_street` (3840x720) and connected with transition exits in `room_street`.
- Updated architecture specification in `viewport_and_cameras.md`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/ -v`
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - QA Check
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
  Command: pytest tests/ -v --tb=short
  194 passed, 120 warnings in 17.77s
  -> Pytest Execution: PASSED

========================================================================
  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  Total Coverage: 92.23% (Target: > 90%)
  [PASS] All modules meet or exceed 80% coverage.
  -> Coverage Thresholds (Per-Module >= 80%, Total > 90%): PASSED

========================================================================
  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  [PASS] Branch 'feat/task-070-smooth-scrolling-camera' satisfies safety rules.
  -> Branch Safety Check: PASSED

========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
  [PASS]  Branch Safety Check
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-070-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
