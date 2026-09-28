---
id: TASK-139
title: Eliminate Problematic Isinstance Type-Dispatching in Renderers, Movement Configs, and Cutscenes
type: task
status: planned
task_type: REFACTORING
description: Replace problematic isinstance type-dispatching with polymorphic interfaces and protocols across Movement Models (spawn resolution), Cutscene Entities (movement control), and Scene Renderers (update and entity lifecycle).
tags: [task, refactoring, polymorphism, interfaces, protocols, isinstance, clean-code, ocp]
conversation_id: "74a92c96-8973-42d3-a9aa-5da1f95b3fc0"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-139: Eliminate Problematic Isinstance Type-Dispatching in Renderers, Movement Configs, and Cutscenes

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `74a92c96-8973-42d3-a9aa-5da1f95b3fc0`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-139-logs.zip](./TASK-139-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Multiple modules currently violate the Open-Closed Principle (OCP) by inspecting concrete subclass types using `isinstance` branches rather than delegating behavior polymorphically:
1. `AnimatedSprite` and `MovingImage` manually inspect `PatrolMovementConfig`, `EllipseMovementConfig`, etc., to resolve spawn positions and offsets.
2. Cutscene handlers inspect whether an entity is a concrete `MovingEntity` or has a `NavigableMovementController` instead of interacting with a capability protocol on the entity.
3. `SceneSection` queries `isinstance(renderer, Updatable)` and `isinstance(renderer, BaseDrawable)` on every frame or transition instead of utilizing a unified drawable protocol with default methods.

The goal is to eliminate these three problematic `isinstance` hotspots by introducing polymorphic interfaces/protocols with clean default implementations.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Case A (Movement Models):**
  - Movement configuration models provide a polymorphic method `get_initial_spawn_position() -> Point` and property `render_y_offset -> float`.
  - `AnimatedSprite` and `MovingImage` eliminate all `isinstance(movement_model, ...)` checks in `_resolve_spawn_position` and y-offset calculation.
- [ ] **Case B (Cutscene Entities & Movement Control):**
  - Entity capability protocols/interfaces (or methods on `GameEntity` / `MovingEntity`) encapsulate pausing, resuming, and navigation.
  - Cutscene step handlers (`pause_entity`, `resume_entity`, `move_entity`) invoke entity capability methods directly without `isinstance(entity, MovingEntity)` or `isinstance(controller, NavigableMovementController)` branching.
- [ ] **Case C (Scene Renderers & Scenery Lifecycle):**
  - A unified `SceneryDrawableProtocol` or base interface defines `update(delta_time: float) -> None` (default no-op) and `ensure_entity() -> None` (default no-op).
  - `SceneSection.update` and `SceneSection._re_register_cached_entities` iterate over renderers without checking `isinstance(renderer, Updatable)` or `isinstance(renderer, BaseDrawable)`.
- [ ] All functional tests and QA verification (`poetry run python run_qa.py`) pass with 100% compliance.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages (WPs)

- **WP1: Movement Configuration Polymorphism (Case A)**
  - Define polymorphic interface on movement models:
    - `PatrolMovementConfig.get_initial_spawn_position() -> Point`
    - `EllipseMovementConfig.get_initial_spawn_position() -> Point`
    - `StationaryMovementConfig.get_initial_spawn_position() -> Point`
    - `DestinationMovementConfig.get_initial_spawn_position() -> Point`
    - Base fallback: returns `Point(x=0.0, y=0.0)`.
    - `render_y_offset` defined across all movement configs (default `0.0`, overridden in `EllipseMovementConfig`).
  - Source files:
    - `src/pacframework/core/navigation/movement_models.py`
    - `src/pacframework/rendering/drawables/animated_sprite.py`
    - `src/pacframework/rendering/drawables/moving_image.py`
  - Tests:
    - `tests/functional/unit/pacframework/rendering/`
    - `tests/functional/unit/pacframework/core/navigation/`

- **WP2: Cutscene Entity Capability Abstraction (Case B)**
  - Introduce capability protocol or canonical methods on entity hierarchy (`pause_movement()`, `resume_movement()`, `navigate_to(...)`):
    - Default implementations on base `GameEntity` handle no-ops or log cleanly.
    - `MovingEntity` implements stack management and navigation dispatch polymorphically.
  - Source files:
    - `src/pacframework/core/scene/entities.py`
    - `src/pacframework/core/registries/cutscene_handlers.py`
  - Tests:
    - `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`
    - `tests/functional/unit/pacframework/core/scene/`

- **WP3: Unified Scenery Drawable Protocol (Case C)**
  - Unify scenery renderer contracts via `SceneryDrawableProtocol` or `BaseDrawable`:
    - Ensure `update(self, *, delta_time: float) -> None: pass` is present across all drawables.
    - Ensure `ensure_entity(self) -> None: pass` is present across all drawables.
  - Remove dynamic type filtering in `SceneSection`:
    - `SceneSection.update()` directly invokes `renderer.update(delta_time=delta_time)`.
    - `SceneSection._re_register_cached_entities()` directly invokes `renderer.ensure_entity()`.
  - Source files:
    - `src/pacframework/rendering/drawables/base.py`
    - `src/pacframework/presentation/ui/scene_section.py`
  - Tests:
    - `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

- **WP4: QA Gate & Full Regression**
  - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Movement Models & Drawables (WP1)**
  - [MODIFY] `src/pacframework/core/navigation/movement_models.py`
  - [MODIFY] `src/pacframework/rendering/drawables/animated_sprite.py`
  - [MODIFY] `src/pacframework/rendering/drawables/moving_image.py`
- [ ] **Component: Cutscene Handlers & Entities (WP2)**
  - [MODIFY] `src/pacframework/core/scene/entities.py`
  - [MODIFY] `src/pacframework/core/registries/cutscene_handlers.py`
- [ ] **Component: Scenery Renderers & SceneSection (WP3)**
  - [MODIFY] `src/pacframework/rendering/drawables/base.py`
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Tests**
  - [MODIFY/NEW] `tests/functional/unit/pacframework/rendering/...`
  - [MODIFY/NEW] `tests/functional/unit/pacframework/core/registries/test_cutscene_handlers.py`
  - [MODIFY/NEW] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/`
- [ ] **Static Code Analysis:** `poetry run ruff check .` and `poetry run pyright`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] No ad-hoc `isinstance` branches in business or presentation flow.
- [ ] Interfaces/protocols provide safe default implementations (no crashes on unhandled types).
- [ ] Test coverage meets threshold (>90%).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-139-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
