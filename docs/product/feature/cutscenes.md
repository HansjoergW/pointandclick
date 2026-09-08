---
id: PRD-CUTSCENES-2-0
title: Cutscenes 2.0 - Flow Execution, Step Registry & Controller Stack
type: prd
status: approved
description: Product feature specification for Cutscenes 2.0 with decoupled CutsceneStepRegistry, parallel and sequential execution, entity controller stack, and state machine runner.
tags: [product, feature, cutscenes, narrative, registry, flow-orchestration]
---

# Cutscenes 2.0: Step Registry, Flow Orchestration & Entity Controller Stacking

## 1. Overview & Core Concept

In adventure games, storytelling often demands complex, synchronized choreographies: multiple characters moving together, camera zooms tracking action while ambient dialogue plays, and characters seamlessly leaving and resuming autonomous behaviors (e.g. background patrolling).

**Cutscenes 2.0** modernizes cutscene orchestration in `pacframework` from an ad-hoc linear step sequence into a modular, extensible, and state-machine-driven subsystem.

### Key Innovations in Cutscenes 2.0:
1. **Decoupled Step Registry (`CutsceneStepRegistry`):** Custom cutscene steps can be registered by game projects without modifying the core engine loop.
2. **Parallel & Sequential Composite Flows (`parallel` & `sequential`):** Allows declarative composition of concurrent and ordered steps with arbitrary nesting.
3. **Controller Stacking (`push_movement_controller` / `pop_movement_controller`):** Moving entities can temporarily override their autonomous behaviors (like patrolling) for a cutscene and deterministically resume them once the cutscene finishes.
4. **Origin Tracking & Restoration (`return_to_origin`):** Entities record where they came from before breaking off their patrol/path and can automatically walk back.
5. **Event-Driven State Machine (`CutsceneRunner`):** Robust state management (`IDLE`, `RUNNING_STEPS`, `WAITING_FOR_ASYNC`, `PAUSED`, `COMPLETED`) with direct event notifications for zero-frame delay transitions.

```mermaid
graph TD
    Trigger["Hotspot / Event / Scene Entry"] -->|"start_cutscene(id, steps)"| Runner["CutsceneRunner (State Machine)"]
    Runner -->|"execute_step()"| Registry["CutsceneStepRegistry"]
    
    subgraph Registry_Dispatches ["Step Handlers"]
        Registry -->|"parallel"| ParHandler["Parallel Step Handler"]
        Registry -->|"sequential"| SeqHandler["Sequential Step Handler"]
        Registry -->|"walk_to / return_to_origin"| WalkHandler["Movement Step Handler"]
        Registry -->|"camera_zoom / reset"| CamHandler["Camera Zoom Handler"]
        Registry -->|"start_dialog"| DialogHandler["Narrative / Dialog Handler"]
    end
    
    WalkHandler -->|"push_movement_controller()"| Entity["MovingEntity Controller Stack"]
    Entity -->|"arrival at target / origin"| Notify["context.notify_step_finished()"]
    Notify -->|"immediate wakeup"| Runner
```

---

## 2. Core Capabilities & Step Types

### 2.1 Composite Flow Orchestration

| Step Action | Parameter | Description |
| :--- | :--- | :--- |
| `parallel` | `steps: list[CutsceneStepModel]` | Executes all child steps simultaneously. Completes only when **all** child branches finish. |
| `sequential` | `steps: list[CutsceneStepModel]` | Executes child steps in strict order. Completes when the last step finishes. |

Composite steps can be nested arbitrarily: a `parallel` step can contain a `sequential` sequence (e.g., Character A waits and then turns, while Character B walks across the room).

### 2.2 Built-In Actions

| Step Action | Parameters | Description |
| :--- | :--- | :--- |
| `walk_to` | `entity_id`, `position`, `target`, `store_origin` | Orders entity to navigate to an absolute or relative destination. If `store_origin: true`, current position is preserved. |
| `return_to_origin` | `entity_id` | Commands entity to navigate back to its stored pre-cutscene coordinate and pops its controller stack upon arrival. |
| `face_entity` | `entity_id`, `direction` | Instantly turns an entity towards a cardinal direction (`left`, `right`, `up`, `down`). |
| `pause_entity` | `entity_id` | Pauses an entity's movement by pushing a `StaticMovementController` onto its controller stack. |
| `resume_entity` | `entity_id` | Pops the static controller, restoring the entity's prior autonomous behavior. |
| `camera_zoom` | `zoom`, `duration`, `target_entity_id`, `wait` | Interpolates camera zoom level and centers on a target entity. |
| `camera_reset` | `duration`, `wait` | Resets camera zoom back to 1.0. |
| `start_dialog` | `dialog`, `speaker` | Launches a dialog line or triggers an Ink narrative knot. Blocks until dialogue advances. |

