---
id: SPEC-DSN-SHELL
context_id: DSN-SHELL
title: "Scene Designer Application Shell, Window Layout, and Action Dispatch"
type: specification
status: ACTIVE
description: "Application window shell, dockable workspace layout management, menu bar hierarchy, toolbar action dispatch, and status bar coordinate feedback."
last_updated: 2026-12-24
tags: [specification, designer, shell, window, actions]
related_specs:
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-PREVIEW-RUNNER
  - SPEC-DSN-PROJECT-IO
---

# SPEC-DSN-SHELL: Scene Designer Application Shell, Window Layout, and Action Dispatch

## Context

### Scope & Boundaries
- **In Scope:** Application window shell (`MainWindow`), dockable widget layout management (`LayoutManager`), menu bar hierarchy (File, Edit, View, Tools, Run, Help), main toolbar action triggers, status bar updates, and action dispatch coordinating subsystem requests.
- **Out of Scope:** Concrete graphics item rendering on the canvas (handled by `DSN-CANVAS`), undo/redo command execution mechanics (handled by `DSN-COMMAND-UNDO`), inspector widget forms (handled by `DSN-INSPECTOR`), scene tree model internal state (handled by `DSN-HIERARCHY`), preview subprocess launching (handled by `DSN-PREVIEW-RUNNER`), and YAML loading/saving disk serialization (handled by `DSN-PROJECT-IO`).

### Narrative Story
> **As a** game designer authoring adventure scenes,
> **I want to** access a structured desktop editor window with persistent dock panels, intuitive menu bars, and quick toolbar shortcuts,
> **So that** I can seamlessly navigate tools, open projects, toggle views, and trigger gameplay previews without visual clutter.

### E2E Use Cases
- [UC-DSN-001: Multi-Vertex Selection, Move and Undo in Walkbox](../../usecases/dsn/UC-DSN-001-multi-vertex-selection-drag-and-undo.md)

### Related Specifications
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Main central canvas view hosted inside the shell layout.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Connects Edit menu actions (Undo/Redo) and shortcut keystrokes (`Ctrl+Z`, `Ctrl+Shift+Z`).
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Left dock widget showing scene element tree.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Right dock widget providing contextual property inspectors.
- [SPEC-DSN-PREVIEW-RUNNER](./DSN-PREVIEW-RUNNER.md) — Run menu actions launching game scene previews.
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — File menu actions triggering Open Project, Save Scene, and dirty indicators.

---

## Features

### F-DSN-SHELL-001: Application Window and Dockable Workspace Layout
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3a5b4`
- **References:** [Ref: Shell Architecture](#ref-shell-architecture)

Provides the primary PySide6 application window containing a structured menu bar hierarchy, dedicated workspace dock widgets for hierarchy and inspector panels, a central scene canvas, and a status bar displaying current tool and coordinate feedback.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-001-C-002` | Status bar coordinates must update dynamically as the cursor moves across the central canvas. | `IMPLEMENTED` | `true` | `f259e` |

### F-DSN-SHELL-002: Menu Bar Hierarchy and Action Dispatch
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d6af3`
- **References:** [Ref: Shell Architecture](#ref-shell-architecture), [Ref: Menu Hierarchy Specification](#ref-menu-hierarchy-specification)

Provides a structured desktop application menu bar hierarchy (File, Edit, View, Tools, Run, Help) coordinating actions across editor subsystems and binding standard accelerator key sequences.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-002-C-001` | Menu actions bind to standard accelerator keyboard shortcuts for rapid navigation. | `IMPLEMENTED` | `true` | `78cf8` |
| `F-DSN-SHELL-002-C-002` | Actions disable gracefully when no active scene or project is loaded. | `IMPLEMENTED` | `true` | `4417e` |
| `F-DSN-SHELL-002-C-003` | Menu bar must strictly adhere to the six top-level menus in order: File, Edit, View, Tools, Run, Help, with defined internal separator groupings per Ref: Menu Hierarchy Specification. | `IMPLEMENTED` | `true` | `8afac` |

