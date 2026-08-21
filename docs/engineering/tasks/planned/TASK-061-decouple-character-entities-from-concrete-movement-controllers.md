# TASK-061: Decouple Character Entities from Concrete Movement Controllers via Registry & Interfaces

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): [docs/product/architecture/registry.md](../../../../docs/product/architecture/registry.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `64bba4d3-78f4-4a92-883f-2c2d3376f44f`
  - **Design & Thought Log:** [TASK-061-thoughts.md](../../../scratch/TASK-061-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-061-logs.zip](./TASK-061-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple character entity classes (`PlayerCharacter`, `SceneryCharacter`, `MovingEntity`) in `src/pacframework/core/scene/entities.py` from statically importing and binding to concrete controller implementations (`DestinationMovementController`, `PatrolMovementController`). Character entities should rely strictly on abstract interfaces / protocols (e.g. `Navigable`, `Patrollable`, or `MovementController`) and obtain or instantiate their default controllers dynamically via the `movement_registry`.

### 2. Functional & Technical Acceptance Criteria
- [ ] `src/pacframework/core/scene/entities.py` does not statically import any concrete movement controller classes (e.g. `DestinationMovementController`, `PatrolMovementController`).
- [ ] `PlayerCharacter` receives its destination-capable movement controller dynamically via `movement_registry.create(...)` or via constructor dependency injection typed against a protocol/interface (e.g., `DestinationCapableMovementController` or method contract `set_destination`).
- [ ] `SceneryCharacter` receives its patrol-capable movement controller dynamically via `movement_registry.create(...)` or dependency injection typed against `MovementController`, removing hardcoded subclass checking.
- [ ] `MovingEntity` uses polymorphism and abstract `MovementController` interface methods rather than `isinstance(...)` checks for specific controller types.
- [ ] All existing player movement tests, pathfinding tests, NPC movement tests, and gameplay loop tests continue to pass with 100% compliance.
- [ ] `run_qa.py` passes all quality gates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface Segregation / Protocols:**
  - Define movement capability interfaces/protocols in `src/pacframework/core/navigation/controllers/base.py` (e.g. `DestinationControllerProtocol` exposing `set_destination(entity, target, walkbox, on_arrival)` and `on_arrival: Callable | None`).
- **Dynamic Controller Resolution:**
  - `PlayerCharacter` initializes its controller using `movement_registry.create_by_type("destination")` (or passes default `movement_controller: MovementController | None = None`).
  - `SceneryCharacter` initializes its controller using `movement_registry.create_by_type("patrol", waypoints=patrol_path, mode=patrol_mode)` or receives the controller as a parameter.
- **Entities Clean Boundary:**
  - `entities.py` imports only from `controllers.base` (protocols/abstract base classes) and `movement_registry`, never from concrete controller submodules (`destination.py`, `patrol.py`, etc.).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines (ARC-GAM-004, ARC-LAY-004, ARC-LAY-005).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Movement Abstractions (`src/pacframework/core/navigation/controllers/base.py`)**
  - [MODIFY] Add capability protocols/interfaces if needed.
- [ ] **Component: Character Entities (`src/pacframework/core/scene/entities.py`)**
  - [MODIFY] Replace static concrete controller imports with registry instantiation and protocol checks.

#### Test Code Changes
- [ ] **Unit Tests**
  - [MODIFY] Verify entity movement tests with mocked and dynamic controllers.

### 3. Execution Log / Notes
- To be recorded during implementation.

---

## III. QA (Quality Gate & Verification)

### 1. Automated Verification Checks
- [ ] Ruff formatting: `poetry run ruff format --check src/ tests/`
- [ ] Ruff linting: `poetry run ruff check src/ tests/`
- [ ] Pyright type checking: `poetry run pyright src/ tests/`
- [ ] Pytest execution: `poetry run python run_qa.py`
