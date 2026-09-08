---
id: TASK-099
title: Cutscenes 2.0 - Cutscene Step Registry, Parallel/Sequential Flow Execution and State Machine Architecture
type: task
status: in_progress
task_type: REFACTORING
description: Modernize the cutscene system into Cutscenes 2.0 with a decoupled CutsceneStepRegistry, state-machine execution flow, and support for parallel/sequential step orchestration.
tags: [task, cutscenes, registry, state-machine, narrative, refactoring]
conversation_id: "ea90412b-c269-4408-a4b7-9bbcf93bee9d"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-099: Cutscenes 2.0 - Cutscene Step Registry, Parallel/Sequential Flow Execution and State Machine Architecture

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ea90412b-c269-4408-a4b7-9bbcf93bee9d`
  - **Design & Thought Log:** [TASK-099-thoughts.md](../../../scratch/TASK-099-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-099-logs.zip](./TASK-099-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Upgrade the cutscene execution engine from a hardcoded `match step:` sequence to **Cutscenes 2.0**:
1. **Modular CutsceneStepRegistry:** Decouple step handlers from `CutsceneRunner` into `pacframework.core.registries.cutscene` using the central registry architecture so game projects can define custom actions without modifying engine core.
2. **Parallel & Sequential Execution Flow:** Support composite steps (e.g., `SequentialGroup` and `ParallelGroup` where multiple characters move or camera zooms simultaneously while sound plays).
3. **State Machine Architecture:** Re-architect `CutsceneRunner` from an ad-hoc index-pointer to a clean State Machine (IDLE, RUNNING_STEPS, WAITING_FOR_ASYNC, PAUSED, COMPLETED).

### 2. Functional & Technical Acceptance Criteria
- [x] **`CutsceneStepRegistry` in `pacframework.core.registries.cutscene`:**
  - Base handler protocol `StepHandler[TStep]` with `execute(*, step: TStep, context: CutsceneContext) -> None`.
  - Registration mechanism `register_cutscene_step(step_type: str, handler: StepHandler)` and `@register_cutscene_step(...)` decorator.
  - Replaces the 8-case `match step:` in `cutscene_runner.py`.
- [x] **Parallel and Sequential Step Flows:**
  - Support `SequentialGroup` (`action: sequential`) and `ParallelGroup` (`action: parallel`) step definitions in scene schemas and runtime models.
  - Parallel steps complete when all child branches report completion.
  - Support explicit completion/wait flags for async steps (e.g. `camera_zoom` with `wait: true` to block execution until target zoom level is reached).
  - Support origin preservation / return movement (`store_origin` flag or `return_to_origin` / `restore_origin` step) for moving/patrolling entities interrupted by cutscenes.
- [x] **Reference Acceptance Scenario (Street Scene - Old Man Cutscene):**
  - Update `talk_to_old_man` in `demo_game/assets/data/scenes/room_street.yaml` to demonstrate Cutscenes 2.0 orchestration:
    1. **Parallel walk:** Old man and player walk simultaneously towards walkbox center (`[310, 55]` and `[345, 55]`), storing their pre-cutscene origins.
    2. **Parallel face:** Old man faces right, player faces left.
    3. **Serial action:** Camera zooms onto old man, dialogue triggers (`ink:npc_talk`), camera resets.
    4. **Parallel return:** Both characters walk back to their respective origin positions.
    5. **Serial resume:** Old man resumes his normal pingpong patrol movement.
- [x] **MovingEntity Controller Stack (`push_movement_controller` / `pop_movement_controller`):**
  - Equip `MovingEntity` with a controller stack `_controller_stack: list[MovementController]` to allow temporary overrides of autonomous behaviors (such as patrolling or idling) without destroying state.
  - `push_movement_controller(*, controller: MovementController)`: Preserves active controller on the stack and activates the new controller.
  - `pop_movement_controller() -> MovementController | None`: Restores the previous controller cleanly from the stack.
  - Step handlers (`walk_to`, `return_to_origin`, `pause_entity`) utilize the controller stack so entities can be commanded by cutscenes and deterministically restored upon completion or `resume_entity`.
- [x] **State Machine Lifecycle:**
  - Explicit cutscene state transitions (`IDLE` -> `RUNNING` -> `PAUSED` / `WAITING` -> `FINISHED`).
  - Safe cancel/skip support (`skip_cutscene()` or fast-forward).
- [x] **Schema & Asset Compatibility:**
  - Scene schema updated to support composite parallel cutscene blocks while maintaining JSON/YAML validation.
- [x] **Architecture Documentation Synchronization:**
  - Update `docs/product/architecture/registry.md` with `CutsceneStepRegistry` specification and usage examples.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Registry Location:** `pacframework.core.registries.cutscene` (singleton `cutscene_step_registry` and helper `register_cutscene_step`).
- **Registry Pattern:** `CutsceneStepRegistry` pre-populated with standard framework steps (`walk_to`, `pause`, `resume`, `face`, `dialog`, `zoom`, `reset_zoom`, `parallel`, `sequential`, `return_to_origin`).
- **Composite Pattern:** Composite steps implement the same execution interface as atomic steps (`execute` returns or manages completion handle).
- **Origin Tracking Context:** `CutsceneContext` maintains an origin map (`entity_origins: dict[str, Point]`) populated when `store_origin: true` or upon entity movement interruption, enabling deterministic return to prior path/patrol coordinates.
- **Controller Stack Pattern:**
  - `MovingEntity` maintains `_controller_stack: list[MovementController]`.
  - Calling `push_movement_controller(*, controller)` pauses/freezes prior behavior by stacking it and switches `self.movement_controller = controller`.
  - Calling `pop_movement_controller()` pops and restores the prior controller, seamlessly resuming patrol/autonomous behavior without losing waypoint progress.
  - `pause_entity` pushes a `StaticMovementController` (or pauses active controller); `resume_entity` pops it back.
  - `walk_to` / `return_to_origin` pushes a `DestinationMovementController` if current controller is non-navigable (e.g. `PatrolMovementController`), and pops back once the return movement finishes or cutscene ends.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed
- **`src/pacframework/core/narrative/cutscenes/models.py`:**
  - Added models `CutsceneStepParallel`, `CutsceneStepSequential`, `CutsceneStepReturnToOrigin`.
  - Enforced boolean predicate naming rule `CDE-PYT-015`: `is_origin_stored` (alias `store_origin`) and `should_wait` (alias `wait`).
  - Added recursive rebuild via `CutsceneStepParallel.model_rebuild()`.
- **`src/pacframework/core/scene/entities.py`:**
  - Implemented `_controller_stack: list[MovementController]`.
  - Added `push_movement_controller(*, controller: MovementController)` and `pop_movement_controller() -> MovementController | None`.
  - Updated `is_moving` to cleanly return `False` when `paused` is active.
- **`src/pacframework/core/registries/cutscene.py`:**
  - Implemented `CutsceneStepRegistry`, `StepExecutionResultModel`, and `StepHandlerProtocol` (with contravariant `TStep`).
  - Created global singleton `cutscene_step_registry` and decorator `register_cutscene_step`.
- **`src/pacframework/core/registries/cutscene_handlers.py`:**
  - Implemented modular handlers for `pause_entity`, `resume_entity`, `face_entity`, `walk_to`, `return_to_origin`, `camera_zoom`, `camera_reset`, `start_dialog`, `parallel`, `sequential`.
  - Integrated with `MovingEntity.push_movement_controller` / `pop_movement_controller`.
- **`src/pacframework/core/narrative/cutscene_runner.py`:**
  - Refactored `CutsceneRunner` into clean state machine (`IDLE`, `RUNNING_STEPS`, `WAITING_FOR_ASYNC`, `PAUSED`, `COMPLETED`).
  - Added async completion callback `_on_step_notified()`.
- **`data/schemas/scene.schema.json`:**
  - Updated cutscene step definitions schema to support parallel and sequential blocks with recursive definitions.
- **`demo_game/assets/data/scenes/room_street.yaml`:**
  - Updated reference cutscene `talk_to_old_man` to demonstrate parallel walk, parallel face, zoom, dialog, and parallel return to origin.
- **`docs/product/architecture/registry.md`:**
  - Documented `CutsceneStepRegistry`, handler protocol, and built-in steps.
- **`tests/functional/unit/pacframework/core/registries/test_cutscene.py`:**
  - Added unit tests covering registry, custom registration, handler branches, and the parallel/return-to-origin flow.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py`
  - Ruff Format Check (Framework): **PASSED**
  - Ruff Lint Check (Framework): **PASSED**
  - Pyright Type Check (Framework): **PASSED**
  - Pytest Functional (Framework): **PASSED** (303 passed)
  - Pytest Compliance (Framework): **PASSED** (48 passed, >90% coverage)
  - Demo Game Format, Lint, Pyright, Functional & Compliance: **PASSED**

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-099-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
