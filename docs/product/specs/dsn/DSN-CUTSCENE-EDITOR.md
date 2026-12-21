---
id: SPEC-DSN-CUTSCENE-EDITOR
context_id: DSN-CUTSCENE-EDITOR
title: "Scene Designer Cutscene Sequencer, Choreography Visualization & In-Editor Preview"
type: specification
status: ACTIVE
description: "Defines scene-scoped cutscene authoring in pacdesigner, including Hierarchy integration, nested parallel/sequential ActionList editing, contextual step parameter forms, canvas choreography gizmos, and in-editor preview."
last_updated: 2026-12-04
tags: [specification, designer, cutscenes, sequencer, preview]
related_specs:
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-CANVAS
  - SPEC-DSN-COMMAND-UNDO
  - SPEC-DSN-PROJECT-IO
  - SPEC-DSN-PREVIEW-RUNNER
  - SPEC-DSN-SHELL
  - SPEC-FW-NARRATIVE-CUTSCENES
---

# SPEC-DSN-CUTSCENE-EDITOR: Scene Designer Cutscene Sequencer, Choreography Visualization & In-Editor Preview

## Context

### Scope & Boundaries
- **In Scope:** Scene-scoped cutscene authoring in `pacdesigner` (`SceneModel.cutscenes` and `SceneModel.initial_cutscene`), `Cutscenes` node in `DSN-HIERARCHY`, dockable Cutscene Sequencer panel with arbitrary `parallel`/`sequential` nesting, contextual step parameter forms in `DSN-INSPECTOR`, `GuidePane`/`EditorPane` spatial visualization and picking, inline validation and reference synchronization, atomic `QUndoCommand` integration, lightweight in-editor choreography preview, and `DSN-PREVIEW-RUNNER` cutscene launch support.
- **Out of Scope:** Runtime `CutsceneRunner` execution semantics and Ink evaluation (`SPEC-FW-NARRATIVE-CUTSCENES`), project-wide cross-scene cutscenes, and audio mixing runtime (`SPEC-FW-AUDIO`).

### Narrative Story
> **As a** scene designer authoring interactive story moments,
> **I want to** compose nested sequential and parallel cutscene steps visually, pick scene entities and spatial targets on the canvas, and preview the choreography directly in the editor,
> **So that** I can author and iterate on cutscenes without hand-editing raw YAML.

### Related Specifications
- [SPEC-DSN-HIERARCHY](./DSN-HIERARCHY.md) — Hosts the `Cutscenes` category node for creating, renaming, duplicating, and deleting scene cutscenes.
- [SPEC-DSN-INSPECTOR](./DSN-INSPECTOR.md) — Hosts contextual parameter forms for the selected cutscene step and `initial_cutscene` selection.
- [SPEC-DSN-CANVAS](./DSN-CANVAS.md) — Renders cutscene choreography guides on `GuidePane`, spatial target handles on `EditorPane`, and animated preview on `GamePane`.
- [SPEC-DSN-COMMAND-UNDO](./DSN-COMMAND-UNDO.md) — Wraps all cutscene structural, parameter, and spatial edits as atomic `QUndoCommand`s.
- [SPEC-DSN-PROJECT-IO](./DSN-PROJECT-IO.md) — Persists `SceneModel.cutscenes` and `SceneModel.initial_cutscene` in `room_*.yaml`.
- [SPEC-DSN-PREVIEW-RUNNER](./DSN-PREVIEW-RUNNER.md) — Supports full runtime cutscene playback with Ink, audio, and modals.
- [SPEC-DSN-SHELL](./DSN-SHELL.md) — Manages the dockable Cutscene Sequencer panel layout and visibility.
- [SPEC-FW-NARRATIVE-CUTSCENES](../fw/FW-NARRATIVE-CUTSCENES.md) — Defines the canonical `CutsceneStep*` data models and `CutsceneStepRegistry` contract.

---

## Features

### F-DSN-CUTSCENE-EDITOR-001: Scene Cutscene Discovery, Hierarchy Integration & Initial Cutscene
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `3a134`

