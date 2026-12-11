---
id: UC-DSN-015
title: "Cutscene Authoring, Sequencer Editing, Choreography Gizmos & In-Editor Preview"
type: usecase
context_id: DSN-CUTSCENE-EDITOR
status: ACTIVE
description: "End-to-end Designer workflow covering Cutscene creation and rename synchronization, nested parallel/sequential Sequencer editing, contextual Step Inspector pickers, GuidePane/EditorPane choreography gizmos, and non-mutating in-editor preview."
last_updated: 2026-12-04
tags: [usecase, e2e, designer, cutscenes, sequencer, preview]
---

# UC-DSN-015: Cutscene Authoring, Sequencer Editing, Choreography Gizmos & In-Editor Preview

## Covered Specification Items
- `F-DSN-CUTSCENE-EDITOR-001` (`C-001`..`C-004`)
- `F-DSN-CUTSCENE-EDITOR-002` (`C-001`..`C-004`)
- `F-DSN-CUTSCENE-EDITOR-003` (`C-001`..`C-004`)
- `F-DSN-CUTSCENE-EDITOR-004` (`C-001`..`C-002`)
- `F-DSN-CUTSCENE-EDITOR-005` (`C-001`..`C-004`)

## Scenarios

### Scenario A: Hierarchy Lifecycle, Inspector References & YAML Round-Trip (`F-DSN-CUTSCENE-EDITOR-001`)
- **Action:** Create cutscene `"intro"` via Hierarchy UI, select `Player` and pick `"intro"` in `PlayerInspector._initial_cutscene_combo`, select a `Hotspot` to verify `cutscene:intro` autocomplete suggestions and assign it, rename `"intro"` to `"opening"`, save and reload via `DSN-PROJECT-IO`, then duplicate and delete the copy via Hierarchy UI.
- **State:** Hierarchy displays `"opening (initial)"`, renaming atomically updates both `SceneModel.initial_cutscene` and hotspot `cutscene:opening` references, YAML round-trip preserves cutscenes and references cleanly, and duplicate/delete mutate `SceneModel.cutscenes` atomically.

### Scenario B: Sequencer Empty State, All Structural Toolbar Controls, Undo/Redo & Validation Badges (`F-DSN-CUTSCENE-EDITOR-002`)
- **Action:** Verify empty-state prompt when no cutscene is selected; select `"cutscene:opening"`, insert `parallel`, `sequential`, and leaf steps via `+ Add Step` categorized menu actions, click `Up`, `Down`, `Into Block`, `Out of Block`, `Duplicate`, and `Delete` toolbar buttons, exercise `Undo`/`Redo`, and verify inline validation badges for a broken entity reference, an out-of-`Walkbox` `walk_to`, and an invalid `play_animation` (`loop=true` + `wait=true`).
- **State:** Nested `parallel`/`sequential` hierarchy updates accurately on every toolbar click, Undo/Redo restores exact tree states, and inline status badges flag all three invalid configurations.

### Scenario C: Contextual Step Inspector Forms & Canvas Choreography Gizmos (`F-DSN-CUTSCENE-EDITOR-003`, `F-DSN-CUTSCENE-EDITOR-004`)
- **Action:** Select each step type in Sequencer and edit parameters via `CutsceneStepInspector` widgets (`walk_to` `absolute` ↔ `relative_entity` + `store_origin`, `face_entity` `direction`, `return_to_origin`/`pause_entity`/`resume_entity`, `play_animation` manifest key + `loop`/`wait` guard, `wait` `duration`, `start_dialog` `dialog`/`speaker`, `camera_zoom` `zoom`/`target_entity`/`duration`/`wait`, `camera_reset` `duration`/`wait`); render `GuidePane` trajectories, click `Pick on Canvas`, drag a `walk_to` handle on `EditorPane` and undo, and click another step's handle on `EditorPane`.
- **State:** Every parameter form commits atomic `QUndoCommand`s, `GuidePane` renders chained numbered trajectories, canvas pick and handle drag update `walk_to` coordinates with Undo support, and clicking a handle synchronizes selection back to the Sequencer and Inspector.

### Scenario D: In-Editor Preview Transport Controls & Runtime Preview Runner (`F-DSN-CUTSCENE-EDITOR-005`)
- **Action:** Click all 5 Sequencer transport buttons (`Play`, `Pause`, `Step`, `Stop`, `Reset`) on a clean document containing `walk_to` and `start_dialog` steps, then open `RunConfigurationDialog` and select `"opening"` in the `Trigger Cutscene` dropdown to stage a runtime preview launch.
- **State:** `Play`/`Pause`/`Step` advance live choreography and `start_dialog` callouts, `Stop`/`Reset` restore initial entity and camera state with `is_dirty == False`, and `RunConfigurationDialog` produces `PreviewConfigModel.initial_cutscene_override == "opening"`.
