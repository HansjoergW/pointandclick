# TASK-072: Camera Effects, Dynamic Zooming & Narrative Control

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [REQ-072-camera-effects-and-zooming.md](../../product/requirements/REQ-072-camera-effects-and-zooming.md)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/viewport_and_cameras.md](../../product/architecture/viewport_and_cameras.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `fdc504af-1142-4d4d-8b5a-f36e2606b04f`
  - **Execution Logs Archive:** [TASK-072-logs.zip](./TASK-072-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement smooth camera zooming and focus target capabilities in `CameraController`. Enable declarative zoom control via `CutsceneRunner` steps and dynamic script control via `InkRunner` events. Ensure coordinate transformations (`screen_to_world`) and world clamping dynamically adjust to current zoom levels while keeping GUI elements screen-locked.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (CameraController Zoom Interpolation):** `CameraController` supports `set_zoom()`, `zoom_to(target_zoom, duration)` and frame-rate-independent smoothing in `update(dt)`.
- [ ] **AC-2 (Zoom-Aware Clamping & View Offset):** `CameraController._clamp_position()` clamps camera center using dynamic visible width/height:
  $$\text{visible\_width} = \frac{\text{viewport\_width}}{\text{zoom}}, \quad \text{visible\_height} = \frac{\text{viewport\_height}}{\text{zoom}}$$
- [ ] **AC-3 (Zoom-Aware Screen-To-World):** `PACGameplayView.screen_to_world` projects unprojected GUI coordinates using the current zoom scale:
  $$\text{world\_x} = \text{cam\_x} + \frac{\text{gui\_x} - \text{virtual\_width}/2}{\text{zoom}}$$
  $$\text{world\_y} = \text{cam\_y} + \frac{\text{gui\_y} - \text{virtual\_height}/2}{\text{zoom}}$$
- [ ] **AC-4 (Cutscene Step Models & Runner):**
  - Models added to `src/pacframework/core/json/models.py` and `data/schemas/scene.schema.json`:
    - `CutsceneStepCameraZoom`: `zoom: float`, `duration: float = 1.0`, `target_entity_id: str | None = None`
    - `CutsceneStepCameraReset`: `duration: float = 0.8`
  - `CutsceneRunner` executes zoom steps, switching target / lerping zoom.
- [ ] **AC-5 (Ink Story Events):** `PACGameplayView.trigger_dialog_or_knot` parses `CAMERA_ZOOM` and `CAMERA_RESET` events and applies them to the camera.
- [ ] **AC-6 (Quality Gate):** Verification with unit tests and `run_qa.py` (all tests pass, >= 90% total coverage).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **CameraController Extensions:**
  - Attributes: `self._zoom: float = 1.0`, `self._target_zoom: float = 1.0`, `self._zoom_duration: float = 0.0`, `self._zoom_elapsed: float = 0.0`, `self._zoom_start: float = 1.0`.
  - Method `zoom_to(target_zoom: float, duration: float = 0.0) -> None`.
  - Method `reset_zoom(duration: float = 0.0) -> None`.
  - Method `get_zoom() -> float`.
- **PACGameplayView Integration:**
  - `on_update`: sync `world_camera.zoom = viewport_rect.scale * camera_controller.get_zoom()`.
  - `screen_to_world`: adjust for `camera_controller.get_zoom()`.
- **Cutscene & Narrative Integration:**
  - Pydantic models `CutsceneStepCameraZoom` and `CutsceneStepCameraReset` in `models.py`.
  - `CutsceneRunner` delegates camera commands to a `camera_controller` reference or callback protocol.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation & Camera**
  - [MODIFY] [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/camera_controller.py)
  - [MODIFY] [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py)
- [ ] **Component: Narrative & Cutscenes**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [scene.schema.json](file:///c:/ieu/projects/pointAndClick/data/schemas/scene.schema.json)
  - [MODIFY] [cutscene_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/cutscene_runner.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Functional Tests**
  - [NEW] [test_camera_zoom_effects.py](file:///c:/ieu/projects/pointAndClick/tests/functional/presentation/test_camera_zoom_effects.py)
  - [MODIFY] [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/test_camera_controller.py)

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/ -v`
- [ ] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (>= 90% total, >= 80% per module).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-072-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
