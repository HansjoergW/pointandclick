---
id: TASK-216
title: Support Global Scene Perspective Scaling with Entity Overrides
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Allow defining a global default perspective_scaling in scene environment that Player and Drawings can inherit by default, with optional individual overrides."
tags: [task, feature, scene, perspective_scaling, environment, drawings, player]
---

# TASK-216: Support Global Scene Perspective Scaling with Entity Overrides

## metadata
- **Status:** PLANNED  
- **Task Type:** FEATURE_IMPLEMENTATION  
- **Active Guidelines:**
  - docs/engineering/guidelines/architecture/architecture_design_guideline.md
  - docs/engineering/guidelines/code/python_code_style_guideline.md
  - docs/engineering/guidelines/data/scene_schema_guideline.md

- **Preparation Conversation ID:** `8438dc37-7711-4412-845c-fb296a5d0253`  
- **Implementation Conversation ID:** None  
- **Retrospective Conversation ID:** None  

---

## SECTION I: WHAT (Design & Requirements)

### 1. Goal & Context
Currently, `perspective_scaling` is configured individually:
- On `player` (under `player.perspective_scaling`)
- On individual `drawings` (under `drawing.perspective_scaling`, e.g. for `rat`)

However, in many scenes, the perspective depth horizon (`y_near`, `y_far`) is an inherent property of the room geometry. Defining it once at the scene level allows all characters to follow the same room horizon by default, without duplicating configuration on every moving entity, while still allowing entities (like small animals or flying creatures) to override or disable it.

### 2. High-Level Scope
- **Scene Schema (`scene.schema.json` & Pydantic Models):**
  - Add optional `perspective_scaling: PerspectiveScalingModel | None` to `SceneModel` / `EnvironmentModel`.
- **Runtime Resolution Hierarchy:**
  - If a Drawing or Player has an explicit `perspective_scaling` block $\rightarrow$ use it (override).
  - If set to `null` or explicit disabled flag $\rightarrow$ no scaling.
  - If omitted $\rightarrow$ inherit the scene's global `perspective_scaling` (if defined).
- **Scene Designer & GuidePane:**
  - Display scene default perspective under Environment inspector.
  - Render global horizon reference lines in `GuidePane` (y_near / y_far).
  - Drawing inspector supports: `Inherit (Scene Default)`, `Custom Override`, or `Disabled`.

---

## SECTION II: HOW (Implementation Details)
*(To be populated during task elaboration)*

---

## SECTION III: QA (Quality Assurance)
*(To be executed upon implementation)*
