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
