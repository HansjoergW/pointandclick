---
id: TASK-248
title: Integrate LPC Sprite Creator into PacDesigner UI and Settings
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-248: Integrate LpcSpriteCreatorDialog into PacDesigner Tools menu, toolbar, Inspector Create Sprite button for animated drawables, and persistent settings."
tags: [task, feature_implementation, pacdesigner, lpc, sprite-creator, inspector]
---

# TASK-248: Integrate LPC Sprite Creator into PacDesigner UI and Settings

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [DSN-LPC-SPRITE-CREATOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) (`F-DSN-LPC-SPRITE-CREATOR-001`)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `d4a829fb-a5f4-42b0-88d7-b605e5ce7566`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`

---

## I. WHAT (Definition & Scope)

### 1. Goal
Integrate the `LpcSpriteCreatorDialog` into PacDesigner's main window (`Tools -> LPC Sprite Creator...` and optional toolbar action), add a `Create Sprite` button next to the Open/Browse button in the Inspector for animated drawables, and persist the configurable LPC spritesheet resources directory in PacDesigner's saved configuration.

### 2. Functional & Technical Acceptance Criteria
- [ ] `Tools -> LPC Sprite Creator...` (and toolbar button) opens `LpcSpriteCreatorDialog` defaulting to `<project>/assets/sprites/`.
- [ ] The Inspector for animated drawables displays a `Create Sprite` button next to Open/Browse; exporting from it automatically assigns the exported `<id>.yaml` to the active entity.
- [ ] The LPC spritesheet resources directory is configurable and persisted in PacDesigner's saved configuration (defaulting to `localtools/lpc-spritesheets/`).
- [ ] An automated PySide6 E2E test under `tests/functional/e2e/pacdesigner/` verifies opening the LPC Sprite Creator from PacDesigner, selecting layers, and exporting/assigning a sprite.

