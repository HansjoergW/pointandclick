---
id: UC-<CTX>-000
title: usecase_template
type: usecase
status: approved
description: "Template for End-to-End Use Cases with Action-State DSL across dsn, fw, and game contexts."
subsystem: pacdesigner # or pacframework | demo_game
category: CANVAS_GEOMETRY_AND_TOOLS
actor: Game Designer # dsn: Game Designer | fw: Player, Game Developer, CLI User | game: Player
tags: [usecase, template, e2e]
traceability:
  test_file: tests/functional/e2e/pacdesigner/test_e2e_walkbox_manipulation.py
  test_marker: UC-<CTX>-000
---

# UC-<CTX>-[ID]: [Use Case Title]

## Metadata
- **Category:**
  - `dsn`: `[PROJECT_AND_SCENE_LIFECYCLE | SCENE_HIERARCHY_TREE | CANVAS_GEOMETRY_AND_TOOLS | ENTITY_AND_HOTSPOT_AUTHORING | PROPERTY_INSPECTORS_AND_LIFECYCLE | UNDO_REDO_COMMANDS | SIMULATION_AND_PREVIEW]`
  - `fw`: `[ENGINE_BOOTSTRAP_AND_SDK | SCENE_RENDERING_AND_CAMERA | NAVIGATION_AND_MOVEMENT | INTERACTION_AND_INVENTORY | NARRATIVE_AND_CUTSCENES | UI_AND_HUD | AUDIO_AND_MIXING | SAVEGAME_AND_I18N | DEVELOPER_CLI]`
  - `game`: `[WORLD_SHOWCASE | PLAYFLOW_SHOWCASE]`
- **Subsystem:** `pacdesigner | pacframework | demo_game`
- **Actor:** `Game Designer | Player | Game Developer | CLI User`
- **Status:** `DRAFT | APPROVED | DEPRECATED`
- **Spec Coverage SSOT:** Mapped with verified 5-char Spec hashes in `docs/product/usecases/<context>/e2e_coverage.yaml` (do not duplicate Spec IDs in Use Case frontmatter).

---

## 1. Context & Preconditions
- **Initial State / Fixture:** [dsn: DocumentContext + scene | fw (Player): SyntheticGameFixture + starting scene + initial items/flags | fw (Game Developer): Sandbox dir + PACGameConfig + builder hooks | fw (CLI): Sandbox project dir]
- **Active Tool / Runtime Mode:** [dsn: Active Canvas Tool & Selection | fw: Offscreen/Headless or Headed Arcade runtime (`HeadlessAudioDriver`) | CLI runner]

---

## 2. Declarative Workflow Steps (Action-State DSL)

> Use a single table for linear flows, or split complex multi-flow use cases into `### Scenario A: ...`, `### Scenario B: ...` subsections, each with its own compact table.
> DSL Action names are intent-level commands (they do not need to match Python driver method names verbatim).

### Scenario A: [Primary Workflow Name]

| Step | Action (DSL Command) | Parameters / Target | Expected UI & State Effect |
| :--- | :--- | :--- | :--- |
| 1 | `[action_name]` | `[param_key=value]` | [Immediate observable visual change & state change] |
| 2 | `[action_name]` | `[param_key=value]` | [Command pushed, dirty state updated, signals emitted] |

---

## 3. Boundary & Error Scenarios
- [Scenario 1: e.g. Dragging handles beyond scene boundaries is clamped cleanly]
- [Scenario 2: e.g. Rapid successive undo invocations do not corrupt polygon topology]
