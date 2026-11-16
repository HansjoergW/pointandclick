---
id: TASK-255
title: Canvas 3-Pane Viewport Clipping, Parallax Rendering and Scrollbars
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-255: Implement GamePane viewport clipping (from game_config.json), parallax layer rendering, independent parallax scrollbars, and unclipped GuidePane/EditorPane."
tags: [task, feature_implementation, pacdesigner, canvas, parallax, viewport]
---

# TASK-255: Canvas 3-Pane Viewport Clipping, Parallax Rendering and Scrollbars

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-016`)
  - Spec Session: [SPEC-SESSION-015](file:///c:/ieu/projects/pointAndClick/docs/engineering/specs/active/SPEC-SESSION-015-parallax-scenes-and-layers.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `101a4566-8c42-4951-93ef-b5d8e96f6b2f`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: `None`
    - Implementation Logs: `None`
    - Retrospective Logs: `None`

---

## Section I: WHAT (Requirements & Frozen Design)

### 1. Goal
Implement Level 1 parallax canvas rendering and viewport scrubbing in `pacdesigner`:
- Clip `GamePane` rendering to the active camera viewport frame resolved from `game_config.json` (`window.width` × `window.height`, fallback `1280×720`).
- Render `scenery.layers` in `GamePane` sorted by `z_index` (with `background` at the back and `foreground` at the front) shifted by `camera_x`/`camera_y` and `scroll_factor_x/y`.
- Add horizontal/vertical parallax scrollbars (shown only when `world_bounds > viewport`) to scrub virtual `camera_x`/`camera_y` independently of canvas pan/zoom.
- Keep `GuidePane` and `EditorPane` unclipped across the full `world_bounds` and beyond when zoomed out.

### 2. Acceptance Criteria
- [ ] *To be elaborated before implementation.*

### 3. Design-Freeze & Work Packages
- *To be elaborated before implementation.*

---

## Section II: HOW (Execution Log)

---

## Section III: QA (Verification & Quality Gate)
