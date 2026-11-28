---
id: UC-DSN-006
title: Workspace Initialization, Dirty Preview Staging, and Orderly Shutdown
type: usecase
status: approved
description: "End-to-End Use Case: Initializing a PacDesigner workspace under .pac/, YAML schema serialization, session/per-scene persistence, dirty switch prompts, external reload checks, and staging lifecycle."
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

### Scenario A: Workspace Initialization, Dirty Staging & Shutdown

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `verify_workspace_initialized` | `project_root=sandbox` | `workspace_manager` and `staging_manager` are active; `.pac/workspace.json` exists on disk. |
| 2 | `mark_scene_dirty` | `layer="walkbox"`, `visible=False` | Scene visibility updates and `DocumentContext.is_dirty` becomes `True`. |
| 3 | `run_gameplay_preview` | `mode="dirty_staged"` | Shadow staged scene file `.pac/staging/<scene_id>.staged.yaml` is written and preview runner launches once. |
| 4 | `save_scene_and_clean_staging` | `scene_id=active` | Explicit save cleans up `.pac/staging/<scene_id>.staged.yaml`. |
| 5 | `shutdown_workspace` | `coordinator=workspace_coordinator` | Orderly shutdown persists per-scene editor state to `.pac/scenes/<scene_id>.json`. |

### Scenario B: Save YAML Flow Sequences, Schema Validation & Transient Undo

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `verify_project_root` | `sandbox` | Relative asset paths resolve cleanly without absolute path coupling. |
| 2 | `edit_scene_in_memory` | `drag_selection` | Window title shows `*`, typed Qt signals emit, disk YAML remains untouched. |
| 3 | `save_scene` | `File -> Save Scene` | Dirty `*` clears; saved YAML uses compact `[x, y]` flow sequences and passes `scene.schema.json`. |
| 4 | `new_scene` | `DocumentContext.new_scene()` | Transient `QUndoStack` clears and no empty YAML is written to disk. |

### Scenario C: Workspace Session Restore & Per-Scene Settings

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `customize_and_shutdown` | `guide=False`, `zoom=1.75` | `.pac/workspace.json` and `.pac/scenes/<scene_id>.json` persist state. |
| 2 | `reopen_project_window` | `project_root=sandbox` | Last scene auto-loads, pane visibility and zoom restore, invalid entity refs are discarded gracefully. |
| 3 | `reopen_missing_last_scene` | `last_opened_scene=missing` | Falls back cleanly to empty canvas with non-blocking status bar warning. |

### Scenario D: Dirty Scene Switch, Preview Termination & External Change Prompt

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `prepare_scene_switch` | `Cancel` then `Discard` | Confirmation prompt aborts on Cancel and cleans staging + stops active preview on Discard. |
| 2 | `check_external_file_changes` | `mtime` changed | User is prompted to reload modified scene from disk. |

---

## 3. Boundary & Error Scenarios
- Previewing a dirty scene never overwrites the canonical scene YAML file on disk prior to an explicit save.
- Shutdown persists per-scene visibility/camera settings cleanly even after staging cleanup.
- Missing `last_opened_scene` or stale entity IDs in `.pac/scenes/*.json` never crash startup.
