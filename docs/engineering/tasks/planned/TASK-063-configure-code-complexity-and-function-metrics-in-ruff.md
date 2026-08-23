# TASK-063: Configure Code Complexity and Function Metrics in Ruff

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cc4043e3-ad2c-411f-9a2e-3dbf04d2505d`
  - **Design & Thought Log:** [TASK-063-thoughts.md](../../../scratch/TASK-063-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-063-logs.zip](./TASK-063-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Integrate and enforce static code complexity metrics and structure rules (Cyclomatic Complexity, parameter count limits, max branches, max statements per function) via Ruff and the QA check suite (`run_qa.py`). Identify and refactor overly complex methods/constructors across the codebase to ensure long-term maintainability.

### 2. Functional & Technical Acceptance Criteria
- [ ] `pyproject.toml` enables Ruff complexity and metric lint rule sets (`C901`, `PLR0911`, `PLR0912`, `PLR0913`, `PLR0914`, `PLR0915`).
- [ ] Thresholds for McCabe complexity, maximum arguments, branch counts, and statement limits are defined and documented in `pyproject.toml`.
- [ ] Complex hotspots identified during initial check (e.g. `cutscene_runner._execute_current_step`, `inventory_ui.draw`, `entity_sprite_renderer.draw_entity`, entity `__init__` parameter lists) are refactored into smaller, focused helper methods or parameter objects.
- [ ] The full QA suite (`run_qa.py`) executes cleanly with zero complexity warnings/errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Ruff Configuration (`pyproject.toml`):**
  - Activate `C901` (McCabe complexity) with targeted threshold (e.g. max complexity 10-12).
  - Activate Pylint Refactor rules (`PLR0911` max-returns, `PLR0912` max-branches, `PLR0913` max-args, `PLR0915` max-statements).
- **Refactoring Strategy:**
  - Break long multi-branch functions (e.g. cutscene step execution, draw handlers) into state/handler dictionaries or sub-methods.
  - Group excessive constructor parameters in entities where appropriate using configuration dataclasses/models.
- **Design Decisions & Patterns:**
  - Preserve all existing public APIs and behavioral contracts.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Tooling & Config**
  - [MODIFY] `pyproject.toml`
- [ ] **Component: Framework Refactoring**
  - [MODIFY] `src/pacframework/core/narrative/cutscene_runner.py`
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py`
  - [MODIFY] `src/pacframework/rendering/entity_sprite_renderer.py`
  - [MODIFY] `src/pacframework/core/scene/entities.py`
  - [MODIFY] `src/game/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Compliance & Functional Tests**
  - [MODIFY] `tests/compliance/architecture/test_layers.py`

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [ ] **Pyright:** `poetry run python -m pyright src/`
- [ ] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All complexity rules pass without suppressions/ignores unless explicitly justified.
- [ ] Code coverage remains >= 90% total and >= 80% per module.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-063-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
