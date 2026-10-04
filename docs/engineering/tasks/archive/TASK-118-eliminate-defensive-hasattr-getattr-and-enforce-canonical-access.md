---
id: TASK-118
title: Eliminate Defensive hasattr and getattr Calls and Enforce Canonical Access
type: task
status: active
task_type: HARNESS_OPTIMIZATION
description: Eliminate defensive dynamic checks using hasattr and getattr across src/, extend rule CDE-PYT-009 with automated compliance checks, and enforce explicit canonical object contracts.
tags: [task, refactoring, code-quality, compliance, clean-code, backwards-compatibility]
conversation_id: "a08546a2-05c9-472c-b856-1d31871ce3e5"
references:
  requirement: null
  bug_report: null
  adr: docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-118: Eliminate Defensive hasattr and getattr Calls and Enforce Canonical Access

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - Preceding Tasks: 
    - [docs/engineering/tasks/planned/TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md](./TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md)
    - [docs/engineering/tasks/planned/TASK-117-strict-context-typing-and-eliminate-untyped-any.md](./TASK-117-strict-context-typing-and-eliminate-untyped-any.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0da6474-82af-4c7f-beeb-257d58355714`
  - **Design & Thought Log:** [TASK-118-thoughts.md](../../../scratch/TASK-118-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-118-logs.zip](./TASK-118-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal & Alignment with TASK-115 & TASK-117
Following **TASK-115** (Event-Driven Action Architecture removing view facades) and **TASK-117** (Strict typing of Context Protocols without `Any`), all runtime context protocols and domain subsystems operate on explicit, static type contracts.

Historically throughout `src/pacframework/`, defensive dynamic checks using `hasattr(...)` and `getattr(...)` were introduced to allow partially initialized objects, view facades, or out-of-date test mocks to pass without error. This masks design contract violations, bypasses static type checking, and creates hidden legacy/backwards-compatibility shims inside production code.

The goal of this task is:
1. **Governance & Standards:**
   - Embed the strict prohibition of defensive `hasattr`/`getattr` checks across all governance levels:
     - In `.agents/AGENTS.md` (Section 6: Code Style & Quality -> "No Defensive Fallbacks").
     - In `.agents/skills/create-task/SKILL.md` (Mandatory Task Guardrails template).
     - In `.agents/skills/implement-python-logic/SKILL.md` (Implementation Step 4: Strict Typings & Object Contracts).
     - In `docs/engineering/guidelines/code/python_coding_guideline.md` (Rule `CDE-PYT-009`, Checkpoint `CDE-PYT-009-C-02`).
2. **Automated Compliance Verification:**
   - Implement automated AST-based compliance checks in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (`@pytest.mark.compliance("CDE-PYT-009-C-02")`) to enforce zero `hasattr`/`getattr` calls in production code under `src/`.
3. **Eliminate Defensive Checks Block-by-Block:**
   - **Block 1: Scene & Navigation Controllers / Entities:**
     - `src/pacframework/core/scene/entities.py`
     - `src/pacframework/core/scene/scene_manager.py`
     - `src/pacframework/core/navigation/controllers/base.py` (Add `resume_movement()`)
     - `src/pacframework/core/navigation/controllers/destination.py`
     - `src/pacframework/core/navigation/controllers/ellipse.py`
     - `src/pacframework/core/navigation/controllers/patrol.py`
   - **Block 2: Presentation Coordinators, UI & Builders:**
     - `src/pacframework/presentation/camera_controller.py` (Introduce `PositionalTarget` protocol)
     - `src/pacframework/presentation/coordinators/audio_coordinator.py`
     - `src/pacframework/presentation/coordinators/interaction_coordinator.py`
     - `src/pacframework/presentation/coordinators/narrative_coordinator.py`
     - `src/pacframework/presentation/coordinators/save_load_coordinator.py`
     - `src/pacframework/presentation/coordinators/scene_coordinator.py`
     - `src/pacframework/presentation/ui/manager.py`
     - `src/pacframework/presentation/ui/hud_visibility_controller.py` (Canonical `bar_height` access or UI Protocol)
     - `src/pacframework/presentation/ui/scene_section.py`
     - `src/pacframework/presentation/commands/gameplay_control_commands.py`
     - `src/pacframework/builder/environment_builder.py` (Canonical access to config fields and dialog UI visibility)
     - Note: In `PACGameplayView`, obsolete duck-typing fallback properties (such as `change_scene` and `dialog_ui` shims) have already been removed in TASK-115.
   - **Block 3: Rendering & Drawables:**
     - `src/pacframework/rendering/drawables/base.py` (Conform to `Drawable`: `ensure_entity()`, `position`)
     - `src/pacframework/rendering/drawables/animated_sprite.py`
     - `src/pacframework/rendering/drawables/moving_image.py`
     - `src/pacframework/rendering/drawables/player.py`
     - `src/pacframework/rendering/drawables/static_image.py`
     - `src/pacframework/rendering/entity_sprite_renderer.py`
   - **Block 4: Core Registries & Event Infrastructure:**
     - `src/pacframework/core/events/bus.py` (Replace `getattr(handler, "__name__")` via callable introspection helper `get_callable_name(handler)`)
     - `src/pacframework/core/registries/cutscene_handlers.py` (Eliminate dynamic waypoint/patrol duck-typing on controller)
     - `src/pacframework/core/registries/ink_event.py` (Ensure `AudioSubsystem` has explicit `trigger_ducking()` method, removing `hasattr`)
     - `src/pacframework/core/registries/registry.py` (Canonical config and factory contract resolution)
4. **Test Fixtures & Mocks:**
   - Update unit and functional test fixtures to supply complete, canonical objects satisfying canonical protocols.

---

### 2. Functional & Technical Acceptance Criteria
- [ ] `.agents/AGENTS.md` and related skills include explicit prohibition of defensive `hasattr`/`getattr` calls.
- [ ] Rule `CDE-PYT-009` in `docs/engineering/guidelines/code/python_coding_guideline.md` contains checkpoint `CDE-PYT-009-C-02`.
- [ ] Compliance test `test_no_defensive_hasattr_getattr` passes with 0 violations across all files in `src/`.
- [ ] Full project verification suite passes (`poetry run python run_qa.py`) with 0 errors and >=90% test coverage.

---

### 3. Relevant Guidelines & Compliance Markers
- [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - `CDE-PYT-009`: No Backwards Compatibility Shims or Legacy Aliases (Checkpoint `CDE-PYT-009-C-02`).
  - `CDE-TST-005`: Test Coverage Thresholds (>=90% total coverage).
  - `ARC-LAY-009`: Event-Driven Inter-Subsystem Communication.

---

### 4. Implementation Details & Reference Code

#### Guideline Checkpoint Definition
```markdown
### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-009-C-02 | Verify that production code in src/ does not use hasattr or getattr calls for defensive attribute checks. | Test | `tests/compliance/code/test_no_backwards_compatibility_shims.py::test_no_defensive_hasattr_getattr` |
```

#### AST Compliance Visitor Pattern
```python
class DefensiveAttributeAccessVisitor(ast.NodeVisitor):
    """AST visitor to detect hasattr and getattr calls in production code."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in ("hasattr", "getattr"):
            func_name = node.func.id
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Defensive '{func_name}' call is forbidden under CDE-PYT-009. "
                "Use canonical attribute access and strict object contracts instead."
            )
        self.generic_visit(node)
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Governance & Compliance Check
- [x] Update `.agents/AGENTS.md` with No Defensive Fallbacks rule.
- [x] Update `.agents/skills/create-task/SKILL.md` template guardrails.
- [x] Update `.agents/skills/implement-python-logic/SKILL.md` step 4.
- [x] Update `docs/engineering/guidelines/code/python_coding_guideline.md` with `CDE-PYT-009-C-02`.
- [x] Implement `test_no_defensive_hasattr_getattr` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.

#### Phase 2: Source Code Refactoring (Defensive Attribute Elimination)
- [x] Block 1: Scene & Navigation Controllers / Entities (Committed: `d5eefe7`)
- [x] Block 2: Presentation Coordinators, UI & Builders (Committed: `92e3940`)
- [x] Block 3: Rendering & Drawables (Committed: `9ac2261`)
- [x] Block 4: Core Registries & Event Infrastructure (Completed: `test_no_defensive_hasattr_getattr` passes with 0 violations)

#### Phase 3: QA Gate Resolution & Contract Harmonization
- [x] **Phase 3 - Sub-Block A: Static Analysis & Code Style Fixes**
  - [x] Fix eager string conversions in `src/pacframework/core/events/bus.py` (lines 58, 125).
  - [x] Fix empty method in abstract base class `MovementController.resume_movement` in `src/pacframework/core/navigation/controllers/base.py`.
- [x] **Phase 3 - Sub-Block B: Data Model Hierarchy Harmonization**
  - [x] Harmonize `drawbox` declaration in `StaticImageDrawingModel` (`src/pacframework/rendering/drawables/static_image.py`) with `DrawingBaseModel` to resolve Pyright `reportIncompatibleVariableOverride`.
  - [x] Expose `position` property in `Drawable` protocol in `src/pacframework/core/navigation/geometry.py` to satisfy `audio_coordinator.py` position querying.
- [x] **Phase 3 - Sub-Block C: Coordinator & View Contract Harmonization**
  - [x] Resolve `PACGameplayView.__init__` type assignments for `save_load_dialog` and `dialog_ui` (define clean handling for views where specific dialog UI elements might not be present in `ui_manager`).
- [x] **Phase 3 - Sub-Block D: SceneSection & Integration Test Fixture Alignment**
  - [x] Pass required canonical dependencies (`player`, `camera_controller`, `event_bus`) to `SceneSection` test fixtures across functional and integration tests.
  - [x] Fix failing tests in `tests/functional/integration/`, `tests/functional/rendering/test_parallax_layering.py`, and `tests/functional/presentation/test_camera_zoom_effects.py`.
- [x] **Phase 3 - Sub-Block E: Final Verification Gate**
  - [x] Run full project verification suite (`poetry run python run_qa.py`) with all checks passing (Ruff, Pyright, Pytest coverage >= 90%).

### 3. Execution Log / Notes
- **Phase 1 Complete:**
  - Added non-negotiable guardrail forbidding defensive `hasattr`/`getattr` calls in `.agents/AGENTS.md`, `.agents/skills/create-task/SKILL.md`, and `.agents/skills/implement-python-logic/SKILL.md`.
  - Added formal guideline checkpoint `CDE-PYT-009-C-02` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Implemented AST-based compliance test `test_no_defensive_hasattr_getattr` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.
  - Verified that `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py -k test_no_defensive_hasattr_getattr` caught all 94 occurrences across `src/pacframework/`.
- **Phase 2 - Block 1 Complete (Scene & Navigation Controllers / Entities):**
  - Updated `Entity` base class in `entities.py`: declared `render_y_offset: float = 0.0` and canonical `current_scale` property. Eliminated `getattr` calls in `get_relative_bounding_box()`.
  - Updated `MovingEntity.on_arrival`: directly delegates to `self.movement_controller.on_arrival` without `hasattr`/`getattr`.
  - Updated `MovementController`: added base contract method `resume_movement()`, implemented in `PatrolMovementController`.
  - Updated `DestinationMovementController`, `EllipseMovementController`, and `PatrolMovementController`: replaced `getattr(entity, "current_scale", ...)` with canonical `entity.current_scale`.
  - Updated `DrawingBaseModel` in `drawings.py`: added canonical `drawbox` and `ground_offset` fields. Added `enabled` field to `HotspotModel`.
  - Updated `SceneManager` in `scene_manager.py`: strictly typed `entities` dict to `Entity`, eliminated all `hasattr`/`getattr` calls in `_check_entity_bbox_hit()` and `get_active_obstacles()`.
  - Updated `test_scene_manager.py` fixture to register canonical `Entity` instance instead of untyped `Mock`.
- **Phase 2 - Block 2 Complete (Presentation Coordinators, UI & Builders):**
  - `camera_controller.py`: introduced `PositionalTarget` protocol.
  - `hud_visibility_controller.py` & `manager.py`: canonical property access.
  - `scene_coordinator.py`, `audio_coordinator.py`, `narrative_coordinator.py`, `save_load_coordinator.py`: eliminated all 19 `hasattr`/`getattr` calls, established required contracts for `event_bus`.
  - `scene_section.py`: canonical access to `BaseDrawable.ensure_entity()` and `BaseDrawable.position`.
- **Phase 2 - Block 3 Complete (Rendering & Drawables):**
  - `drawings.py`: unified `ground_offset: int = Field(default=0)`.
  - `entity_sprite_renderer.py`: eliminated 6 `getattr`/`hasattr` calls, directly accessed `current_action`, `frame_width`, `render_y_offset`, `current_scale`.
  - `animated_sprite.py` & `moving_image.py`: eliminated 14 `getattr`/`hasattr` calls via typed dispatch `_resolve_spawn_position`.
- **Phase 2 - Block 4 Complete (Core Registries & Event Infrastructure):**
  - `bus.py`: removed `getattr(handler, "__name__")` calls.
  - `cutscene_handlers.py`: replaced `hasattr`/`getattr` waypoint duck-typing with canonical `resume_movement()`.
  - `ink_event.py`: removed `getattr(config, "assets_dir")` and `hasattr(audio, "trigger_ducking")`.
  - `registry.py`: canonical MRO inspection and registration dispatch without `hasattr`/`getattr`.
  - Verified: `test_no_defensive_hasattr_getattr` passes with 0 violations across all of `src/`.
- **Phase 3 - Sub-Block A, B, C Complete:**
  - Sub-Block A: Fixed eager string formatting in `bus.py` and `resume_movement` in `base.py`.
  - Sub-Block B: Harmonized `drawbox` declaration in `StaticImageDrawingModel` and `position` in `Drawable`.
  - Sub-Block C: Added `UIComponentNotFoundError` and `require_element_by_type` in `PriorityUIManager`.
- **Phase 3 - Sub-Block D Complete (SceneSection & Integration Test Fixture Alignment):**
  - Updated `test_scene_manager_conditions.py`, `test_parallax_layering.py`, `test_dynamic_scenery_pipeline_flow.py`, `test_dynamic_hotspot_condition_flow.py`, and `test_scene_transition_flow.py` to instantiate `CameraController` with `Dimension(width=..., height=...)` and pass explicit `player`, `cam`, `event_bus` to `SceneSection`.
  - Fixed `test_camera_zoom_effects.py` mock view setup to initialize `ink_event_registry = None`.
  - Protected `registry.py` `create_component` inspection to check `isinstance(cls_or_func, type)` before accessing `__dict__`.
  - Enforced Point parameter encapsulation on `SceneManager.get_hotspot_at(position=...)`.
  - Added docstring `Returns:` section to `CameraControllerProtocol.get_position()`.
  - Converted `_resolve_spawn_position` calls in `animated_sprite.py` and `moving_image.py` to keyword arguments.
  - Added test coverage for `BaseDrawable.ensure_entity()` and `BaseDrawable.position`.
- **Phase 3 - Sub-Block E Complete (Final Verification Gate):**
  - Executed `poetry run python run_qa.py`. All 10 automated checks (Framework & Demo Game) PASSED with 100% success.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py` (55 compliance checks passed)
- [x] **Unit & Functional Tests:** `poetry run pytest tests/functional/` (372 passed)
- [x] **Static Code Analysis:** `poetry run python run_qa.py` (10/10 passed)

### 2. Compliance Check
- [x] Zero `hasattr` or `getattr` calls in `src/`.
- [x] Test coverage >= 90%.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-118-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
