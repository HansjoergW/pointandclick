---
id: SPEC-SESSION-001
session_id: SPEC-SESSION-001
title: "Scene Designer Specification Migration Group A: Shell, Project I/O, and Preview Runner"
type: specification
status: completed
description: "SpecSession for Scene Designer Specification Migration Group A covering DSN-SHELL, DSN-PROJECT-IO, and DSN-PREVIEW-RUNNER."
created_at: 2026-10-19
conversation_ids:
  - 8c428e98-341b-4eda-ae3e-efd52e995100
execution_logs_archive: [SPEC-SESSION-001-logs.zip](./SPEC-SESSION-001-logs.zip)
tags: [spec_session, designer, migration, shell, project_io, preview_runner]
---

# SPEC-SESSION-001: Scene Designer Specification Migration Group A

## Metadata
- **Session ID:** `SPEC-SESSION-001`
- **Status:** COMPLETED
- **Conversation ID:** `8c428e98-341b-4eda-ae3e-efd52e995100`
- **Backlog Reference:** [WP-7.2 in docs/engineering/backlogs/spec_process_introduction_backlog.md](../../backlogs/spec_process_introduction_backlog.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
  - [docs/product/specs/dsn/DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md)
  - [docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md](../../../product/specs/dsn/DSN-PREVIEW-RUNNER.md)
- **Source Requirements:**
  - [docs/product/requirements/REQ-DSN1-scene-designer-phase1.md](../../../product/requirements/REQ-DSN1-scene-designer-phase1.md) (`REQ-DSN1-001`, `REQ-DSN1-002`, `REQ-DSN1-008`)
  - [docs/product/requirements/REQ-DSN2-scene-designer-phase2.md](../../../product/requirements/REQ-DSN2-scene-designer-phase2.md) (`REQ-DSN2-001` to `REQ-DSN2-005`)

---

## I. Context & Objectives

The goal of this SpecSession is to execute **Work Package 7.2 (Specification Migration Group A)**:
1. Migrate and formalize specifications for **Application Shell & Window Layout** (`DSN-SHELL`).
2. Migrate and formalize specifications for **Workspace Project Resolution & YAML I/O** (`DSN-PROJECT-IO`).
3. Migrate and formalize specifications for **Gameplay Subprocess Preview & Simulation Configuration** (`DSN-PREVIEW-RUNNER`).
4. Translate legacy acceptance criteria from `REQ-DSN1` and `REQ-DSN2` into atomic, verifiable Features (`F-*`) and Constraints (`*-C-*`).
5. Map established behavior to `DEFINED` and `IMPLEMENTED` with computed 5-character SHA-256 hashes (`compute_spec_hash`).
6. Validate all specification documents via `pytest -m spec_compliance`.

---

## II. Requirements & Features Delta

### 1. DSN-SHELL (`docs/product/specs/dsn/DSN-SHELL.md`)
- **`F-DSN-SHELL-001`**: Application Window and Dockable Workspace Layout (`MainWindow`, menu bar, docks, status bar coordinates).
  - `F-DSN-SHELL-001-C-001`: Dock widgets support dock, undock, and tabbed docking states without losing panel state.
  - `F-DSN-SHELL-001-C-002`: Status bar coordinates update dynamically as cursor moves across central canvas.
- **`F-DSN-SHELL-002`**: Menu Bar Hierarchy and Action Dispatch (File, Edit, View, Run, Help menus dispatching actions to controllers).
  - `F-DSN-SHELL-002-C-001`: Menu actions bind to standard accelerator keyboard shortcuts.
  - `F-DSN-SHELL-002-C-002`: Actions disable gracefully when no scene or project is loaded.
- **`F-DSN-SHELL-003`**: Main Toolbar and Quick Actions (Project open, Scene selector dropdown, Save, Zoom actions).
  - `F-DSN-SHELL-003-C-001`: Toolbar scene dropdown populates with all detected scenes in active project root.
  - `F-DSN-SHELL-003-C-002`: Selecting a scene from toolbar combobox loads that scene immediately.

### 2. DSN-PROJECT-IO (`docs/product/specs/dsn/DSN-PROJECT-IO.md`)
- **`F-DSN-PROJECT-IO-001`**: Project Workspace Root Discovery and Asset Resolution (`ProjectResolver`).
  - `F-DSN-PROJECT-IO-001-C-001`: Accepts CLI argument `--project` / `-p` or detects project from current working directory.
  - `F-DSN-PROJECT-IO-001-C-002`: Resolves relative asset paths against project root without absolute path coupling.
- **`F-DSN-PROJECT-IO-002`**: Universal Scene YAML Serialization and Flow Sequences (`CustomYamlDumper`, `FlowSequence`).
  - `F-DSN-PROJECT-IO-002-C-001`: Saved scene YAML files format coordinate pairs as compact flow sequences `[<x>, <y>]`.
  - `F-DSN-PROJECT-IO-002-C-002`: Saving a scene clears dirty indicator in main window title and status bar.
  - `F-DSN-PROJECT-IO-002-C-003`: Saved YAML strictly validates against engine JSON schema `data/schemas/scene.schema.json`.
- **`F-DSN-PROJECT-IO-003`**: Active Document Context State Container (`DocumentContext`).
  - `F-DSN-PROJECT-IO-003-C-001`: Emits Qt signals on scene mutations, item selections, and dirty state changes.
  - `F-DSN-PROJECT-IO-003-C-002`: Preserves scene model integrity across undo/redo stack transitions.

### 3. DSN-PREVIEW-RUNNER (`docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md`)
- **`F-DSN-PREVIEW-RUNNER-001`**: Isolated Subprocess Game Scene Preview Execution (`SubprocessPreviewRunner`).
  - `F-DSN-PREVIEW-RUNNER-001-C-001`: Preview executes in an isolated child process without blocking designer UI thread.
  - `F-DSN-PREVIEW-RUNNER-001-C-002`: Terminating or crashing the child process leaves the editor fully responsive.
  - `F-DSN-PREVIEW-RUNNER-001-C-003`: Closing designer window automatically terminates any running preview child process.
- **`F-DSN-PREVIEW-RUNNER-002`**: Scene Boundary Isolation and Exit Hotspot Suppression (`--isolate-scene`).
  - `F-DSN-PREVIEW-RUNNER-002-C-001`: Interacting with exit hotspots halts transition and logs debug notification in isolated mode.
- **`F-DSN-PREVIEW-RUNNER-003`**: UI Chrome and Menu Deactivation (`--disable-menu`).
  - `F-DSN-PREVIEW-RUNNER-003-C-001`: ESC main menu overlay and menu hotkeys are suppressed in preview mode.
- **`F-DSN-PREVIEW-RUNNER-004`**: Simulation Context and State Injection (`SaveGameDataModel`).
  - `F-DSN-PREVIEW-RUNNER-004-C-001`: Injects player spawn position, initial inventory items, and Ink variable overrides.
  - `F-DSN-PREVIEW-RUNNER-004-C-002`: State payload serializes to temporary JSON cache file loaded on engine start.
- **`F-DSN-PREVIEW-RUNNER-005`**: Run Configuration Dialog (`RunConfigurationDialog`).
  - `F-DSN-PREVIEW-RUNNER-005-C-001`: Dropdown provides selection of scene entrances or custom spawn coordinates.
  - `F-DSN-PREVIEW-RUNNER-005-C-002`: Multi-select inventory checklist dynamically populates from project `items.json`.
  - `F-DSN-PREVIEW-RUNNER-005-C-003`: Preview settings persist across editor sessions in `.pacdesigner/preview_config.json`.

---

## III. Decisions & Architectural Alignment

1. **Status Alignment:** All migrated features represent existing, implemented capabilities from `REQ-DSN1` / `REQ-DSN2`. In accordance with `DOC-SPC-003-C-01` and `DOC-SPC-003-C-02`, items will be set to `DEFINED` with `tested: false` during this SpecSession, until WP-7.5 adds `@pytest.mark.feature(...)` and `@pytest.mark.constraint(...)` to the unit tests, at which point they will graduate to `IMPLEMENTED` with `tested: true`.
2. **Hash Discipline:** Every feature description and constraint row will have its 5-character SHA-256 hash computed deterministically using `compute_spec_hash(text=...)`.
3. **No Code Churn:** No production Python code is altered during this specification session.

---

## IV. Affected Specification Documents

- [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md)
- [docs/product/specs/dsn/DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md)
- [docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md](../../../product/specs/dsn/DSN-PREVIEW-RUNNER.md)
