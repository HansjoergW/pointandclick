---
id: SPEC-SESSION-013
session_id: SPEC-SESSION-013
title: "Scene Designer Specification Refinement: Menu Hierarchy Reorganization, 5-Zone Toolbar & Icon Concept"
type: specification
status: completed
description: "SpecSession defining the reorganization of pacdesigner's menu hierarchy, modular 5-zone toolbar, icon asset strategy, and toolbar visual cleanup in compliance with DSN-SHELL."
created_at: 2026-11-11
conversation_ids:
  - 9ab9375a-5a4a-42ee-91f0-30a63e5a26ea
tags: [spec_session, designer, shell, toolbar, menus, icons, ui_ux, visual_cleanup]
---

# SPEC-SESSION-013: Scene Designer Menu Hierarchy Reorganization, 5-Zone Toolbar & Icon Concept

## Metadata
- **Session ID:** `SPEC-SESSION-013`
- **Status:** COMPLETED
- **Conversation ID:** `9ab9375a-5a4a-42ee-91f0-30a63e5a26ea`
- **ADR Reference:** [ADR-009: Standalone PySide6 Scene Editor Architecture](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
- **Subsystem Architecture Reference:** [Scene Designer Shell Subsystem](../../../product/architecture/subsystems/scene_designer_shell.md)
- **Target Specifications:**
  - [docs/product/specs/dsn/DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) (`F-DSN-SHELL-002`, `F-DSN-SHELL-003`)
- **Design Proposal Reference:** [docs/product/design/designer_toolbar_menu_proposal.md](../../../product/design/designer_toolbar_menu_proposal.md)

---

## I. Context & Goal

In `pacdesigner`, the current menu bar and main toolbar have accumulated several organizational and visual deficiencies:
1. **Unclear Functional Grouping in Toolbar:** Project loading, scene switching, saving, zoom, pane visibility toggles, and game runner execution are sequenced linearly with loose separators and no visual hierarchy.
2. **Text-Heavy Buttons:** Actions currently rely on long text labels (`Open Project...`, `Save Scene`, `Zoom to Fit`, `Game Pane`, `Guide Pane`, `Edit Pane`), creating horizontal crowding and visual noise.
3. **Missing Standard History Access:** `Undo` and `Redo` exist in the `Edit` menu but are absent from the toolbar.
4. **Adherence to Tool Elimination (`F-DSN-SHELL-003-C-005`):** As established in `DSN-SHELL.md`, geometry creation/selection tools (`Select / Move`, `Add Vertex`, `Create Hotspot`) remain strictly omitted from the toolbar and belong to dedicated canvas shortcuts / context menus.

The objective of this specification session is to:
1. Standardize and structure the desktop menu bar hierarchy (`File`, `Edit`, `View`, `Tools`, `Run`, `Help`).
2. Establish a modular, 5-zone toolbar layout (`Project`, `History`, `Scene`, `View/Panes`, `Preview`).
3. Define the icon asset strategy and icon provider integration (`src/pacdesigner/assets/icons/` with `QStyle` fallbacks).
4. Update `DSN-SHELL.md` with explicit, verifiable constraints (`F-DSN-SHELL-003-C-006`, `C-007`, `C-008`).

---

## II. Aligned Design & Decisions

### 1. Menu Hierarchy
- **File:** `Open Project...` (`Ctrl+Shift+O`), separator, `Open Scene...` (`Ctrl+O`), `Save Scene` (`Ctrl+S`), `Save Scene As...` (`Ctrl+Shift+S`), separator, `Exit` (`Ctrl+Q`).
- **Edit:** `Undo` (`Ctrl+Z`), `Redo` (`Ctrl+Y`), separator, `Delete` (`Del`).
- **View:** `Zoom to Fit` (`Ctrl+0`), `Zoom In` (`Ctrl++`), `Zoom Out` (`Ctrl+-`), `Reset Zoom` (`Ctrl+1`), separator, `Panes >` (`Game Pane`, `Guide Pane`, `Edit Pane`), separator, `Reset Window Layout`.
- **Tools:** Retains canvas tool mode actions (`Select / Move` [S], `Add Vertex` [A], `Create Hotspot` [H]) with mutual exclusivity.
- **Run:** `Run Preview` (`F5`), `Stop Preview` (`Shift+F5`), separator, `Preview Settings...`.
- **Help:** `Documentation` (`F1`), `Keyboard Shortcuts`, separator, `About pacdesigner`.

### 2. 5-Zone Toolbar Layout
```
+-----------------------------------------------------------------------------------------------------------------------+
| [📂 Open] [💾 Save] | [↩ Undo] [↪ Redo] | Scene: [ Main Hall ▼ ] | [🔍 Fit] | [🎮 Game] [📐 Guide] [✏️ Edit] | [▶ Run] [⏹] [⚙] |
+-----------------------------------------------------------------------------------------------------------------------+
     1. Project            2. History             3. Scene                     4. View & Panes                 5. Preview
```
- **Zone 1 (Project & Document):** `Open Project` (folder icon), `Save Scene` (disk icon, disabled when not dirty).
- **Zone 2 (Edit & History):** `Undo` (curved arrow left), `Redo` (curved arrow right), bound to `QUndoStack`.
- **Zone 3 (Scene Navigation):** Label `Scene:` and dropdown scene `QComboBox`.
- **Zone 4 (View & 3-Pane Layer Toggles):** `Zoom to Fit` (fit icon) and independent checkable toggles for `Game Pane`, `Guide Pane`, and `Edit Pane`.
- **Zone 5 (Runner / Preview):** `Run Preview` (prominent play icon + text "Run"), `Stop Preview` (stop icon), `Preview Settings` (gear icon).

### 3. Icon Asset Strategy
- **Asset Directory:** `src/pacdesigner/assets/icons/*.svg`.
- **Icon Provider:** Lightweight helper `IconProvider.get_icon(name: str) -> QIcon` with resolution fallback to `QStyle.StandardPixmap`.
- **Icon Button Style:** `Qt.ToolButtonStyle.ToolButtonIconOnly` for high-frequency buttons, `Qt.ToolButtonStyle.ToolButtonTextBesideIcon` for primary execution (`Run Preview`). Tooltips provide full description and keyboard shortcuts.

---

## III. Target Specification Changes

Target updates in [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md):
1. **`F-DSN-SHELL-002` (Menu Bar Hierarchy):** Explicit inclusion of the `Help` menu and structured submenus.
2. **`F-DSN-SHELL-003` (Main Toolbar and Quick Actions):**
   - Refined description: 5-zone modular toolbar layout.
   - `F-DSN-SHELL-003-C-006`: Toolbar buttons utilize dedicated crisp vector icons or standard `QStyle` fallbacks with clear tooltips rather than redundant text labels.
   - `F-DSN-SHELL-003-C-007`: Toolbar actions are organized into distinct functional zones (`Project`, `History`, `Scene`, `View/Panes`, `Preview`) separated by visual dividers.
   - `F-DSN-SHELL-003-C-008`: Undo and Redo actions are accessible directly from the main toolbar and automatically synchronize their enabled state with the application `QUndoStack`.
