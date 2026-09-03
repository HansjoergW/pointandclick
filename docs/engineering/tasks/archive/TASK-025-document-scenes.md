---
id: TASK-025
title: Document Scene Layouts and Assets (scenes.md)
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: "Create a specification document `docs/product/design/scenes.md` defining layouts, hotspots, walkboxes, and asset layers for all 3 scenes: Street, Alley, and Tavern Inside. Provide SVG diagrams showing."
tags: [task, feature_implementation, document, scenes]
conversation_id: a517cd6d-d0c2-4374-bf6b-7846c6579ad7
---

# TASK-025: Document Scene Layouts and Assets (scenes.md)

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)
  - Active Guidelines: [general_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/document/general_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a517cd6d-d0c2-4374-bf6b-7846c6579ad7`
  - **Design & Thought Log:** [TASK-025-thoughts.md](../../../scratch/TASK-025-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-025-logs.zip](./TASK-025-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Create a specification document `docs/product/design/scenes.md` defining layouts, hotspots, walkboxes, and asset layers for all 3 scenes: Street, Alley, and Tavern Inside. Provide SVG diagrams showing both layout overview (walkbox + hotspots) and visual background composition references.

### 2. Functional & Technical Acceptance Criteria
- [x] Create [scenes.md](file:///c:/ieu/projects/pointAndClick/docs/product/design/scenes.md) including:
  - Definition of layers (Background vs Foreground overlay vs Sprites) for all 3 scenes.
  - Interactive SVG diagrams embedded directly (no markdown code blocks, no blank lines inside the `<svg>` block) showing:
    1. **Layout Reference:** Coordinates of walkboxes, player start, and hotspot polygons.
    2. **Composition Blueprint:** Visual representation of background elements (chimneys, pipes, tavern counter, fireplace, trash can) as guidance for the artist.
  - Image generator prompts for each of the 3 scenes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Match the exact polygon coordinates from `data/scenes/*.json`.
- **Interface & API Changes:** None.
- **Design Decisions & Patterns:** Use SVG layouts matching the game's actual screen resolution of `640x360` with coordinate mappings ($Y=0$ is at the bottom).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- None

#### Documentation Changes
- [x] **Component: Design Documentation**
  - [NEW] [scenes.md](file:///c:/ieu/projects/pointAndClick/docs/product/design/scenes.md)

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py` (ensure markdown validation and compliance tests pass).

### 2. Compliance Check
- [x] Verify that no blank lines are inside SVG elements and they are not wrapped in markdown code blocks.

### 3. Test & Verification Output
```bash
38 files already formatted
All checks passed!
0 errors, 0 warnings, 0 informations
============================= test session starts =============================
...
tests/compliance/document/test_markdown_svg.py::test_markdown_svg_rules PASSED [ 10%]
...
====================== 46 passed, 116 warnings in 5.08s =======================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest + Coverage
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-024-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
