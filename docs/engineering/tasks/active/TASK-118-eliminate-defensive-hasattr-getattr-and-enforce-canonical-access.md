---
id: TASK-118
title: Eliminate Defensive hasattr and getattr Calls and Enforce Canonical Access
type: task
status: active
task_type: REFACTORING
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
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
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

#### Phase 2: Source Code Refactoring
- [x] Block 1: Scene & Navigation Controllers / Entities
- [ ] Block 2: Presentation Coordinators, UI & Builders
- [ ] Block 3: Rendering & Drawables
- [ ] Block 4: Core Registries & Event Infrastructure

#### Phase 3: Test Fixtures & Quality Gate
- [ ] Update broken test mocks and fixtures across `tests/functional/`.
- [ ] Verify `poetry run python run_qa.py` passes completely.

### 3. Execution Log / Notes
- **Phase 1 Complete:**
  - Added non-negotiable guardrail forbidding defensive `hasattr`/`getattr` calls in `.agents/AGENTS.md`, `.agents/skills/create-task/SKILL.md`, and `.agents/skills/implement-python-logic/SKILL.md`.
  - Added formal guideline checkpoint `CDE-PYT-009-C-02` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - Implemented AST-based compliance test `test_no_defensive_hasattr_getattr` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.
  - Verified that `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py -k test_no_defensive_hasattr_getattr` fails as expected and catches exactly the 94 occurrences across `src/pacframework/`.
- **Phase 2 - Block 1 Complete (Scene & Navigation Controllers / Entities):**
  - Updated `Entity` base class in `entities.py`: declared `render_y_offset: float = 0.0` and canonical `current_scale` property. Eliminated `getattr` calls in `get_relative_bounding_box()`.
  - Updated `MovingEntity.on_arrival`: directly delegates to `self.movement_controller.on_arrival` without `hasattr`/`getattr`.
  - Updated `MovementController`: added abstract/base contract method `resume_movement()`, implemented in `PatrolMovementController`.
  - Updated `DestinationMovementController`, `EllipseMovementController`, and `PatrolMovementController`: replaced `getattr(entity, "current_scale", ...)` with canonical `entity.current_scale`.
  - Updated `DrawingBaseModel` in `drawings.py`: added canonical `drawbox` and `ground_offset` fields. Added `enabled` field to `HotspotModel`.
  - Updated `SceneManager` in `scene_manager.py`: strictly typed `entities` dict to `Entity`, eliminated all `hasattr`/`getattr` calls in `_check_entity_bbox_hit()` and `get_active_obstacles()`.
  - Updated `test_scene_manager.py` fixture to register canonical `Entity` instance instead of untyped `Mock`. All 56 tests in `core/scene` and `core/navigation` pass.
  - Remaining violations across `src/` reduced from 94 to 78.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py`
- [ ] **Unit & Functional Tests:** `poetry run pytest tests/functional/`
- [ ] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero `hasattr` or `getattr` calls in `src/`.
- [ ] Test coverage >= 90%.

### 3. Test & Verification Output
```bash
# Output of QA run
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-118-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
