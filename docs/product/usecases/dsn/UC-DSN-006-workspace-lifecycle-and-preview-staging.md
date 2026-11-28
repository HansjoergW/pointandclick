---
id: UC-DSN-006
title: Workspace Initialization, Dirty Preview Staging, and Orderly Shutdown
type: usecase
status: approved
description: "End-to-End Use Case: Initializing a PacDesigner workspace under .pac/, staging dirty in-memory scene edits for gameplay preview, cleaning staged files on save, and persisting per-scene workspace settings on shutdown."
subsystem: pacdesigner
category: PROJECT_AND_SCENE_LIFECYCLE
actor: Game Designer
tags: [pacdesigner, workspace, staging, preview, project_io, lifecycle, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py
  test_marker: UC-DSN-006
---

# UC-DSN-006: Workspace Initialization, Dirty Preview Staging, and Orderly Shutdown

## Metadata
- **Category:** `PROJECT_AND_SCENE_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped in `docs/product/usecases/dsn/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial Document State:** Project root resolved with a loaded scene document inside an isolated sandbox workspace.
- **Workspace Metadata:** `.pac/workspace.json` initialized by `WorkspaceCoordinator`.
- **Preview Runner:** Subprocess launcher mocked/stubbed for headless E2E verification.

---

## 2. Declarative Workflow Steps (Action-State DSL)

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `verify_workspace_initialized` | `project_root=sandbox` | `workspace_manager` and `staging_manager` are active; `.pac/workspace.json` exists on disk. |
| 2 | `mark_scene_dirty` | `layer="walkbox"`, `visible=False` | Scene visibility updates and `DocumentContext.is_dirty` becomes `True`. |
| 3 | `run_gameplay_preview` | `mode="dirty_staged"` | Shadow staged scene file `.pac/staging/<scene_id>.staged.yaml` is written and preview runner launches once. |
| 4 | `save_scene_and_clean_staging` | `scene_id=active` | Explicit save cleans up `.pac/staging/<scene_id>.staged.yaml`. |
| 5 | `shutdown_workspace` | `coordinator=workspace_coordinator` | Orderly shutdown persists per-scene editor state to `.pac/scenes/<scene_id>.json`. |

---

## 3. Boundary & Error Scenarios
- Previewing a dirty scene never overwrites the canonical scene YAML file on disk prior to an explicit save.
- Shutdown persists per-scene visibility/camera settings cleanly even after staging cleanup.
