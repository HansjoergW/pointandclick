---
id: SPEC-FW-NARRATIVE-CUTSCENES
context_id: FW-NARRATIVE-CUTSCENES
title: "Framework Narrative Execution, Ink Events & Cutscene ActionLists"
type: specification
status: ACTIVE
description: "Defines compiled Ink story execution via bink, narrative variable state and save/load serialization, extensible Ink event dispatching with deferred scene transitions, localized dialogue coordination, and declarative Cutscene ActionList sequencing."
last_updated: 2026-12-27
tags: [specification, framework, narrative, ink, dialogue, cutscenes]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-VIEWPORT-CAMERA
  - SPEC-FW-NAVIGATION-MOVEMENT
  - SPEC-FW-INTERACTION-INVENTORY
  - SPEC-FW-UI-HUD
---

# SPEC-FW-NARRATIVE-CUTSCENES: Framework Narrative Execution, Ink Events & Cutscene ActionLists

## Context

### Scope & Boundaries
- **In Scope:** Compiled Ink story loading and knot evaluation (`InkRunner` over `bink`), narrative variable queries/mutations and JSON state export/import, Ink tag and inline event parsing (`parse_ink_events`), extensible `InkEventRegistry` handlers (inventory, scene transitions, camera, audio), `NarrativeCoordinator` dialogue orchestration (immediate vs. deferred `CHANGE_SCENE` events and localization), and headless declarative `CutsceneRunner` ActionList sequencing with built-in and custom `CutsceneStepRegistry` handlers.
- **Out of Scope:** Visual dialogue box layout, choice button rendering, and HUD suppression (`SPEC-FW-UI-HUD`), hotspot click routing and inventory database storage (`SPEC-FW-INTERACTION-INVENTORY`), camera zoom math (`SPEC-FW-VIEWPORT-CAMERA`), and walkbox pathfinding (`SPEC-FW-NAVIGATION-MOVEMENT`).

### Narrative Story
> **As a** narrative designer and game developer building story-driven adventures,
> **I want to** author branching dialogue, puzzle flags, and world events in Ink while choreographing multi-step cutscenes declaratively,
> **So that** story progression, audio/camera cues, and character choreography execute headlessly and deterministically without hardcoding scene scripts.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Resolves `ink_story_file` via `AssetConfig` and registers `InkEventRegistry` and `CutsceneStepRegistry` in `GameContext`.
- [SPEC-FW-VIEWPORT-CAMERA](./FW-VIEWPORT-CAMERA.md) — Executes smooth `CAMERA_ZOOM` and `CAMERA_RESET` requests triggered by Ink events or cutscene steps.
- [SPEC-FW-NAVIGATION-MOVEMENT](./FW-NAVIGATION-MOVEMENT.md) — Drives `walk_to`, `return_to_origin`, `face_entity`, and entity pause/resume steps during cutscenes.
- [SPEC-FW-INTERACTION-INVENTORY](./FW-INTERACTION-INVENTORY.md) — Triggers `ink:<knot>` dialogue and `cutscene:<id>` sequences from hotspots, and synchronizes `ADD_ITEM` events with `InventoryManager`.
- [SPEC-FW-UI-HUD](./FW-UI-HUD.md) — Displays localized dialogue text and speaker labels via `DialogUIProtocol` and invokes completion callbacks on player advance.

---

## Features

### F-FW-NARRATIVE-CUTSCENES-001: Ink Story Loading & Knot Evaluation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `9c4dc`

`InkRunner` loads compiled Ink JSON stories headlessly via `bink`, evaluates named knots or stitches to completion, and extracts embedded narrative event directives from both Ink tags and story text.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-001-C-001` | `InkRunner` loads compiled Ink stories from disk (`load_story`) or raw JSON strings (`load_story_string`), raising `InkEvaluationError` when the file is missing or JSON parsing fails. | `IMPLEMENTED` | `true` | `7acda` |
| `F-FW-NARRATIVE-CUTSCENES-001-C-002` | `evaluate_knot` jumps to the named knot or stitch, drains all continuable story lines, parses narrative and audio event tags via `parse_ink_events`, and returns `(text_output, events)`. | `IMPLEMENTED` | `true` | `8b63f` |
| `F-FW-NARRATIVE-CUTSCENES-001-C-003` | Calling `evaluate_knot`, variable accessors, or state serialization without a loaded story raises `InkEvaluationError`. | `IMPLEMENTED` | `true` | `7bb83` |
| `F-FW-NARRATIVE-CUTSCENES-001-C-004` | `InkRunner.choose_choice(index=...)` validates the choice index, drains continuable story lines, parses inline/tag events, and raises `InkEvaluationError` when no story is loaded or the index is out of range. | `IMPLEMENTED` | `true` | `0e25a` |

---

### F-FW-NARRATIVE-CUTSCENES-002: Narrative State Variables & Savegame Persistence
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `f05c6`

Story variables and full Ink execution state are readable, writable, and serializable so puzzle flags drive dynamic scene conditions and persist seamlessly across save/load cycles.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-002-C-001` | `InkRunner.get_variable` and `set_variable` read and mutate Ink story variables at runtime, raising `InkEvaluationError` on invalid variable access. | `IMPLEMENTED` | `true` | `bad92` |
| `F-FW-NARRATIVE-CUTSCENES-002-C-002` | `InkRunner.export_state` and `import_state` serialize and restore the full Ink runtime state as JSON strings for savegame persistence. | `IMPLEMENTED` | `true` | `6e20b` |
| `F-FW-NARRATIVE-CUTSCENES-002-C-003` | `NarrativeCoordinator` subscribes to `GameLoadedEvent` and automatically restores persisted `ink_state` into `InkRunner` when loading a saved game. | `IMPLEMENTED` | `true` | `afcbf` |

