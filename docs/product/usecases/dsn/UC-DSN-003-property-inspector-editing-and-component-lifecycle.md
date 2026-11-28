---
id: UC-DSN-003
title: Property Inspector Editing, Component Lifecycle and Scoped Asset Selection
type: usecase
status: approved
description: "End-to-End Use Case: Configuring scene environment, player navigation, scoped visual/audio asset selection, unified drawing inspector with focus anchors, dynamic component lifecycle, and atomic undo."
subsystem: pacdesigner
category: PROPERTY_INSPECTORS_AND_LIFECYCLE
actor: Game Designer
tags: [pacdesigner, inspector, components, asset_picker, audio, drawing, lifecycle, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py
  test_marker: UC-DSN-003
---

# UC-DSN-003: Property Inspector Editing, Component Lifecycle and Scoped Asset Selection

## Metadata
- **Category:** `PROPERTY_INSPECTORS_AND_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`

---

## 1. Description
A game designer configures scene entities, assets, audio channels, and player navigation parameters through the context-sensitive property inspector. The designer swaps assets using the scoped visual/audio pickers, selects entity subnodes in the scene tree to focus specific component cards, adds and removes drawing components dynamically, and verifies changes with undo/redo.

---

## 2. Preconditions
- The Scene Designer is running with an active scene document loaded (e.g. `room_street.yaml`).
- The Inspector dock panel is visible.
- The Undo stack is empty and clean.

---

## 3. Basic Flow (Step-by-Step)

```mermaid
sequenceDiagram
    autonumber
    actor Designer
    participant Tree as SceneTreeView
    participant Context as DocumentContext
    participant Inspector as InspectorPanel
    participant Dialog as ScopedAssetPicker
    participant Canvas as SceneCanvasView

    Designer->>Tree: Click Environment -> Background
    Tree->>Context: Select background element
    Context->>Inspector: Mount EnvironmentInspector
    Designer->>Inspector: Click "Browse Asset..."
    Inspector->>Dialog: Open scoped image picker
    Designer->>Dialog: Select "assets/backgrounds/street_bg.png"
    Dialog->>Context: Dispatch SetBackgroundImageCommand
    Context->>Canvas: Redraw background layer

    Designer->>Tree: Click Drawings -> old_man -> Movement
    Tree->>Context: Select old_man (aspect="movement")
    Context->>Inspector: Mount unified DrawingInspector & focus Movement section
    Designer->>Inspector: Adjust patrol waypoint Y coordinate spinner
    Inspector->>Context: Dispatch UpdateDrawingPropertyCommand
    Context->>Canvas: Update patrol trajectory on GuidePane

    Designer->>Inspector: Click "[+ Add Component] -> Hotspot"
    Inspector->>Context: Dispatch AttachEntityComponentCommand
    Context->>Tree: Insert Hotspot child node under old_man
    Context->>Inspector: Mount Hotspot card section in inspector
```

### Flow Steps:
1. **Environment & Asset Swapping:** Designer selects `Environment -> Background` in the tree. The inspector mounts `EnvironmentInspector`. The designer opens the asset picker, selects an image from `assets/backgrounds/`, and confirms. Canvas updates and an undo command is created.
2. **Audio Auditioning:** Designer selects `Environment -> Audio`. The inspector mounts `AudioInspector`. Designer tests the pre-play button on background music.
3. **Player Start & Entrances:** Designer selects `Player & Navigation -> Player`. Designer edits start coordinates and enables perspective scaling. Designer adds a new entrance transition via the entrances table.
4. **Drawing Navigation & Focus Anchor:** Designer clicks `Drawings -> old_man -> Movement` in the tree. The inspector mounts the full `DrawingInspector` and automatically scrolls to the expanded `Movement` card with focus accent.
5. **Dynamic Component Lifecycle:** Designer clicks `[+ Add Component]` to attach a new Hotspot component to a drawing that lacks one. The tree and inspector update dynamically.
6. **Undo Verification:** Designer presses `Ctrl+Z` to undo component addition. The component card is detached and the tree item removed.

---

## 4. Postconditions
- All modifications are reflected in the scene document model.
- Every modification step is recorded on the undo stack and reversible via `undo()`.
