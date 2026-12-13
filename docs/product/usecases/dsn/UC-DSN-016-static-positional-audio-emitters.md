---
id: UC-DSN-016
title: Static Positional Audio Emitters Authoring
type: usecase
status: approved
description: "End-to-End authoring workflow for static positional audio emitters across Scene Hierarchy, StaticAudioEmitterInspector, GuidePane, and EditorPane."
subsystem: pacdesigner
category: PROPERTY_INSPECTORS_AND_LIFECYCLE
actor: Game Designer
tags: [usecase, e2e, audio, emitter, hierarchy, inspector, canvas]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_static_audio_emitters.py
  test_marker: UC-DSN-016
---

# UC-DSN-016: Static Positional Audio Emitters Authoring

## Metadata
- **Category:** `PROPERTY_INSPECTORS_AND_LIFECYCLE`
- **Subsystem:** `pacdesigner`
- **Actor:** `Game Designer`
- **Status:** `APPROVED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/dsn/e2e_coverage.yaml`.

---

## 1. Context & Preconditions
- **Initial State / Fixture:** Headless `DesignerAppDriver` hosting `MainWindow` with an active sandbox scene containing an entity-attached emitter (`target_entity_id != None`) and a drawing.
- **Active Tool / Runtime Mode:** Standard 3-pane Scene Designer (`GamePane`, `GuidePane`, `EditorPane`).

---

## 2. Declarative Workflow Steps (Action-State DSL)

### Scenario A: Hierarchy Lifecycle, Visibility Toggles & Inspector Authoring

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `add_static_audio_emitter_via_tree_context_menu` | `Environment -> Audio` | Creates `emitter_1` (`file=""`, viewport-centered `PixelPoint`, `min_distance=100`, `max_distance=600`, `bus=ambience`), lists bare `emitter_1` under `Environment -> Audio`, keeps entity-attached emitters isolated, and selects `audio_emitter:emitter_1` |
| 2 | `verify_tree_columns_and_toggle_guide` | `audio`, `audio_emitter:emitter_1` | `Environment -> Audio` has `[-][-]`; `emitter_1` has checkbox strictly in `COL_GUIDE`; toggling updates `GuidePane` visibility independently |
| 3 | `edit_static_audio_emitter_inspector` | `id`, `position`, `distances`, `file`, `bus`, `volume`, `attenuation`, `loop`, `panning` | Mounts `StaticAudioEmitterInspector`; rejects empty/duplicate IDs, preserves selection and `GuidePane` visibility on valid rename, clamps `min_distance >= 0` and `max_distance >= max(1, min_distance)`, and syncs `EditorPane`/`GuidePane` immediately |
| 4 | `delete_and_undo_lifecycle` | `context_menu`, `Del` key, Inspector `Remove`, `undo`/`redo` | Each deletion path pushes an atomic `QUndoCommand`, clears selection cleanly, and restores exact emitter on undo |

### Scenario B: Canvas GuidePane Rings & EditorPane Direct Manipulation

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `render_guide_and_edit_panes` | `audio_emitter:emitter_1` | `GuidePane` renders non-interactive center anchor + concentric `min_distance`/`max_distance` circles; `EditorPane` renders zoom-invariant handle + preview circles independent of `GuidePane` visibility |
| 2 | `drag_and_nudge_emitter_handle` | `drag_canvas_world`, `nudge_canvas` (1px & 5px Shift) | Translates `emitter.position` via atomic `QUndoCommand`, synchronizes Inspector and `GuidePane`, and reverts cleanly on undo |

---

## 3. Boundary & Error Scenarios
- Attempting to rename a static emitter to empty text or an existing entity-attached emitter ID reverts cleanly without pushing an undo command.
- Setting `max_distance < min_distance` clamps `max_distance` to `max(1, min_distance)` on commit.
- Static emitters with `position=None` are safely skipped during `GuidePane` projection without raising exceptions.
