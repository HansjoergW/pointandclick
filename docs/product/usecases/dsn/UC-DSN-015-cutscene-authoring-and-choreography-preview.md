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

### Scenario A: End-to-End Cutscene Authoring, Sequencer Nesting, Step Inspector, Gizmo Drag & Preview
- **Action:** Create cutscene `"intro"` via `CreateCutsceneCommand`, set `initial_cutscene` to `"intro"`, rename `"intro"` to `"opening"`, select `"cutscene:opening"`, insert nested `parallel` + `walk_to` + `start_dialog` + `wait` steps, edit parameters via `CutsceneStepInspector`, drag the `walk_to` handle on `EditorPane`, and play/step/stop in-editor choreography preview.
- **State:** Hierarchy displays `"opening (initial)"`, Sequencer displays nested tree, Inspector mutates step atomically, Gizmo drag commits `QUndoCommand`, and stopping preview restores initial entity positions without dirtying `DocumentContext`.
