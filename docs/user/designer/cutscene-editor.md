---
id: UG-DSN-CUTSCENE
title: Cutscene Sequencer & Choreography
type: userguide
status: active
description: Guide to authoring scene-scoped Cutscene ActionLists in Scene Designer, including Hierarchy integration, nested parallel/sequential steps, contextual parameter forms, canvas choreography gizmos, and in-editor preview.
tags: [userguide, designer, cutscenes, sequencer, choreography]
---

# Cutscene Sequencer & Choreography

Scene Designer provides visual authoring for scene-scoped Cutscene `ActionList`s (`SceneModel.cutscenes` and `SceneModel.initial_cutscene`), enabling you to compose nested sequential and parallel choreography, pick spatial coordinates directly on the canvas, and preview animations without hand-editing raw YAML.

---

## 1. Cutscene Discovery, Hierarchy & References (`F-DSN-CUTSCENE-EDITOR-001`)

- **Hierarchy Integration:** All cutscenes defined in `SceneModel.cutscenes` appear under the **Cutscenes** node in the Scene Hierarchy. Right-click to **Create**, **Rename**, **Duplicate**, or **Delete** cutscenes with unique identifier validation.
- **Initial Cutscene:** The Scene/Player Inspector provides an `initial_cutscene` dropdown listing all defined cutscene IDs in the active Scene (plus a `None` option).
- **Hotspot Triggers:** Hotspot action editors provide autocomplete and picker suggestions for `cutscene:<id>` targeting any cutscene defined in the Scene.
- **Atomic Reference Refactoring:** Renaming a cutscene automatically updates `SceneModel.initial_cutscene` and every matching `cutscene:<id>` hotspot reference inside a single atomic `QUndoCommand` and round-trips cleanly to Scene YAML.

---

## 2. Cutscene Sequencer Dock & Nested ActionLists (`F-DSN-CUTSCENE-EDITOR-002`)

Selecting a cutscene in the Hierarchy opens the dockable **Cutscene Sequencer** panel (displaying an empty-state prompt when no cutscene is selected):

- **Arbitrary Nesting:** Renders an expandable outline of `parallel` and `sequential` composite blocks alongside leaf steps to any nesting depth.
- **Sequencer Toolbar Controls:**
  - **`+ Add Step`** (categorized menu: *Entity Choreography*, *Camera*, *Narrative*, *Timing*, *Composite*).
  - **`Up` / `Down`** — Reorder steps within their parent block.
  - **`Into Block` / `Out of Block`** — Nest steps into or lift steps out of `parallel`/`sequential` composite blocks.
  - **`Duplicate` / `Delete`** — Clone or remove steps.
- **Atomic Undo:** Every structural mutation pushes an atomic `QUndoCommand` onto the shared document undo stack.
- **Inline Validation Badges:** Steps automatically surface warning/error badges for broken entity references, `walk_to` targets outside the Scene `Walkbox`, or invalid `play_animation` combinations (`loop=true` paired with `wait=true`).

---

## 3. Contextual Step Parameter Inspector (`F-DSN-CUTSCENE-EDITOR-003`)

Selecting any step in the Cutscene Sequencer populates the **Property Inspector** with a schema-driven form and live Scene pickers:

| Step Category | Steps & Controls |
| :--- | :--- |
| **Entity Selectors** | `entity_id` and `target_entity_id` dropdowns dynamically list `player` and all named Scene drawings/entities. |
| **Entity Choreography** | `walk_to` (`absolute` `position: PixelPoint` or `relative_entity` `target_entity_id` + `offset: PixelPoint`, plus `store_origin` toggle), `face_entity` (`direction` selector), `return_to_origin`, `pause_entity`, and `resume_entity`. |
| **Animation & Timing** | `play_animation` (animation key dropdown populated from the target entity's `Sprite-Sheet Manifest`, plus `loop` and `wait` toggles) and `wait` (`duration: float >= 0`). |
| **Narrative & Camera** | `start_dialog` (`ink:<knot>` or literal/i18n dialogue payload + optional `speaker`), `camera_zoom` (`zoom`, `duration`, `target_entity_id`, `wait`), and `camera_reset` (`duration`, `wait`). |

---

## 4. Canvas Visualization & Spatial Picking (`F-DSN-CUTSCENE-EDITOR-004`)

- **GuidePane Choreography Overlay:** When a cutscene is selected, `GuidePane` draws chained, numbered `walk_to` trajectory arrows (accumulating previous `walk_to` endpoints per entity) and ghosted target markers, highlighting the active step.
- **EditorPane Spatial Handles & Click-to-Pick:** `EditorPane` renders draggable target handles (`QUndoCommand`-backed) and supports canvas click-to-pick mode for `walk_to` `position` / `offset`. Clicking any handle on the canvas selects the corresponding step in the Cutscene Sequencer.

---

## 5. In-Editor Choreography Preview & Runtime Preview (`F-DSN-CUTSCENE-EDITOR-005`)

The Cutscene Sequencer toolbar provides transport controls (**`Play`**, **`Pause`**, **`Stop`**, **`Step`**, **`Reset`**) for fast iteration right on the Designer canvas:

- **Live Canvas Choreography:** Animates `walk_to` (using `Walkbox` A* pathfinding), `face_entity`, `play_animation`, `wait`, `camera_zoom`/`camera_reset`, and nested `parallel`/`sequential` timing directly on `GamePane`/`GuidePane` while highlighting active steps in the Sequencer.
- **Non-Blocking Dialogue Callouts:** `start_dialog` steps display as lightweight canvas callout badges that auto-advance after a short delay (or immediately on `Step`) without invoking the Ink or audio runtimes.
- **Non-Destructive Reset:** Stopping or resetting the preview restores all entity positions, directions, animations, and camera state without mutating `SceneModel` or marking the document dirty.
- **Full Runtime Verification:** To test with real Ink scripts, voice/music audio, and modal overlays, launch the cutscene in full runtime mode via [Gameplay Preview & Debugging](./preview-and-debugging.md).

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-001` | [DSN-CUTSCENE-EDITOR](../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) | `Cutscenes` hierarchy node, `initial_cutscene` selector, hotspot `cutscene:<id>` autocomplete, and atomic rename |
| `F-DSN-CUTSCENE-EDITOR-002` | [DSN-CUTSCENE-EDITOR](../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) | Cutscene Sequencer dock, arbitrary `parallel`/`sequential` nesting, toolbar reordering, and inline validation badges |
| `F-DSN-CUTSCENE-EDITOR-003` | [DSN-CUTSCENE-EDITOR](../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) | Contextual step parameter inspector with dynamic entity and `Sprite-Sheet Manifest` animation pickers |
| `F-DSN-CUTSCENE-EDITOR-004` | [DSN-CUTSCENE-EDITOR](../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) | Chained `walk_to` trajectory visualization on `GuidePane` and spatial handle dragging/picking on `EditorPane` |
| `F-DSN-CUTSCENE-EDITOR-005` | [DSN-CUTSCENE-EDITOR](../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) | In-editor choreography preview transport controls, canvas dialogue callouts, and runtime preview launch |
