---
id: TASK-214
title: Support Embedded Hotspot Definitions on Scenery Drawings
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Allow optional embedded hotspot/interaction configurations directly on DrawingBaseModel, keeping backwards compatibility with standalone hotspots."
tags: [task, feature, designer, scene, hotspot, drawing]
---

# TASK-214: Support Embedded Hotspot Definitions on Scenery Drawings

## metadata
- **Status:** PLANNED  
- **Task Type:** FEATURE_IMPLEMENTATION  
- **Active Guidelines:**
  - docs/engineering/guidelines/architecture/architecture_design_guideline.md
  - docs/engineering/guidelines/code/python_code_style_guideline.md
  - docs/engineering/guidelines/data/scene_schema_guideline.md

- **Preparation Conversation ID:** `d7e79dfe-5f58-4d67-ba17-f321ca53912b`  
- **Implementation Conversation ID:** None  
- **Retrospective Conversation ID:** None  

---

## SECTION I: WHAT (Design & Requirements)

### 1. Goal & Context
Currently, interactive characters or moving scenery drawings (such as old_man in room_street.yaml) require two separate definitions in the scene file:
1. Under `scenery.drawings`: An `animated_sprite` (or `static_image` / `moving_image`) defining visual asset, animations, movement path, collision, etc.
2. Under `hotspots`: A separate `HotspotModel` entry referencing `target_entity_id: <drawing_id>`.

This separation causes duplication, potential ID collisions in tooling, and requires managing interactions separately from the entity. The goal of this task is to allow optional embedded hotspot/interaction configurations directly on `DrawingBaseModel` (e.g. `hotspot: { name: ..., walk_to: ..., actions: ... }`), while keeping full backwards compatibility with standalone hotspots.

### 2. High-Level Scope
- Extend `DrawingBaseModel` and JSON schema `data/schemas/scene.schema.json` to accept an optional embedded hotspot property (`HotspotConfigModel` / `HotspotModel`).
- Update the framework `SceneManager` / `HotspotManager` to register embedded hotspots during scene initialization with dynamic bounding-box binding.
- Update `pacdesigner` `SceneProjectionBuilder`, `SceneTreeModel`, and `DrawingInspector` to allow editing drawing hotspot properties directly on the drawing.
- Migrate demo scenes (e.g. `room_street.yaml`) where applicable.

---

## SECTION II: HOW (Implementation Details)
*(To be populated during full elaboration / implementation)*

---

## SECTION III: QA (Quality Assurance)
*(To be executed upon implementation)*
