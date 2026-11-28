---
id: UC-DSN-014
title: "Canvas Entity Pins and Gizmo Direct Manipulation in EditorPane"
type: usecase
context: dsn
status: ACTIVE
specs:
  - SPEC-DSN-CANVAS
---

# UC-DSN-014: Canvas Entity Pins and Gizmo Direct Manipulation in EditorPane

## 1. Context & Preconditions
- A Scene Designer project is open in `MainWindow` with an active scene containing a walkbox, hotspots with `walk_to`, stationary and moving drawables (patrol and ellipse), player spawn, and scene entrances.
- `EditorPane` (Z=3) renders interactive handles exclusively for the entity currently selected in the Scene Hierarchy Tree.

## 2. Main Scenarios

### Scenario A: Walkbox & Hotspot Handle-Driven Multi-Selection, Drag, Nudge, and Inspector Sync
- **ACTION**: Select the walkbox or a hotspot in the tree, Shift+click multiple vertex handles, drag them, nudge with Arrow (1px) and Shift+Arrow (5px), click inside the polygon body, click empty space, and edit coordinates in the Inspector.
- **STATE**: Handle drags and nudges translate selected vertices synchronously, push atomic `QUndoCommand`s, sync Inspector/panes immediately, ignore interior body drags, deselect handles on empty click, and reflect Inspector list edits immediately on `EditorPane`/`GuidePane` even when `GuidePane` is off.

### Scenario B: Drawable Anchor, Patrol Waypoints, and Ellipse Trajectory Gizmos
- **ACTION**: Select a stationary drawable anchor, then a `:movement` subnode for patrol and ellipse trajectories; click/Shift+click/drag/nudge anchor, patrol waypoints, ellipse altitude stem, and `radius_x`/`radius_y` apex handles, and edit values in the Inspector.
- **STATE**: Stationary anchor drags/nudges update position atomically without scaling handles; patrol handles activate only on `:movement` selection; ellipse handles constrain altitude vertically and radii along X/Y with non-negative clamping, all pushing atomic `QUndoCommand`s.

### Scenario C: Hotspot Walk-To Pin, Player Spawn Anchor, and Scene Entrance Pins
- **ACTION**: Select a hotspot with `walk_to`, Shift+select its walk-to pin with a polygon vertex, drag and nudge; then select `player` and an individual `entrance:<name>` node, drag/nudge their pins, and verify Inspector entrance fields.
- **STATE**: Walk-to pin supports exclusive and unified multi-selection with polygon vertices; player spawn and entrance pins translate `start_point` and entrance coordinates atomically and synchronize with Inspector fields and `GuidePane`.

## 3. Boundary & Error Scenarios
- Inward dragging or nudging of ellipse radius handles clamps at a non-negative minimum without inverting the orbit.
- Clicking inside a filled polygon body outside vertex handles does not translate the polygon.