---

## 3. Entity Movement Controller Stacking

Prior to Cutscenes 2.0, pausing an entity froze its update loop via a boolean `paused` flag, making it impossible for a cutscene to command that entity to walk elsewhere without breaking its state.

`MovingEntity` now features a **Controller Stack**:
- `entity.push_movement_controller(controller=new_ctrl)`: Pushes the active controller (e.g. `PatrolMovementController`) onto `_controller_stack` and activates `new_ctrl` (e.g. `DestinationMovementController`).
- `entity.pop_movement_controller()`: Restores the previous controller, resuming patrol waypoints, loops, or pingpong states from the exact point of interruption.

```mermaid
sequenceDiagram
    participant Scene as Scene Patrol Loop
    participant Entity as MovingEntity (old_man)
    participant Cutscene as CutsceneRunner

    Scene->>Entity: update() (Patrolling between [380, 50] and [420, 50])
    Note over Cutscene: Player talks to old_man
    Cutscene->>Entity: walk_to(position=[310, 55], store_origin=True)
    Entity->>Entity: push_movement_controller(DestinationMovementController)
    Entity->>Entity: Stores origin [400, 50]
    Cutscene->>Entity: update() (Walking towards [310, 55])
    Note over Cutscene: Dialog & Camera Zoom
    Cutscene->>Entity: return_to_origin()
    Cutscene->>Entity: update() (Walking towards [400, 50])
    Entity->>Entity: on_arrival() -> pop_movement_controller()
    Scene->>Entity: update() (Patrol resumes towards [380, 50])
```

---

## 4. Reference Cutscene Example (YAML Definition)

The street scene (`demo_game/assets/data/scenes/room_street.yaml`) demonstrates full Cutscenes 2.0 orchestration:

```yaml
cutscenes:
  talk_to_old_man:
    # 1. Old man and player walk simultaneously towards center
    - action: parallel
      steps:
        - action: walk_to
          entity_id: old_man
          target: absolute
          position: [310, 55]
          store_origin: true
        - action: walk_to
          entity_id: player
          target: absolute
          position: [345, 55]
          store_origin: true

    # 2. Both turn to face each other simultaneously
    - action: parallel
      steps:
        - action: face_entity
          entity_id: old_man
          direction: right
        - action: face_entity
          entity_id: player
          direction: left

    # 3. Camera zooms in on the old man
    - action: camera_zoom
      zoom: 1.4
      duration: 0.8
      target_entity_id: old_man

    # 4. Dialogue interaction via Ink
    - action: start_dialog
      dialog: ink:npc_talk
      speaker: Alter Mann

    # 5. Camera resets to normal view
    - action: camera_reset
      duration: 0.6

    # 6. Both characters walk back to their starting origins in parallel
    - action: parallel
      steps:
        - action: return_to_origin
          entity_id: old_man
        - action: return_to_origin
          entity_id: player
    # Upon arrival at origin, old_man's PatrolMovementController automatically resumes.
```

---

## 5. Extensibility: Registering Custom Cutscene Steps

Game developers can implement custom actions (e.g. playing screen shakes, particle effects, or specialized animations) without engine modifications:

```python
from typing import Literal
from pydantic import BaseModel, Field
from pacframework.core.registries.cutscene import (
    CutsceneContext,
    StepExecutionResultModel,
    register_cutscene_step,
)


# 1. Define Pydantic Step Model
class CutsceneStepScreenShake(BaseModel):
    action: Literal["screen_shake"]
    intensity: float = Field(default=5.0)
    duration: float = Field(default=0.5)


# 2. Register Step Handler
@register_cutscene_step(action="screen_shake")
def handle_screen_shake(
    *, step: CutsceneStepScreenShake, context: CutsceneContext
) -> StepExecutionResultModel:
    camera = context.camera_resolver
    if camera and hasattr(camera, "shake"):
        camera.shake(intensity=step.intensity, duration=step.duration)
    return StepExecutionResultModel(is_complete=True)
```
