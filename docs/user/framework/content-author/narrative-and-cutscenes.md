---
id: UG-FW-AUTHOR-NARRATIVE
title: Narrative (Ink) & Cutscene ActionLists
type: userguide
status: active
description: Authoring guide for compiled Ink stories via bink, narrative variables, Ink event tags, localized dialogue, and declarative Cutscene ActionLists.
tags: [userguide, framework, content-author, ink, narrative, cutscenes]
---

# Narrative (Ink) & Cutscene ActionLists

PACFramework integrates **Ink** (via `bink`) for branching dialogue and puzzle state alongside a headless **Cutscene ActionList** sequencer (`CutsceneRunner`) for declarative multi-step scene choreography.

---

## 1. Ink Story Loading & Knot Evaluation

Compile `.ink` scripts into JSON (e.g., `assets/story/main_story.json`) with `inklecate`. `InkRunner` loads stories headlessly via `load_story(...)` or `load_story_string(...)`:

- Missing files, malformed JSON, out-of-range choice indices, or calls before loading a story raise `InkEvaluationError`.
- `evaluate_knot` jumps to a knot or stitch, drains all continuable story lines, parses embedded tags and inline directives via `parse_ink_events`, and returns `(text_output, events)`.
- `choose_choice(index=...)` selects a branching choice, drains the resulting text, and parses any emitted events.

---

## 2. Narrative State Variables & Savegame Persistence

Ink variables drive dynamic `visible_if` scene conditions and persist seamlessly across save/load cycles:
- `InkRunner.get_variable` / `set_variable` read and mutate story variables at runtime (raising `InkEvaluationError` on invalid variable access).
- `InkRunner.export_state` / `import_state` serialize and restore full Ink execution state as JSON strings.
- `NarrativeCoordinator` subscribes to `GameLoadedEvent` and automatically restores persisted `ink_state` into `InkRunner`.

---

## 3. Built-In & Custom Ink Events (`InkEventRegistry`)

Embed directives in Ink tags to trigger gameplay actions without Python glue code:

| Category | Built-In Ink Event Tags |
| :--- | :--- |
| **Inventory** | `ADD_ITEM`, `REMOVE_ITEM` |
| **Scene Navigation** | `CHANGE_SCENE` |
| **Camera Framing** | `CAMERA_ZOOM`, `CAMERA_RESET` |
| **Audio** | `PLAY_SFX`, `PLAY_MUSIC`, `STOP_MUSIC`, `PLAY_UI`, `PLAY_JINGLE`, `PLAY_AMBIENCE`, `STOP_AMBIENCE`, `START_EMITTER`, `STOP_EMITTER` |

```ink
=== signpost_look ===
# EVENT: PLAY_SFX(sfx/paper_rustle.wav)
# EVENT: ADD_ITEM(item.old_map)
"The tavern is just down the alley."
# EVENT: CHANGE_SCENE(room_alley)
-> END

=== trade_map_for_key ===
# EVENT: REMOVE_ITEM(item.old_map)
# EVENT: ADD_ITEM(item.brass_key)
"Fair trade — take this brass key."
-> END
```

`REMOVE_ITEM(<item_id>)` removes the item from `InventoryManager`, sets `has_item_<id> = false` in `InkRunner` (if declared), and publishes `ClearSelectedItemRequestedEvent` (idempotent if unowned).

Python game developers can register custom Ink event handlers via `register_ink_event` receiving an `InkEventContext`.

---

## 4. Dialogue Coordination, Localization & Deferred Transitions

`NarrativeCoordinator` handles `TriggerDialogRequestedEvent`:
- Payloads starting with `ink:` route to `evaluate_ink_dialog`; plain strings or translation keys display directly via `DialogUIProtocol.show_dialog`.
- Both speaker identifiers and dialogue text are translated through `LocalizationManager.t` when localization is configured, falling back to the raw string.
- **Deferred Scene Transitions:** During knot evaluation, non-transition events (audio, inventory, camera) execute immediately, while `CHANGE_SCENE` events wait until the player dismisses the displayed dialogue (or execute immediately if the knot produced no text).

---

## 5. Declarative Cutscene ActionLists (`CutsceneRunner`)

Author multi-step cutscenes under a scene's `cutscenes:` section (and trigger them via `cutscene:<id>` hotspot payloads, `initial_cutscene`, or `CutsceneStartRequestedEvent`). `CutsceneRunner` executes steps headlessly through `CutsceneStepRegistry`, advancing immediately on synchronous steps and waiting for completion callbacks on asynchronous steps.

### Built-In Cutscene Step Types

| Step Type | Behavior |
| :--- | :--- |
| `walk_to` | Walks an entity to a target coordinate. |
| `return_to_origin` | Walks an entity back to its starting position. |
| `face_entity` | Turns an entity to face another entity or direction. |
| `pause_entity` / `resume_entity` | Pauses or resumes an autonomous movement controller. |
| `play_animation` | Plays a named `animation` on `entity_id` from its `Sprite-Sheet Manifest` (`loop: bool = false`, `wait: bool = true`; `loop: true` with `wait: true` is rejected). |
| `wait` | Pauses progression for `duration >= 0` seconds. |
| `camera_zoom` / `camera_reset` | Smoothly zooms or resets the 2D camera. |
| `start_dialog` | Plays inline or `ink:` dialogue and waits for dismissal. |
| `parallel` | Runs child steps concurrently; completes only when all finish. |
| `sequential` | Runs nested child steps in strict order. |

```yaml
cutscenes:
  unlock_tavern_door:
    steps:
      - type: "pause_entity"
        entity_id: "guard_npc"
      - type: "parallel"
        steps:
          - type: "camera_zoom"
            zoom: 1.4
            duration: 0.8
          - type: "play_animation"
            entity_id: "player"
            animation: "slash_east"
            loop: false
            wait: true
      - type: "wait"
        duration: 0.4
      - type: "start_dialog"
        payload: "ink:door_unlocked"
      - type: "camera_reset"
        duration: 0.6
```

At runtime, `CutsceneRunner` also exposes `stop_cutscene()` and `skip_cutscene()`, and developers can register custom step types in `CutsceneStepRegistry` receiving a `CutsceneContext`.

---

## Spec Traceability

| Feature ID | Specification | Summary |
| :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-001` | [FW-NARRATIVE-CUTSCENES](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | `InkRunner` story loading, `evaluate_knot`, `choose_choice`, and `InkEvaluationError`. |
| `F-FW-NARRATIVE-CUTSCENES-002` | [FW-NARRATIVE-CUTSCENES](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | Ink variable access, JSON state serialization, and `GameLoadedEvent` restoration. |
| `F-FW-NARRATIVE-CUTSCENES-003` | [FW-NARRATIVE-CUTSCENES](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | `InkEventRegistry` built-in event handlers and `register_ink_event` extensibility. |
| `F-FW-NARRATIVE-CUTSCENES-004` | [FW-NARRATIVE-CUTSCENES](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | `NarrativeCoordinator` dialogue routing, localization, and deferred `CHANGE_SCENE`. |
| `F-FW-NARRATIVE-CUTSCENES-005` | [FW-NARRATIVE-CUTSCENES](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) | `CutsceneRunner` ActionList sequencing, built-in & composite steps, `play_animation`, `wait`, lifecycle controls. |
