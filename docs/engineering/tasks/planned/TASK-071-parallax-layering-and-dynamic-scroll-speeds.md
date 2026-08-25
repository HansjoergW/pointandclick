# TASK-071: Parallax Layering & Dynamic Scroll Speeds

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
  - **Design & Thought Log:** [TASK-071-thoughts.md](../../../scratch/TASK-071-thoughts.md)
  - **Execution Logs Archive:** [TASK-071-logs.zip](./TASK-071-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Add support for multi-layer backgrounds, midgrounds, and foregrounds with configurable parallax scroll speeds (e.g. 0.5 for distant background, 1.0 for gameplay layer, 1.2 for foreground elements) and support for moving/animated objects bound to specific parallax layers.

### 2. Functional & Technical Acceptance Criteria
- [ ] Scene JSON schema extended to define arbitrary background/foreground layers with distinct parallax factors (`scroll_factor_x`, `scroll_factor_y`).
- [ ] Layer rendering accounts for camera offset scaled by the layer's parallax factor.
- [ ] Entities/drawables can optionally be associated with parallax layers.
- [ ] Rendering order maintains strict depth ordering (Background layers -> Gameplay entities / Player -> Foreground layers -> UI).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Update `data/schemas/scene.schema.json` and Pydantic models in `src/pacframework/core/json/models.py` to support `layers` with parallax config.
- **Interface & API Changes:** `StaticImageRenderer` and `SceneSection` updated to handle parallax-offset rendering.
- **Design Decisions & Patterns:** Parallax layers offset by `(cam_x * factor, cam_y * factor)`.
- **ADR Reference:** To be decided during task review.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Rendering & Scene**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/json/models.py)
  - [MODIFY] [static_image_renderer.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/static_image_renderer.py)
  - [MODIFY] [scene_section.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_section.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] [test_parallax_layering.py](file:///c:/ieu/projects/pointAndClick/tests/functional/rendering/test_parallax_layering.py)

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
- [ ] Zip the conversation log folder to `TASK-071-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
