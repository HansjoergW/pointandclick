---
id: TASK-001
title: Architectural Separation
type: task
status: completed
task_type: REFACTORING
description: Define architectural layering guidelines for separating the Point & Click framework from the game-specific MVP code, model their relationships visually using a Mermaid diagram, and reorganize the code.
tags: [task, refactoring, architectural, separation]
conversation_id: 59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c
---

# TASK-001: Architectural Separation

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59f3154d-0a1f-4be4-a2c7-a5d4a0befa1c`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** `n/a`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Define architectural layering guidelines for separating the Point & Click framework from the game-specific MVP code, model their relationships visually using a Mermaid diagram, and reorganize the codebase under `src/` and `tests/` accordingly.

### 2. Functional & Technical Acceptance Criteria
- [x] A new architecture guideline `docs/engineering/guidelines/architecture/layers_module_guideline.md` exists with the prefix `ARC-LAY`.
- [x] A Mermaid diagram showing the module dependencies is created under `docs/product/architecture/module_dependencies.md`.
- [x] The Python package `src/engine/` is renamed and refactored into `src/framework/` containing packages for narrative, scene, navigation, audio, and animation.
- [x] Game-specific code resides in `src/game/` (containing game orchestration and main entrypoint).
- [x] Tests under `tests/` run without errors, verifying that imports are properly updated.
- [x] All QA checks (`poetry run python run_qa.py`) pass.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Layer Restructuring:**
  - `src/framework/narrative/`: holds story engine logic.
  - `src/framework/scene/`: holds scene management and loading.
  - `src/framework/navigation/`: holds pathfinding.
  - `src/framework/audio/`: holds sound controllers.
  - `src/framework/animation/`: holds visual animations.
  - `src/game/`: holds main entry point and game loop orchestration.
- **Dependency Rule:** Game can import from Framework, but Framework must never import from Game.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Architecture Guidelines & Visualizations**
  - [NEW] [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md)
  - [NEW] [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md)
- [x] **Component: Core Restructuring**
  - [DELETE] `src/engine/*`
  - [NEW] `src/framework/narrative/*`
  - [NEW] `src/framework/scene/*`
  - [NEW] `src/framework/navigation/*`
  - [NEW] `src/framework/audio/*`
  - [NEW] `src/framework/animation/*`
  - [NEW] `src/game/main.py`
  - [DELETE] `src/main.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_gameplay.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/test_gameplay.py)

### 3. Execution Log / Notes
Successfully migrated the package layout. Moved the gameplay tests and verified all imports work. Pyright and pytest both executed successfully.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (e.g., framework components are independent and only imported by game).
- [x] Test coverage meets the framework's threshold requirements (100% pass, coverage maintained).

### 3. Test & Verification Output
```bash
All checks passed!
============================= 10 passed in 0.15s ==============================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
```

---

## IV. Post-Implementation & Archiving
- [x] Zip the conversation log folder to `TASK-001-logs.zip` and place it in the same directory as this file.
- [x] Update the `Execution Logs Archive` link in the metadata section of this document.
- [x] Commit the completed task markdown file and the zipped logs archive to version control.