---

### F-FW-NARRATIVE-CUTSCENES-003: Extensible Ink Event Registry & Built-In Story Events
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `43834`

Narrative events embedded in Ink scripts dispatch through `InkEventRegistry` to trigger inventory updates, scene transitions, camera framing, and audio playback, with full support for custom game-specific event handlers.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-003-C-001` | `InkEventRegistry` provides built-in handlers for inventory (`ADD_ITEM`), scene navigation (`CHANGE_SCENE`), camera control (`CAMERA_ZOOM`, `CAMERA_RESET`), and audio (`PLAY_SFX`, `PLAY_MUSIC`, `STOP_MUSIC`, `PLAY_UI`, `PLAY_JINGLE`, `PLAY_AMBIENCE`, `STOP_AMBIENCE`, `START_EMITTER`, `STOP_EMITTER`). | `IMPLEMENTED` | `true` | `cc392` |
| `F-FW-NARRATIVE-CUTSCENES-003-C-002` | Game developers can register custom Ink event handlers via `register_ink_event` receiving an `InkEventContext` without modifying framework source code. | `IMPLEMENTED` | `true` | `f05ab` |
| `F-FW-NARRATIVE-CUTSCENES-003-C-003` | Built-in `REMOVE_ITEM` handler calls `InventoryManager.remove_item`, sets the corresponding `item_id_to_var_name` narrative variable to `False` in `InkRunner` (if declared), and publishes `ClearSelectedItemRequestedEvent`; removing an unowned item is an idempotent no-op that still syncs the variable to `False`. | `IMPLEMENTED` | `true` | `943d5` |

---

### F-FW-NARRATIVE-CUTSCENES-004: Dialogue Coordination, Localization & Deferred Transitions
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `a8472`

`NarrativeCoordinator` listens for `TriggerDialogRequestedEvent`, routes both literal/keyed dialogue and `ink:<knot>` payloads, localizes speaker and body text, and defers scene-change events until dialogue is dismissed.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-004-C-001` | `NarrativeCoordinator.trigger_dialog_or_knot` dispatches payloads prefixed with `ink:` to `evaluate_ink_dialog` and displays non-prefixed payloads directly via `DialogUIProtocol.show_dialog`. | `IMPLEMENTED` | `true` | `8a11c` |
| `F-FW-NARRATIVE-CUTSCENES-004-C-002` | Both speaker identifiers and dialogue text are translated via `LocalizationManager.t` when localization is configured, falling back gracefully to the raw string. | `IMPLEMENTED` | `true` | `ef440` |
| `F-FW-NARRATIVE-CUTSCENES-004-C-003` | During knot evaluation, non-transition Ink events execute immediately while `CHANGE_SCENE` events are deferred until the player advances the displayed dialogue (or execute immediately if the knot produces no display text). | `IMPLEMENTED` | `true` | `d5681` |

---

### F-FW-NARRATIVE-CUTSCENES-005: Declarative Cutscene ActionList Sequencer
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `58710`

`CutsceneRunner` executes declarative ActionList sequences headlessly step-by-step, coordinating entity movement, facing, camera choreography, dialogue playback, and composite parallel or sequential sub-blocks.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-NARRATIVE-CUTSCENES-005-C-001` | `CutsceneRunner` executes ordered cutscene step models through `CutsceneStepRegistry`, advancing synchronously for instant steps and waiting for completion callbacks on asynchronous steps. | `IMPLEMENTED` | `true` | `87a21` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-002` | Built-in cutscene step handlers support entity choreography (`walk_to`, `return_to_origin`, `face_entity`, `pause_entity`, `resume_entity`), camera framing (`camera_zoom`, `camera_reset`), and inline dialogue (`start_dialog`). | `IMPLEMENTED` | `true` | `26275` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-003` | Composite step handlers support concurrent execution via `parallel` (completing only when all child steps finish) and ordered nesting via `sequential`. | `IMPLEMENTED` | `true` | `0194e` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-004` | Game developers can register custom cutscene step types in `CutsceneStepRegistry` receiving a `CutsceneContext` without modifying framework internals. | `IMPLEMENTED` | `true` | `daf9a` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-005` | Built-in cutscene step `play_animation` plays a named animation sequence (`animation`) on `entity_id` from its Sprite-Sheet Manifest (`loop: bool = False`, `wait: bool = True`, rejecting `loop=True` with `wait=True`). | `IMPLEMENTED` | `true` | `601e2` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-006` | Built-in cutscene step `wait` pauses cutscene progression for `duration: float >= 0` seconds before advancing. | `IMPLEMENTED` | `true` | `1de63` |
| `F-FW-NARRATIVE-CUTSCENES-005-C-007` | `CutsceneRunner` supports `stop_cutscene()` and `skip_cutscene()` runtime lifecycle controls and starts scene cutscenes in response to `CutsceneStartRequestedEvent`. | `IMPLEMENTED` | `true` | `a6fa7` |

---

## References

### Ref: Subsystem Architecture & Implementation
- [Narrative & Cutscenes Subsystem](../../architecture/subsystems/narrative_and_cutscenes.md)
- Implementation: `src/pacframework/core/narrative/ink_runner.py`, `src/pacframework/core/narrative/cutscene_runner.py`, `src/pacframework/core/registries/ink_event.py`, `src/pacframework/core/registries/cutscene.py`, `src/pacframework/core/registries/cutscene_handlers.py`, `src/pacframework/presentation/coordinators/narrative_coordinator.py`