Scene cutscenes are organized under a `Cutscenes` category node in `DSN-HIERARCHY` and persisted in `SceneModel.cutscenes`, with `SceneModel.initial_cutscene` and hotspot `cutscene:<id>` triggers selectable from defined scene cutscene IDs.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-001-C-001` | `DSN-HIERARCHY` displays a `Cutscenes` node listing all keys in `SceneModel.cutscenes`, exposing context-menu actions (`Create`, `Rename`, `Duplicate`, `Delete`) with unique identifier validation. | `IMPLEMENTED` | `true` | `a39cc` |
| `F-DSN-CUTSCENE-EDITOR-001-C-002` | Scene/Player Inspector exposes an `initial_cutscene` dropdown populated from `SceneModel.cutscenes` keys (plus a None option). | `IMPLEMENTED` | `true` | `654c3` |
| `F-DSN-CUTSCENE-EDITOR-001-C-003` | Hotspot action editors offer autocomplete or picker suggestions for `cutscene:<id>` referencing defined scene cutscene IDs. | `IMPLEMENTED` | `true` | `bc08c` |
| `F-DSN-CUTSCENE-EDITOR-001-C-004` | Renaming a cutscene atomically updates `SceneModel.initial_cutscene` and any matching hotspot `cutscene:<id>` references within the same `QUndoCommand` and round-trips cleanly through `DSN-PROJECT-IO`. | `IMPLEMENTED` | `true` | `07abd` |

---

### F-DSN-CUTSCENE-EDITOR-002: Cutscene Sequencer Dock & Arbitrary Nested ActionList Editing
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `152ed`

Selecting a cutscene opens the dockable Cutscene Sequencer panel, displaying an expandable nested tree of `parallel` and `sequential` composite blocks and leaf steps with full reordering and undo/redo.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-002-C-001` | Cutscene Sequencer renders arbitrary nesting depth of `parallel` and `sequential` blocks alongside leaf steps in an interactive tree/outline, showing an empty-state prompt when no cutscene is selected. | `IMPLEMENTED` | `true` | `4273e` |
| `F-DSN-CUTSCENE-EDITOR-002-C-002` | Sequencer toolbar exposes `+ Add Step` (categorized menu: Entity Choreography, Camera, Narrative, Timing, Composite), `Up`, `Down`, `Into Block`, `Out of Block`, `Duplicate`, and `Delete` controls to insert, reorder within/across composite blocks, duplicate, and remove steps. | `IMPLEMENTED` | `true` | `8755a` |
| `F-DSN-CUTSCENE-EDITOR-002-C-003` | All structural mutations in the Cutscene Sequencer push atomic `QUndoCommand`s to the document undo stack. | `IMPLEMENTED` | `true` | `584a0` |
| `F-DSN-CUTSCENE-EDITOR-002-C-004` | Sequencer items display inline validation badges for broken entity references, `walk_to` targets outside the scene `Walkbox`, or invalid `play_animation` (`loop=true` with `wait=true`) configurations. | `IMPLEMENTED` | `true` | `bfaa8` |

---

### F-DSN-CUTSCENE-EDITOR-003: Contextual Step Parameter Inspector & Dynamic Scene Pickers
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `d4f60`

