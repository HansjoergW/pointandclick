# TASK-070: Smooth Scrolling Camera & Multi-Screen Scene Boundaries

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
  - **Design & Thought Log:** [TASK-070-thoughts.md](../../../scratch/TASK-070-thoughts.md)
  - **Execution Logs Archive:** [TASK-070-logs.zip](./TASK-070-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement smooth camera tracking (lerping / damping) that follows the player or a focus target across wide / multi-screen scenes, clamped to scene boundaries so the camera never scrolls beyond the valid world area.

### 2. Functional & Technical Acceptance Criteria
- [ ] Scene JSON definition supports explicit world bounds (or derives them from background dimensions / walkbox extents).
- [ ] Camera follows the player smoothly with configurable tracking speed / damping / deadzone.
- [ ] Camera can be directed to focus on arbitrary world targets (e.g. for cutscenes or points of interest).
- [ ] Camera position is strictly clamped to scene bounds so no empty margins are rendered.
- [ ] Mouse interaction (hotspots, pathfinding destinations) functions seamlessly when camera is scrolled.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Add world boundary properties to scene schema and models.
- **Interface & API Changes:** Introduce a dedicated `CameraController` in `pacframework.core.navigation` or `pacframework.views`.
- **Design Decisions & Patterns:** Decouple camera logic from view rendering; update camera position during scene update loop.
- **ADR Reference:** To be decided during task review.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scene & Navigation**
  - [NEW/MODIFY] [camera_controller.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/camera_controller.py)
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [pac_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/views/pac_gameplay_view.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_camera_controller.py](file:///c:/ieu/projects/pointAndClick/tests/functional/navigation/test_camera_controller.py)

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
- [ ] Zip the conversation log folder to `TASK-070-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
