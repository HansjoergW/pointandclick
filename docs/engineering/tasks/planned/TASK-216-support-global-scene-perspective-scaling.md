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

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `perspective_scaling` is configured individually:
- On `player` (under `player.perspective_scaling`)
- On individual `drawings` (under `drawing.perspective_scaling`, e.g. for `rat`)

However, in many scenes, the perspective depth horizon (`y_near`, `y_far`) is an inherent property of the room geometry. Defining it once at the scene level allows all characters to follow the same room horizon by default, without duplicating configuration on every moving entity, while still allowing entities (like small animals or flying creatures) to override or disable it.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Scene Schema (`scene.schema.json` & Pydantic Models):** Optional `perspective_scaling: PerspectiveScalingModel | None` supported on `SceneModel` / `EnvironmentModel`.
- [ ] **Runtime Resolution Hierarchy:** Explicit entity `perspective_scaling` overrides scene default; explicit `null`/disabled disables scaling; omitted inherits scene global `perspective_scaling`.
- [ ] **Scene Designer & GuidePane:** Environment inspector displays scene default perspective; `GuidePane` renders global horizon reference lines (`y_near` / `y_far`); Drawing inspector supports `Inherit (Scene Default)`, `Custom Override`, or `Disabled`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `<SPEC-ID>` | Feature / Constraint | <To be linked to docs/product/specs/ during review> | [ ] | [ ] | [ ] |

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | [To be populated during review] | - | - | - | - |

---

## II. HOW (Implementation Log)
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)
*(To be executed upon implementation)*

---

## IV. Retrospective & Efficiency Analysis
- None

---

## V. Post-Implementation & Archiving
- [ ] Archive session logs and move task to `docs/engineering/tasks/archive/`.
