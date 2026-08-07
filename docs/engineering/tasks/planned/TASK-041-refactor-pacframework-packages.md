# TASK-041: Refactor pacframework package structure

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Active Guidelines: [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `3da7bcbb-0de2-48d3-861d-549513a88f36`
  - **Execution Logs Archive:** [TASK-041-logs.zip](./TASK-041-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Reorganize the internal layout of `src/pacframework/` to separate core logic, rendering logic, and UI/presentation layers. Additionally, update the architecture guidelines and modify the compliance checks to enforce these boundaries.

### 2. Functional & Technical Acceptance Criteria
- [ ] The `src/pacframework/` package is structured into `core/`, `rendering/`, and `presentation/` sub-packages.
- [ ] No module inside `core/` imports anything from `rendering/`, `presentation/`, or the external `arcade` library.
- [ ] All package imports in the `game` application and test files are updated and function correctly.
- [ ] The Mermaid diagrams and directory structures in `docs/product/architecture/` are updated.
- [ ] The compliance tests correctly enforce the new architectural layer boundaries.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Internal structure changes:**
  - Move logical modules (`json`, `narrative`, `navigation`, `scene` (excl. `renderers.py`)) to `src/pacframework/core/`.
  - Move `scene/renderers.py` and `animation` to `src/pacframework/rendering/`.
  - Move `ui` and `audio` to `src/pacframework/presentation/`.
- **Compliance Rules:**
  - `tests/compliance/architecture/test_layers.py` checks that nothing under `pacframework/core` imports `arcade` or anything from `pacframework/rendering` or `pacframework/presentation`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: pacframework**
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/__init__.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/rendering/__init__.py)
  - [NEW] [__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/__init__.py)
  - [MODIFY] Move and update imports of all sub-packages in `src/pacframework/`.
  - [MODIFY] Update imports in `src/game/main.py` and `src/game/views/gameplay_view.py`.

#### Documentation Changes
- [ ] **Component: Documentation**
  - [MODIFY] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)
  - [MODIFY] [tech_stack.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tech_stack.md)
  - [MODIFY] [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)

#### Test Code Changes (New & Modified Tests)
- [ ] **Compliance Tests**
  - [MODIFY] [test_layers.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers.py)
- [ ] **Functional Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (new compliance checks pass).

### 3. Test & Verification Output
```bash
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-041-logs.zip` and place it in the archive directory.
- [ ] Update the status to COMPLETED and commit.
