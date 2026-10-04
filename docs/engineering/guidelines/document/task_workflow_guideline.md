---
id: GDL-TASK-WORKFLOW
title: Guidelines for Task Lifecycle and Git Branch Hygiene
type: guideline
status: approved
description: Guidelines for Task Lifecycle and Git Branch Hygiene
tags: [guidelines, engineering, task, workflow]
enforcement: [tool, test, agent]
prefix: DOC-TSK
---

# Task Lifecycle & Git Branch Hygiene

## DOC-TSK-001 Single Active Task and Branch Matching
**Description:** Only one task may be in the `docs/engineering/tasks/active/` folder at any time. When code changes in `src/` or `tests/` are present, development must take place on a dedicated feature or fix branch whose name includes the active task's ID prefix (e.g., `task-076` for `TASK-076-*.md`), preventing accidental modifications directly on `main` or across unfinished tasks.

### Examples
#### Good
> [!TIP]
> Working on `feat/task-076-branch-check` while `TASK-076-branch-check.md` is the only active task file.
```bash
# Branch name: feat/task-076-branch-check
# Active folder: docs/engineering/tasks/active/TASK-076-branch-check.md
```

#### Bad
> [!WARNING]
> Making changes to `src/` or `tests/` directly on `main` while an active task exists, or keeping multiple tasks in `active/`.
```bash
# Error: Multiple tasks in docs/engineering/tasks/active/ (e.g. TASK-074 and TASK-075)
# Error: On branch 'main' with uncommitted code changes and active task
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-001-C-01 | Ensure at most 1 active task exists, and branch matches active task ID when src/ or tests/ are modified. | Test | tests/compliance/document/test_tasks.py |

---

## DOC-TSK-002 Task Type Standardization & Category Classification
**Description:** Every task document (`.md`) under `docs/engineering/tasks/` must specify a valid, standardized `task_type` in its YAML frontmatter. Allowed values are strictly limited to `FEATURE_IMPLEMENTATION`, `REFACTORING`, `BUG_FIX`, and `HARNESS_OPTIMIZATION`.

- `FEATURE_IMPLEMENTATION`: Introduces new user-facing game mechanics, scene rendering, player controls, or engine capabilities.
- `REFACTORING`: Structural enhancement or architectural decoupling of the game engine and domain logic (e.g. `EventBus`, Presentation Coordinators, Submodules).
- `BUG_FIX`: Corrects unintended runtime defects or behavioral regressions.
- `HARNESS_OPTIMIZATION`: Developer tooling, agent skills, prompt constitutions (`AGENTS.md`), compact QA tooling, or code/test/doc compliance rules designed for agent efficiency and anti-hallucination (even when large sweeps across `src/` are required).

### Examples
#### Good
> [!TIP]
> Valid YAML frontmatter with standardized `task_type`.
```yaml
---
id: TASK-157
title: Standardize Task Types in Frontmatter
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
tags: [task, harness, efficiency]
---
```

#### Bad
> [!WARNING]
> Missing `task_type` or using non-standardized arbitrary categories (e.g. `INTEGRATION_TESTING`, `CHORE`).
```yaml
---
id: TASK-020
title: Run QA
type: task
status: completed
task_type: INTEGRATION_TESTING
---
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-002-C-01 | Ensure all task documents under docs/engineering/tasks/ specify a valid task_type from the allowed set (FEATURE_IMPLEMENTATION, REFACTORING, BUG_FIX, HARNESS_OPTIMIZATION). | Test | tests/compliance/document/test_docs_frontmatter_compliance.py |

