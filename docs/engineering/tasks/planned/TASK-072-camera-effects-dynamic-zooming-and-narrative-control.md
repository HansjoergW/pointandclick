# TASK-072: Camera Effects, Dynamic Zooming & Narrative Control

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/](file:///c:/ieu/projects/pointAndClick/docs/product/requirements/)
  - Bug Report: 
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a3ade4c1-1a4d-490c-be25-d031022307e2`
  - **Design & Thought Log:** [TASK-072-thoughts.md](../../../scratch/TASK-072-thoughts.md)
  - **Execution Logs Archive:** [TASK-072-logs.zip](./TASK-072-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement smooth camera zooming capabilities (close-ups, wide shots, zoom transitions) in the camera controller and expose narrative / script control (via CutsceneRunner / Ink external functions) to trigger cinematic zooms during dialogue and cutscenes.

### 2. Functional & Technical Acceptance Criteria
- [ ] CameraController supports smooth target zoom level transitions (interpolated over duration).
- [ ] Zooming properly anchors to a focus target (player, hotspot, or arbitrary world coordinates).
- [ ] CutsceneRunner and Ink scripting can invoke zoom commands (e.g. `camera_zoom(zoom_level, duration, target_entity)`).
- [ ] Screen-to-world coordinate transformations accurately reflect current camera zoom levels.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Cutscene action definitions updated for camera zoom commands.
- **Interface & API Changes:** `CameraController.set_zoom()` / `zoom_to()`, `CutsceneRunner` action handlers.
- **Design Decisions & Patterns:** Camera zoom operates on `arcade.camera.Camera2D.zoom` smoothly over delta time.
- **ADR Reference:** To be decided during task review.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Camera & Narrative**
  - [MODIFY] [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/camera_controller.py)
  - [MODIFY] [cutscene_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/cutscene_runner.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_camera_zoom_effects.py](file:///c:/ieu/projects/pointAndClick/tests/functional/narrative/test_camera_zoom_effects.py)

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
