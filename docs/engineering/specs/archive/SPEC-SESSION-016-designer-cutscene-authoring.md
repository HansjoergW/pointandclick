---
id: SPEC-SESSION-016
title: "Designer Cutscene Authoring & ActionList Editing"
status: completed
created: 2026-12-04
conversation_id: 9671dea9-b241-4fba-8c8b-48e0cfa43dcd
target_specs:
  - SPEC-DSN-CUTSCENE-EDITOR
  - SPEC-FW-NARRATIVE-CUTSCENES
---

# SPEC-SESSION-016: Designer Cutscene Authoring & ActionList Editing

## 1. Session Goal
Define the architecture, UX, data model integration, and constraints for authoring and editing **Cutscenes** (`ActionList` sequences) inside `pacdesigner`, aligned with the existing runtime capabilities in [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) (`F-FW-NARRATIVE-CUTSCENES-005`).

## 2. Baseline Context (Framework Capabilities)
`pacframework` already provides headless declarative cutscene execution via `CutsceneRunner` and `CutsceneStepRegistry`:
- **Built-in Step Types:**
  - Entity choreography: `walk_to`, `return_to_origin`, `face_entity`, `pause_entity`, `resume_entity`
  - Camera framing: `camera_zoom`, `camera_reset`
  - Narrative / UI: `start_dialog`
  - Composite blocks: `parallel`, `sequential`
- **Extensibility:** Custom game-specific step types via `CutsceneStepRegistry`.
- **Triggering:** Hotspots/interactions can trigger `cutscene:<id>` sequences.

## 3. Captured Requirements & Decisions
- **Scope:** Always scene-scoped (`SceneModel.cutscenes` + `SceneModel.initial_cutscene` in `room_*.yaml`).
- **Nesting:** Arbitrary nesting of `parallel` and `sequential` composite blocks must be supported.
- **Action & Entity Selection:** Authors must be able to pick from available step actions and existing scene entities/objects (plus `player`), camera actions (`camera_zoom`, `camera_reset`), and dialogue (`start_dialog`).
- **Canvas Visualization & Editing:** Spatial steps (e.g., `walk_to` absolute/relative targets, `camera_zoom` framing) must be visualized and editable on the Designer canvas (`GuidePane` / `EditorPane`).
- **Playback / Preview:** Full runtime playback is handled via the normal `DSN-PREVIEW-RUNNER` (with scene/cutscene configuration), complemented by a lightweight in-editor preview for visual choreography steps.

## 4. Open Design Decisions (Options)
1. **UI Layout & Hierarchy Integration:**
   - **Option A (Tree + Inspector):** Represent cutscenes and their nested `parallel`/`sequential`/leaf steps directly as nodes in `DSN-HIERARCHY`, editing parameters in `DSN-INSPECTOR`.
   - **Option B (Tree + Cutscene Sequencer Panel + Inspector):** List cutscenes under `Cutscenes` in `DSN-HIERARCHY`; open a dedicated Cutscene Sequencer panel/dock for nested step authoring & playback controls, while `DSN-INSPECTOR` edits the selected step's properties.
2. **In-Editor Preview Scope:**
   - **Option A (Animated Canvas Choreography Preview):** Play/scrub movement (`walk_to`), facing, and `camera_zoom` directly on `GamePane`/`GuidePane` in `pacdesigner` (skipping/stubbing Ink dialogue), with full runtime playback in `DSN-PREVIEW-RUNNER`.
   - **Option B (Static Step Ghosting + Full Preview Runner):** Render static ghosts/gizmos on the canvas for the selected step only; delegate all animated playback to `DSN-PREVIEW-RUNNER`.
3. **Animation Step Support (`play_animation`):**
   - `FW-NARRATIVE-CUTSCENES` (`models.py`) currently has no `play_animation` step. Decide whether to add `play_animation` to `FW-NARRATIVE-CUTSCENES` or defer it.
4. **Custom Step Types:** Should `pacdesigner` restrict to built-in steps or also support generic key-value editing for custom `CutsceneStepRegistry` steps?

## 5. Progress Log
- **2026-12-04:** Initialized `SPEC-SESSION-016` in `docs/engineering/specs/active/`.
- **2026-12-04:** Captured requirements and user decisions (Option B: Tree + Cutscene Sequencer Dock + Inspector; Option A: Animated Canvas Choreography Preview + `DSN-PREVIEW-RUNNER`; `play_animation` step included in `FW-NARRATIVE-CUTSCENES`; custom step fallback specified as deferred).
- **2026-12-04:** Created [DSN-CUTSCENE-EDITOR.md](../../../product/specs/dsn/DSN-CUTSCENE-EDITOR.md) (`F-DSN-CUTSCENE-EDITOR-001` through `006`, all `DEFINED`) and added `F-FW-NARRATIVE-CUTSCENES-005-C-005` (`play_animation`, `DEFINED`) to [FW-NARRATIVE-CUTSCENES.md](../../../product/specs/fw/FW-NARRATIVE-CUTSCENES.md) with verified SHA-256 hashes.
- **2026-12-04:** Completed `/review-spec`: aligned `camera_zoom` to `target_entity_id`, added `wait` (`duration: float >= 0`) and explicit `play_animation` contract (`loop`, `wait`), added `store_origin` / `wait` inspector fields, chained `walk_to` path visualization + bidirectional selection, `Walkbox` A* pathfinding + auto-advancing `start_dialog` callouts in preview, and atomic reference sync + inline validation badges.
- **Next:** Run `/finalize-spec-session SPEC-SESSION-016` when ready to close and archive the session.