Selecting any step in the Cutscene Sequencer populates `DSN-INSPECTOR` with a schema-driven parameter form featuring dynamic dropdowns for scene entities, animation keys, and step-specific options.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-003-C-001` | Entity selectors (`entity_id`, `target_entity_id`) dynamically list `player` and all named scene entities/drawings. | `IMPLEMENTED` | `true` | `5d48b` |
| `F-DSN-CUTSCENE-EDITOR-003-C-002` | Entity choreography forms support `walk_to` (`absolute` `position: PixelPoint` vs. `relative_entity` `target_entity_id` + `offset: PixelPoint`, plus `store_origin` toggle), `face_entity` (`direction` selector), and `return_to_origin` / `pause_entity` / `resume_entity` entity selectors. | `IMPLEMENTED` | `true` | `4b398` |
| `F-DSN-CUTSCENE-EDITOR-003-C-003` | `play_animation` provides an animation key selector populated from the target entity's Sprite-Sheet Manifest (`loop`, `wait`), and `wait` exposes `duration: float >= 0`. | `IMPLEMENTED` | `true` | `2c147` |
| `F-DSN-CUTSCENE-EDITOR-003-C-004` | `start_dialog` supports `ink:<knot>` or literal/i18n dialogue payloads and optional `speaker`; `camera_zoom` exposes `zoom`, `duration`, `target_entity_id`, and `wait`, while `camera_reset` exposes `duration` and `wait`. | `IMPLEMENTED` | `true` | `f5a6b` |

---

### F-DSN-CUTSCENE-EDITOR-004: Canvas Visualization, Spatial Picking & Interactive Gizmos
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `c3477`

The Designer canvas visualizes active cutscene choreography on `GuidePane` and provides interactive spatial handles on `EditorPane` for picking and dragging movement targets and camera framing.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-004-C-001` | `GuidePane` renders chained, numbered `walk_to` trajectory paths/arrows (accumulating prior `walk_to` endpoints per entity) and ghosted target markers for the selected cutscene, highlighting the selected step. | `IMPLEMENTED` | `true` | `2f839` |
| `F-DSN-CUTSCENE-EDITOR-004-C-002` | `EditorPane` provides draggable spatial handles and canvas click-to-pick mode for `walk_to` target `position`/`offset` (`QUndoCommand` backed), and clicking a handle selects the corresponding step in the Cutscene Sequencer. | `IMPLEMENTED` | `true` | `957ce` |

---

### F-DSN-CUTSCENE-EDITOR-005: In-Editor Choreography Preview & Runtime Preview Integration
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `aa9d0`

The Cutscene Sequencer includes transport controls for lightweight in-editor choreography preview on `GamePane`/`GuidePane`, while full runtime playback with Ink and audio uses `DSN-PREVIEW-RUNNER`.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-005-C-001` | Sequencer transport controls (`Play`, `Pause`, `Stop`, `Step`, `Reset`) animate `walk_to` (using `Walkbox` A* pathfinding), `face_entity`, `play_animation`, `wait`, `camera_zoom`/`camera_reset`, and `parallel`/`sequential` timing directly on the Designer canvas while highlighting active steps in the Sequencer. | `IMPLEMENTED` | `true` | `9fb9c` |
| `F-DSN-CUTSCENE-EDITOR-005-C-002` | In-editor preview renders `start_dialog` steps as non-blocking canvas callouts/badges that auto-advance after a short preview delay (or immediately on `Step`) without invoking Ink or audio runtime. | `IMPLEMENTED` | `true` | `0ffe5` |
| `F-DSN-CUTSCENE-EDITOR-005-C-003` | Stopping or resetting in-editor preview restores all entity positions, orientations, animations, and camera state without mutating `SceneModel` or marking the document dirty. | `IMPLEMENTED` | `true` | `1d416` |
| `F-DSN-CUTSCENE-EDITOR-005-C-004` | `DSN-PREVIEW-RUNNER` supports launching a full runtime preview configured to trigger a selected cutscene directly. | `IMPLEMENTED` | `true` | `3c88d` |

---

### F-DSN-CUTSCENE-EDITOR-006: Custom Cutscene Step Fallback Editor (Deferred)
- **Status:** DEFINED
- **Tested:** false
- **Hash:** `e215c`

Unrecognized custom `CutsceneStepRegistry` step types preserved in scene YAML remain editable via a generic key-value/YAML fallback in `DSN-INSPECTOR` without data loss on save (deferred from Phase 1).

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-CUTSCENE-EDITOR-006-C-001` | Unknown step `action` types loaded from `room_*.yaml` are preserved in memory and serialized verbatim by `DSN-PROJECT-IO`. | `DEFINED` | `false` | `7f9af` |
| `F-DSN-CUTSCENE-EDITOR-006-C-002` | Selecting an unknown/custom step displays its `action` identifier and a generic key-value or raw YAML parameter editor in `DSN-INSPECTOR`. | `DEFINED` | `false` | `d6337` |

---

## References

### Ref: Active SpecSession & Framework Cutscene Contract
- [SPEC-SESSION-016](../../../engineering/specs/archive/SPEC-SESSION-016-designer-cutscene-authoring.md)
- Framework Cutscene Step Models: `src/pacframework/core/narrative/cutscenes/models.py`
