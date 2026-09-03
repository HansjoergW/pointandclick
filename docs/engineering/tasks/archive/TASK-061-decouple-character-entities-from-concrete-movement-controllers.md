---
id: TASK-061
title: Decouple Character Entities from Concrete Movement Controllers via Registry & Interfaces
type: task
status: completed
task_type: REFACTORING
description: "Decouple character entity classes (`PlayerCharacterEntity`, `MovingEntity`) in `src/pacframework/core/scene/entities.py` from statically importing and binding to concrete controller implementations (`."
tags: [task, refactoring, decouple, character, entities, from]
conversation_id: cc4043e3-ad2c-411f-9a2e-3dbf04d2505d
---

# TASK-061: Decouple Character Entities from Concrete Movement Controllers via Registry & Interfaces

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/registry.md](../../../../docs/product/architecture/registry.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cc4043e3-ad2c-411f-9a2e-3dbf04d2505d`
  - **Design & Thought Log:** [TASK-061-thoughts.md](../../../scratch/TASK-061-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-061-logs.zip](./TASK-061-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple character entity classes (`PlayerCharacterEntity`, `MovingEntity`) in `src/pacframework/core/scene/entities.py` from statically importing and binding to concrete controller implementations (`DestinationMovementController`). Promote `set_destination` and `on_arrival` to `MovingEntity` and `MovementController` respectively, and define the `NavigableMovementController` protocol so that all movable entities (player, NPCs, companions) can navigate towards target coordinates and execute arrival callbacks without any `isinstance(..., DestinationMovementController)` checking.

### 2. Functional & Technical Acceptance Criteria
- [ ] `src/pacframework/core/scene/entities.py` does not statically import any concrete movement controller classes (`DestinationMovementController`, `PatrolMovementController`, etc.).
- [ ] `MovementController` base class defines a standard `on_arrival: Callable[[], None] | None` property/attribute to allow uniform arrival reporting across any movement controller.
- [ ] `NavigableMovementController` protocol is defined with `@runtime_checkable` in `controllers/base.py`, exposing `set_destination(entity, target, walkbox, on_arrival)`.
- [ ] `MovingEntity` provides `set_destination(...)` and `on_arrival` properties delegating to its `movement_controller` when it satisfies `NavigableMovementController` or exposes `on_arrival`.
- [ ] `PlayerCharacterEntity` inherits `set_destination` and `on_arrival` cleanly from `MovingEntity`, accepts `movement_controller: MovementController | None = None` (defaulting dynamically via registry / factory), removing all redundant overrides.
- [ ] All existing player movement tests, pathfinding tests, NPC movement tests, and gameplay loop tests continue to pass with 100% compliance.
- [ ] `run_qa.py` passes all quality gates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Protocols & Base Abstractions (`src/pacframework/core/navigation/controllers/base.py`):**
  - Add `on_arrival` callback handling to `MovementController` base class (default `None`).
  - Add `@runtime_checkable class NavigableMovementController(Protocol)` with method `set_destination(self, entity: "MovingEntity", target: Point, walkbox: Polygon | None = None, on_arrival: Callable[[], None] | None = None) -> None`.
- **Moving Entity Architecture (`src/pacframework/core/scene/entities.py`):**
  - `MovingEntity` manages `on_arrival` property (delegates to `self.movement_controller.on_arrival` if supported) and implements `set_destination(...)` against `NavigableMovementController`.
  - `PlayerCharacterEntity` passes default `movement_controller` obtained dynamically via `movement_registry.create_component(...)` or default instance created without concrete static import in `entities.py`.
- **Entities Clean Boundary:**
  - `entities.py` imports only from `controllers.base` (protocols and base classes) and `movement_registry`. No concrete controller submodules (`destination.py`, `patrol.py`, etc.) are imported.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (ARC-GAM-004, ARC-LAY-004, ARC-LAY-005).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Movement Abstractions (`src/pacframework/core/navigation/controllers/base.py`)**
  - [MODIFY] Added `NavigableMovementController` protocol and standard `on_arrival` property handling on `MovementController`.
- [x] **Component: Character Entities (`src/pacframework/core/scene/entities.py`)**
  - [MODIFY] Moved `set_destination` and `on_arrival` to `MovingEntity` backed by `NavigableMovementController` protocol; removed static import of `DestinationMovementController`; `PlayerCharacterEntity` inherits navigation methods and resolves its default controller dynamically.

#### Test Code Changes
- [x] **Unit & Integration Tests (`tests/functional/unit/pacframework/core/scene/test_entities.py`)**
  - [MODIFY] Added `TestMovingEntity` tests verifying `set_destination` and `on_arrival` for navigable controllers and warning handling for static/non-navigable controllers.

### 3. Execution Log / Notes
- Successfully removed static coupling to `DestinationMovementController` from `src/pacframework/core/scene/entities.py`.
- Both `PlayerCharacterEntity` and any `MovingEntity` can now navigate to target coordinates via the protocol `NavigableMovementController`.

---

## III. QA (Quality Gate & Verification)

### 1. Automated Verification Checks
- [x] Ruff formatting: `poetry run ruff format --check src/ tests/` (PASSED)
- [x] Ruff linting: `poetry run ruff check src/ tests/` (PASSED)
- [x] Pyright type checking: `poetry run pyright src/ tests/` (PASSED)
- [x] Pytest execution: `poetry run python run_qa.py` (PASSED - 147 passed)

### 2. Test & Verification Output
```
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (147 passed)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90% -> 91.50%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