### F-DSN-SHELL-003: Main Toolbar and Quick Actions
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `e740c`
- **References:** [Ref: Shell Architecture](#ref-shell-architecture), [Ref: Toolbar Icon Specification](#ref-toolbar-icon-specification)

Main application toolbar provides quick-access buttons for project opening, scene selection via dropdown combobox, saving, canvas zoom controls, independent 3-pane layer toggles, and scene preview execution, omitting geometry editing and selection tool toggles.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-003-C-001` | Toolbar scene combobox automatically populates with all detected scenes in the active project and synchronizes its selection when a scene is loaded into the workspace. | `IMPLEMENTED` | `true` | `09149` |
| `F-DSN-SHELL-003-C-002` | Selecting a scene from the toolbar combobox loads that scene immediately into the workspace. | `IMPLEMENTED` | `true` | `464b7` |
| `F-DSN-SHELL-003-C-003` | Toolbar and View menu provide mutually independent toggle actions for GamePane, GuidePane, and EditorPane visibility. | `IMPLEMENTED` | `true` | `b1236` |
| `F-DSN-SHELL-003-C-004` | Pane toggle actions bind accelerator shortcuts Ctrl+1 for Game Pane, Ctrl+2 for Guide Pane, and Ctrl+3 for Edit Pane in MainWindow. | `IMPLEMENTED` | `true` | `589af` |
| `F-DSN-SHELL-003-C-005` | Geometry editing actions, selection tool toggles, and redundant scene open file dialog buttons are omitted from the main toolbar. | `IMPLEMENTED` | `true` | `68f59` |
| `F-DSN-SHELL-003-C-006` | Toolbar buttons utilize dedicated crisp vector icons or standard QStyle fallbacks with clear tooltips rather than redundant text labels. | `IMPLEMENTED` | `true` | `e37d6` |
| `F-DSN-SHELL-003-C-007` | Toolbar actions are organized into distinct functional zones in strict order: Zone 1 (Project), Zone 2 (History), Zone 3 (Scene), Zone 4 (View/Panes), and Zone 5 (Preview), separated by visual dividers. | `IMPLEMENTED` | `true` | `2ad08` |
| `F-DSN-SHELL-003-C-008` | Undo and Redo actions are accessible directly from the main toolbar and automatically synchronize their enabled state with the application QUndoStack. | `IMPLEMENTED` | `true` | `f8e46` |

### F-DSN-SHELL-004: Object Sheet Slicer Tool Integration
- **Status:** DRAFT
- **Tested:** false
- **Hash:** `587db`
- **References:** [Ref: Shell Architecture](#ref-shell-architecture)

Provides a menu-launched visual Object Sheet Slicer dialog for interactively defining named rectangular object regions on an `Object Sheet` image and exporting companion `Object-Sheet Manifest` YAML files.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-004-C-001` | The `Tools` menu exposes an `Object Sheet Slicer...` action that opens a dedicated dialog for loading an `Object Sheet` image, visually drawing and editing named rectangular regions (`x`, `y`, `width`, `height`), and saving or updating its companion `Object-Sheet Manifest` YAML file. | `DRAFT` | `false` | `31957` |

### F-DSN-SHELL-005: New Scene Shell Entry Points and Dirty-State Exit Wiring
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `7304e`
- **References:** [Ref: Shell Architecture](#ref-shell-architecture), [Ref: Menu Hierarchy Specification](#ref-menu-hierarchy-specification), [Ref: Toolbar Icon Specification](#ref-toolbar-icon-specification)

Exposes the New Scene workflow in the File menu (`Ctrl+N`) and main toolbar (Zone 1: Project) and routes application Exit through the unsaved-changes confirmation guard.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-SHELL-005-C-001` | The `File` menu exposes `New Scene...` (`Ctrl+N`) directly above `Open Scene...` and enables it whenever an active project root is loaded. | `IMPLEMENTED` | `true` | `d12f5` |
| `F-DSN-SHELL-005-C-002` | Main toolbar Zone 1 (Project) exposes a `New Scene` icon button (`file-plus.svg` / `QStyle.StandardPixmap.SP_FileIcon`, tooltip `New Scene... (Ctrl+N)`) alongside `Open Project` and `Save Scene`. | `IMPLEMENTED` | `true` | `924c6` |
| `F-DSN-SHELL-005-C-003` | Window title and status bar display the active scene ID with a dirty marker (`*`) for unsaved newly initialized scenes (`file_path=None`) and clear it upon first save. | `IMPLEMENTED` | `true` | `a4f61` |

---

## References

### Ref: Shell Architecture
- Architecture reference: `src/pacdesigner/app/` (`main_window.py`, `layout_manager.py`, `preview_actions_coordinator.py`).
- Design Record: [ADR-009: Standalone PySide6 Scene Editor Architecture](../../architecture/adr/ADR-009-scene-editor-pyside6-architecture.md).

### Ref: Menu Hierarchy Specification
- Top-level menu order: `File` $\rightarrow$ `Edit` $\rightarrow$ `View` $\rightarrow$ `Tools` $\rightarrow$ `Run` $\rightarrow$ `Help`
- Submenu & separator structure:
  ```
  File (&File)
  ├── Open Project...            (Ctrl+Shift+O)
  ├── --------------------
  ├── New Scene...               (Ctrl+N)
  ├── Open Scene...              (Ctrl+O)
  ├── Save Scene                 (Ctrl+S)
  ├── Save Scene As...           (Ctrl+Shift+S)
  ├── --------------------
  └── Exit                       (Ctrl+Q)

  Edit (&Edit)
  ├── Undo                       (Ctrl+Z)
  ├── Redo                       (Ctrl+Y)
  ├── --------------------
  └── Delete                     (Del)

  View (&View)
  ├── Zoom to Fit                (Ctrl+0)
  ├── Zoom In                    (Ctrl++)
  ├── Zoom Out                   (Ctrl+-)
  ├── Reset Zoom (100%)          (Ctrl+1)
  ├── --------------------
  ├── Panes >
  │   ├── [✓] Game Pane          (Ctrl+1)
  │   ├── [✓] Guide Pane         (Ctrl+2)
  │   └── [✓] Edit Pane          (Ctrl+3)
  ├── --------------------
  └── Reset Window Layout

  Tools (&Tools)
  ├── (•) Select / Move          (S)
  ├── ( ) Add Vertex             (A)
  ├── ( ) Create Hotspot         (H)
  ├── --------------------
  ├── LPC Sprite Creator...
  └── Set LPC Spritesheets Directory...

  Run (&Run)
  ├── Run Preview                (F5)
  ├── Stop Preview               (Shift+F5)
  ├── --------------------
  └── Preview Settings...

  Help (&Help)
  ├── Documentation              (F1)
  ├── Keyboard Shortcuts
  ├── --------------------
  └── About pacdesigner
  ```

### Ref: Toolbar Icon Specification
- Icon Asset Path: `src/pacdesigner/assets/icons/`
- Strict 5-zone sequence separated by `QToolBar.addSeparator()`:
  - **Zone 1 (Project):** `Open Project`, `New Scene`, `Save Scene`
  - **Zone 2 (History):** `Undo`, `Redo`
  - **Zone 3 (Scene):** `QLabel(" Scene: ")`, `QComboBox`
  - **Zone 4 (View/Panes):** `Zoom to Fit`, `Game Pane` (checkable), `Pin GamePane` (checkable), `Guide Pane` (checkable), `Edit Pane` (checkable)
  - **Zone 5 (Preview):** `Run Preview`, `Stop Preview`, `Preview Settings`
  - **Zone 6 (Tools):** `LPC Sprite Creator`
- Standard vector icon candidates and Qt style fallbacks:
  | Action | Toolbar Zone | SVG Asset Candidate | `QStyle` Standard Fallback | Tooltip / Shortcut |
  | :--- | :--- | :--- | :--- | :--- |
  | **Open Project** | Zone 1: Project | `folder-open.svg` | `QStyle.StandardPixmap.SP_DialogOpenButton` | `Open Project... (Ctrl+Shift+O)` |
  | **New Scene** | Zone 1: Project | `file-plus.svg` | `QStyle.StandardPixmap.SP_FileIcon` | `New Scene... (Ctrl+N)` |
  | **Save Scene** | Zone 1: Project | `save.svg` | `QStyle.StandardPixmap.SP_DialogSaveButton` | `Save Scene (Ctrl+S)` |
  | **Undo** | Zone 2: History | `undo.svg` | `QStyle.StandardPixmap.SP_ArrowBack` | `Undo (Ctrl+Z)` |
  | **Redo** | Zone 2: History | `redo.svg` | `QStyle.StandardPixmap.SP_ArrowForward` | `Redo (Ctrl+Y)` |
  | **Zoom to Fit** | Zone 4: View/Panes | `maximize.svg` / `fit.svg` | `QStyle.StandardPixmap.SP_TitleBarMaxButton` | `Zoom to Fit (Ctrl+0)` |
  | **Game Pane** | Zone 4: View/Panes | `gamepad.svg` / `monitor.svg` | `QStyle.StandardPixmap.SP_DesktopIcon` | `Toggle Game Pane (Ctrl+1)` |
  | **Pin GamePane** | Zone 4: View/Panes | `pin.svg` / `lock.svg` | `QStyle.StandardPixmap.SP_TitleBarShadeButton` | `Pin GamePane (Stationary Camera Scrubbing)` |
  | **Guide Pane** | Zone 4: View/Panes | `ruler.svg` / `grid.svg` | `QStyle.StandardPixmap.SP_FileDialogTableView` | `Toggle Guide Pane (Ctrl+2)` |
  | **Edit Pane** | Zone 4: View/Panes | `layers.svg` / `edit-3.svg` | `QStyle.StandardPixmap.SP_FileDialogContentsView` | `Toggle Edit Pane (Ctrl+3)` |
  | **Run Preview** | Zone 5: Preview | `play.svg` | `QStyle.StandardPixmap.SP_MediaPlay` | `Run Preview (F5)` |
  | **Stop Preview** | Zone 5: Preview | `square.svg` | `QStyle.StandardPixmap.SP_MediaStop` | `Stop Preview (Shift+F5)` |
  | **Preview Config** | Zone 5: Preview | `settings.svg` | `QStyle.StandardPixmap.SP_FileDialogDetailedView` | `Preview Settings...` |
