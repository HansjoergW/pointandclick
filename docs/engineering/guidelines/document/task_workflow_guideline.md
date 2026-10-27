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

---

## DOC-TSK-003 Per-Work-Package Preflight Verification and Atomic Commit
**Description:** Complex tasks decomposed into sequential Work Packages (`WP1`, `WP2`, ...) must treat each Work Package as an incremental development unit. Each completed Work Package must be verified via targeted tests and the fast preflight check (`poetry run python run_qa.py --preflight`), followed immediately by an atomic Git commit. Deferring all commits and QA runs to the end of a multi-package task is prohibited, as it compounds syntax, linting, and regression errors across packages and distorts rework metrics.

### Examples
#### Good
> [!TIP]
> Executing targeted unit tests and fast preflight check before committing each completed Work Package.
```bash
# WP1 implemented
poetry run pytest tests/skills/test_analyze_task_efficiency.py
poetry run python run_qa.py --preflight
git commit -m "feat(efficiency): implement scoped re-edit tracking"

# Proceed to WP2
```

#### Bad
> [!WARNING]
> Accumulating changes across multiple Work Packages without intermediate tests, preflight checks, or commits.
```bash
# Editing 10 files across WP1, WP2, WP3 without committing or running preflight
# Monolithic commit at the very end of the task
```

### Checklist
| DOC-TSK-003-C-01 | Ensure multi-package tasks verify each completed WP via targeted tests and preflight before atomic commit. | Agent | docs/engineering/guidelines/document/task_workflow_guideline.md |

---

## DOC-TSK-004 Anti-Loop Watchdog and Proactive AST Advisories
**Description:** The development environment enforces an automated loop detector (`scripts/loop_detector.py`) attached as a `PreToolUse` hook. When inspecting code, agents must leverage targeted AST tooling (`inspect_ast.py map/modules/body/impact`) rather than performing broad reads (>100 lines) or repetitive exploratory `view_file` calls on large Python files. The watchdog provides early, non-blocking advisories on repeated file inspections and unconstrained slices to guide the agent towards AST alternatives before the hard-deny threshold (6 unedited inspections) is reached.

### Examples
#### Good
> [!TIP]
> Using AST commands for symbols, bodies, and package overviews, reserving `view_file` strictly for pinpoint pre-edit line slices.
```bash
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map
poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py body src/pacframework/core/engine/game_config.py load_config
```

#### Bad
> [!WARNING]
> Repeatedly slicing through the same large Python file (>100 lines) to find definitions, triggering loop detector advisories or blocks.
```bash
# Calling view_file on lines 1-150, then 100-250, then 200-350 in the same file without editing
```

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-TSK-004-C-01 | Ensure agents adhere to loop detector advisories and prioritize inspect_ast commands over repetitive raw file paging. | Test | tests/compliance/document/test_tasks.py |



