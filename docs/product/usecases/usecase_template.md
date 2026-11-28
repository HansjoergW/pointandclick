---
id: UC-DSN-000
title: usecase_template
type: usecase
status: approved
description: "Template for End-to-End Use Cases with Action-State DSL."
subsystem: pacdesigner
category: CANVAS_GEOMETRY_AND_TOOLS
actor: Game Designer
tags: [usecase, template, pacdesigner, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py
  test_marker: UC-DSN-000
---

# UC-DSN-[ID]: [Use Case Title]

## Metadata
- **Category:** `[PROJECT_AND_SCENE_LIFECYCLE | SCENE_HIERARCHY_TREE | CANVAS_GEOMETRY_AND_TOOLS | ENTITY_AND_HOTSPOT_AUTHORING | PROPERTY_INSPECTORS_AND_LIFECYCLE | UNDO_REDO_COMMANDS | SIMULATION_AND_PREVIEW]`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `DRAFT | APPROVED | DEPRECATED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/<context>/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** [e.g. Existing scene with 4-point walkbox loaded into DocumentContext]
- **Active Canvas Tool:** [e.g. SelectTool | AddVertexTool | HotspotCreationTool]
- **Active Selection:** [e.g. Walkbox selected, no vertex handles active]

---

## 2. Declarative Workflow Steps (Action-State DSL)

> Use a single table for linear flows, or split complex multi-flow use cases into `### Scenario A: ...`, `### Scenario B: ...` subsections, each with its own compact table.
> DSL Action names are intent-level commands (they do not need to match Python driver method names verbatim).

### Scenario A: [Primary Workflow Name]

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `[action_name]` | `[param_key=value]` | [Immediate observable visual change & state change] |
| 2 | `[action_name]` | `[param_key=value]` | [Command pushed, dirty state updated, signals emitted] |

---

## 3. Boundary & Error Scenarios
- [Scenario 1: e.g. Dragging handles beyond scene boundaries is clamped cleanly]
- [Scenario 2: e.g. Rapid successive undo invocations do not corrupt polygon topology]
