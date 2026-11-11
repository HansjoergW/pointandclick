---
id: PRD-DESIGNER-TOOLBAR-MENU-PROPOSAL
title: "Scene Designer Menu & Toolbar Reorganization and Icon Concept"
type: prd
status: approved
description: "Proposal and design layout for pacdesigner menu reorganization, 5-zone modular toolbar, and vector icon strategy."
tags: [designer, shell, toolbar, menus, icons, ui_ux]
---

# Proposal: PACDesigner Menu & Toolbar Reorganization and Icon Concept

## 1. Overview & Architectural Context

In accordance with [SPEC-DSN-SHELL: Constraint `F-DSN-SHELL-003-C-005`](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-SHELL.md#L90), **geometry editing actions and selection tool toggles (`Select / Move`, `Add Vertex`, `Create Hotspot`) are deliberately excluded from the main toolbar**. Canvas interactions are handled directly via canvas viewport shortcuts or dedicated contextual gestures, keeping the toolbar clean and focused on high-level workflow orchestration.

Currently, in `pacdesigner` (`src/pacdesigner/app/main_window.py` and `preview_actions_coordinator.py`), the toolbar and menu bar exhibit the following issues:

### Current Issues:
1. **Unclear Functional Grouping in Toolbar:**
   - The toolbar mixes project loading (`Open Project...`), scene switching (`Scene: [ComboBox]`), saving (`Save Scene`), viewport zoom (`Zoom to Fit`), canvas pane visibility toggles (`Game Pane`, `Guide Pane`, `Edit Pane`), and preview execution (`Run Preview`, `Stop Preview`, `Preview Settings...`) in a single linear sequence.
2. **Text-Heavy Buttons without Visual Anchors:**
   - Almost all toolbar actions display raw text (`Open Project...`, `Save Scene`, `Zoom to Fit`, `Game Pane`, etc.).
   - This creates visual noise, unnecessary horizontal toolbar spread, and poor visual scanability.
3. **Missing High-Frequency Action Access:**
   - Standard actions like `Undo` and `Redo` exist in `Edit`, but have no toolbar icon buttons for quick access.
4. **Missing Icon Asset System:**
   - The application does not currently have a dedicated icon bundle or standard icon provider for PySide6.

---

## 2. Reorganized Menu Structure

A clean, standard-compliant desktop application menu hierarchy:

```
├── File (&File)
│   ├── Open Project...            (Ctrl+Shift+O)
│   ├── --------------------
│   ├── Open Scene...              (Ctrl+O)
│   ├── Save Scene                 (Ctrl+S)
│   ├── Save Scene As...           (Ctrl+Shift+S)
│   ├── --------------------
│   └── Exit                       (Ctrl+Q / Alt+F4)
│
├── Edit (&Edit)
│   ├── Undo                       (Ctrl+Z)
│   ├── Redo                       (Ctrl+Y / Ctrl+Shift+Z)
│   ├── --------------------
│   └── Delete                     (Del)
│
├── View (&View)
│   ├── Zoom to Fit                (Ctrl+0)
│   ├── Zoom In                    (Ctrl++)
│   ├── Zoom Out                   (Ctrl+-)
│   ├── Reset Zoom (100%)          (Ctrl+1)
│   ├── --------------------
│   ├── Panes >
│   │   ├── [✓] Game Pane          (Ctrl+1 or Alt+1)
│   │   ├── [✓] Guide Pane         (Ctrl+2 or Alt+2)
│   │   └── [✓] Edit Pane          (Ctrl+3 or Alt+3)
│   ├── --------------------
│   └── Reset Window Layout
│
├── Tools (&Tools)
│   ├── (•) Select / Move          (S)
│   ├── ( ) Add Vertex             (A)
│   └── ( ) Create Hotspot         (H)
│
├── Run (&Run)
│   ├── Run Preview                (F5)
│   ├── Stop Preview               (Shift+F5)
│   ├── --------------------
│   └── Preview Settings...
│
└── Help (&Help)
    ├── Documentation              (F1)
    ├── Keyboard Shortcuts
    ├── --------------------
    └── About pacdesigner
```

---

## 3. Reorganized Toolbar Concept (Strictly Excluding Geometry / Tool Mode Actions)

The toolbar is streamlined into a single, cohesive, well-spaced bar divided into 4 clear functional zones:

```
+---------------------------------------------------------------------------------------------------------------+
| [📂 Open] [💾 Save] | [↩ Undo] [↪ Redo] | Scene: [ Main Hall ▼ ] | [🔍 Fit] | [🎮 Game] [📐 Guide] [✏️ Edit] | [▶ Run Preview] [⏹] [⚙] |
+---------------------------------------------------------------------------------------------------------------+
       Zone 1: Project          Zone 2: History           Zone 3: Scene               Zone 4: Canvas & Panes            Zone 5: Preview
```

### Zone Breakdown:

1. **Zone 1: Project & Document (Left-aligned)**
   - `Open Project` (Folder Icon, tooltip: *"Open Project... (Ctrl+Shift+O)"*)
   - `Save Scene` (Disk/Save Icon, tooltip: *"Save Scene (Ctrl+S)"*, disabled if not dirty or no scene loaded)
   - *Separator*

2. **Zone 2: Edit & History**
   - `Undo` (Curved Arrow Left, tooltip: *"Undo (Ctrl+Z)"*, auto-enabled/disabled by `QUndoStack`)
   - `Redo` (Curved Arrow Right, tooltip: *"Redo (Ctrl+Y)"*, auto-enabled/disabled by `QUndoStack`)
   - *Separator*

3. **Zone 3: Scene Navigation**
   - Label: `Scene:`
   - `[Scene ComboBox]` (min-width ~220px, searchable dropdown of detected scenes in project)
   - *Separator*

4. **Zone 4: Canvas Navigation & 3-Pane Layer Toggles**
   - `Zoom to Fit` (Maximize/Fit Icon, tooltip: *"Zoom to Fit (Ctrl+0)"*)
   - *Sub-separator*
   - `Game Pane` (Gamepad / Monitor Icon, toggleable checkable button, tooltip: *"Toggle Game Pane (Ctrl+1)"*)
   - `Guide Pane` (Ruler / Grid Icon, toggleable checkable button, tooltip: *"Toggle Guide Pane (Ctrl+2)"*)
   - `Edit Pane` (Layers / Pencil Icon, toggleable checkable button, tooltip: *"Toggle Edit Pane (Ctrl+3)"*)
   - *Separator*

5. **Zone 5: Game Preview / Execution (Right-aligned / Prominent)**
   - `Run Preview` (Play Icon + Text *"Run"*, green accent or prominent button, tooltip: *"Run Preview (F5)"*)
   - `Stop Preview` (Stop Icon, red accent, active only while runner is active, tooltip: *"Stop Preview (Shift+F5)"*)
   - `Preview Settings` (Gear / Sliders Icon, tooltip: *"Preview Settings..."*)

---

## 4. Icon Strategy & Design System

### Strategy 1: Bundled SVG Icon Assets (Recommended)
- **Location:** `src/pacdesigner/assets/icons/`
- **Specification:** Clean 16x16 / 24x24 monochrome SVG vector icons.
- **Dynamic Theming:** Using `currentColor` or a lightweight `IconProvider` utility that renders SVGs in the application's active text/accent palette color.

### Strategy 2: QStyle Built-in Fallbacks
For immediate zero-dependency implementation, standard Qt icons can be used where applicable:
- `SP_DialogOpenButton` (Open Project)
- `SP_DialogSaveButton` (Save Scene)
- `SP_ArrowBack` (Undo)
- `SP_ArrowForward` (Redo)
- `SP_TitleBarMaxButton` (Zoom to Fit)
- `SP_MediaPlay` (Run Preview)
- `SP_MediaStop` (Stop Preview)
- `SP_FileDialogDetailedView` (Preview Settings)

---

## 5. Toolbar Action & Icon Specification Table

| Action | Style | Proposed SVG Asset | `QStyle` Fallback | Tooltip / Shortcut |
| :--- | :--- | :--- | :--- | :--- |
| **Open Project** | Icon only | `folder-open.svg` | `SP_DialogOpenButton` | `Open Project... (Ctrl+Shift+O)` |
| **Save Scene** | Icon only | `save.svg` | `SP_DialogSaveButton` | `Save Scene (Ctrl+S)` |
| **Undo** | Icon only | `undo.svg` | `SP_ArrowBack` | `Undo (Ctrl+Z)` |
| **Redo** | Icon only | `redo.svg` | `SP_ArrowForward` | `Redo (Ctrl+Y)` |
| **Scene ComboBox** | Widget | N/A | N/A | Current active scene selector |
| **Zoom to Fit** | Icon only | `maximize.svg` / `fit.svg` | `SP_TitleBarMaxButton` | `Zoom to Fit (Ctrl+0)` |
| **Game Pane** | Icon + Tooltip (Checkable) | `gamepad.svg` / `monitor.svg` | N/A | `Toggle Game Pane (Ctrl+1)` |
| **Guide Pane** | Icon + Tooltip (Checkable) | `ruler.svg` / `grid.svg` | N/A | `Toggle Guide Pane (Ctrl+2)` |
| **Edit Pane** | Icon + Tooltip (Checkable) | `layers.svg` / `edit-3.svg` | N/A | `Toggle Edit Pane (Ctrl+3)` |
| **Run Preview** | Icon + Text ("Run") | `play.svg` | `SP_MediaPlay` | `Run Preview (F5)` |
| **Stop Preview** | Icon only | `square.svg` | `SP_MediaStop` | `Stop Preview (Shift+F5)` |
| **Preview Config**| Icon only | `settings.svg` | `SP_FileDialogDetailedView` | `Preview Settings...` |

---

## 6. Comparison: Before vs. After

| Aspect | Before | After |
| :--- | :--- | :--- |
| **Tool Modes (`Select`, `Vertex`, `Hotspot`)** | Confusingly placed in `Tools` menu only, ambiguous role. | Confirmed: **Kept out of toolbar** (per `F-DSN-SHELL-003-C-005`), cleanly retained in `Tools` menu with single-key shortcuts (`S`, `A`, `H`). |
| **Toolbar Button Count** | 9 text buttons + 1 dropdown combobox | 10 icon-only / compact buttons + 1 dropdown + 1 text-icon run button |
| **Width & Clutter** | Very wide, crowded text labels (`Open Project...`, `Zoom to Fit`, etc.) | Compact, scannable icons with comprehensive tooltips |
| **Undo / Redo** | Only in `Edit` menu | Available directly in toolbar with state synchronization |
| **Pane Visibility** | Long text labels (`Game Pane`, `Guide Pane`, `Edit Pane`) | Icon-based toggles with visual pressed/checked state indicator |
| **Preview Controls** | Mixed text actions at the end of the toolbar | Visually distinct run group with prominent Play/Stop triggers |
