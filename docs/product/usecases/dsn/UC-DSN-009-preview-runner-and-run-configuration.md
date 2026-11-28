---
id: UC-DSN-009
title: preview-runner-and-run-configuration
type: usecase
status: approved
description: "Verify RunConfigurationDialog (entrances, items.json inventory, persistence), temporary SaveGame state injection, isolation/disable-menu flags, non-blocking QProcess lifecycle, and crash/shutdown cleanup."
subsystem: pacdesigner
category: SIMULATION_AND_PREVIEW
actor: Game Designer
tags: [usecase, pacdesigner, e2e, preview, runner, dialog]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_preview_runner.py
  test_marker: UC-DSN-009
---

# UC-DSN-009: Preview Runner and Run Configuration

## Metadata
- **Category:** `SIMULATION_AND_PREVIEW`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial Document State:** Sandbox project with `room_test.yaml` (containing an entrance) and `items.json` (containing inventory items) loaded into `MainWindow`.
- **Subprocess Mock:** `QProcess.start` is stubbed so no heavy Arcade window spawns during headless E2E execution.

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Run Configuration Dialog & Per-Scene Persistence

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `configure_preview_via_dialog` | `entrance_id="door_in"`, `check_items=["item.key"]`, `isolate_scene=True`, `disable_menu=True` | Dialog lists scene entrances and dynamically populates inventory items from `items.json`; config persists to `.pac/scenes/<scene_id>.json` |
| 2 | `reopen_project_window` | `project_root=sandbox` | Per-scene preview configuration restores across sessions |

### Scenario B: State Injection, Isolation Flags & Subprocess Lifecycle

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `launch_preview_mocked` | `action_run_preview` | Writes temporary state JSON containing spawn coordinates & inventory; launches `paccli preview` asynchronously with `--state-file`, `--isolate-scene`, and `--disable-menu`; Run disables and Stop enables |
| 2 | `simulate_preview_exit` | `exit_code=1` | Non-zero child crash/exit re-enables Run Preview, disables Stop Preview, cleans temp state file, and keeps editor responsive |
| 3 | `close_window` | `MainWindow.close()` | Active preview process is stopped cleanly without orphaned child processes |

---

## 3. Boundary & Error Scenarios
- Launching preview without a project root shows a non-fatal warning and does not spawn a process.
- Crashing preview child process (`exit_code != 0`) restores editor toolbar state cleanly.
