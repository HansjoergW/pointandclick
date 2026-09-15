---
id: TASK-117
title: Eliminate Defensive hasattr/getattr Calls and Enforce Strict Canonical Access
type: task
status: in_progress
task_type: REFACTORING
description: Eliminate unnecessary defensive hasattr and getattr calls in src/, extend rule CDE-PYT-009 with automated compliance checks, and enforce explicit canonical object contracts and properly initialized test fixtures.
tags: [task, refactoring, code-quality, compliance, clean-code, backwards-compatibility]
conversation_id: "a0da6474-82af-4c7f-beeb-257d58355714"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-117: Eliminate Defensive hasattr/getattr Calls and Enforce Strict Canonical Access

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0da6474-82af-4c7f-beeb-257d58355714`
  - **Design & Thought Log:** [TASK-117-thoughts.md](../../../scratch/TASK-117-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-117-logs.zip](./TASK-117-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols. Fix callers or test mocks instead.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Throughout `src/pacframework/`, defensive dynamic checks using `hasattr(...)` and `getattr(...)` (approx. 123 instances across 25 files) were introduced to allow partially initialized objects or out-of-date test mocks to pass without error. This masks design contract violations, bypasses static type checking, and creates hidden legacy/backwards-compatibility shims inside production code. 

The goal of this task is:
1. Embed the strict prohibition of defensive `hasattr`/`getattr` checks across all governance levels:
   - In `.agents/AGENTS.md` (Section 6: Code Style & Quality).
   - In `.agents/skills/create-task/SKILL.md` (Mandatory Task Guardrails template).
   - In `.agents/skills/implement-python-logic/SKILL.md` (Implementation Step 4: Strict Typings & Object Contracts).
   - In `docs/engineering/guidelines/code/python_coding_guideline.md` (Rule `CDE-PYT-009`, Checkpoint `CDE-PYT-009-C-02`).
2. Implement automated AST-based compliance checks in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (`CDE-PYT-009-C-02`) to enforce zero `hasattr`/`getattr` calls in production code under `src/`.
3. Eliminate `Any` context typing and redundant `if context.subsystem:` guards in registry handlers (`ink_event.py`, `hotspot_action.py`, `input.py`, `cutscene_handlers.py`). Context protocols must specify canonical types for mandatory subsystems (`player`, `camera_controller`, `scene_manager`, etc.) rather than `Any`.
4. Enforce strict typing on context protocols and handler signatures by establishing an automated compliance check / rule (`CDE-PYT-009-C-03` or dedicated AST test) ensuring no `Any` is used as context parameter or protocol property type.
5. Systematically eliminate defensive checks block-by-block across `src/pacframework/`, replacing them with explicit attribute access and typed protocols/dataclasses.
6. Update unit and functional test fixtures so they construct complete, valid objects conforming to official contracts rather than relying on production code being defensive.

### 2. Functional & Technical Acceptance Criteria
- [ ] `.agents/AGENTS.md` is updated with the non-negotiable rule against defensive `hasattr`/`getattr` calls in production code.
- [ ] `.agents/skills/create-task/SKILL.md` template is updated with the `No Defensive hasattr/getattr Fallbacks` guardrail.
- [ ] `.agents/skills/implement-python-logic/SKILL.md` is updated with strict object contracts instruction.
- [ ] Rule `CDE-PYT-009` in `docs/engineering/guidelines/code/python_coding_guideline.md` is updated with checklist items prohibiting defensive `hasattr`/`getattr` calls and prohibiting `Any` in execution context protocols / handler signatures.
- [ ] Compliance test `tests/compliance/code/test_no_backwards_compatibility_shims.py` verifies via AST that zero forbidden `hasattr` or `getattr` calls exist in `src/`.
- [ ] Compliance test verifies via AST that no execution context protocols (`*Context`) or event/action handlers declare `context: Any` or return `Any` properties for domain subsystems.
- [ ] **Context Protocols & Handler Typing:** Context protocols (`InkEventContext`, `HotspotActionContext`, `InputActionContext`, `CutsceneContext`) define canonical types for all members without blanket `Any`. Handlers accept `context: SpecificContextProtocol` instead of `context: Any`.
- [ ] **Removal of Redundant Subsystem Checks:** Non-optional subsystems (`player`, `camera_controller`, `scene_manager`, `inventory`, `ink_runner`) are called directly without redundant `if context.player and context.camera_controller:` checks.
- [ ] **Block 1 (Core Registries & Context Handlers):** Clean up `ink_event.py`, `cutscene_handlers.py`, `hotspot_action.py`, `input.py`, `registry.py`, `events/bus.py`.
- [ ] **Block 2 (Core Navigation, Scene & Entities):** Clean up `entities.py`, `scene_manager.py`, `controllers/destination.py`, `controllers/ellipse.py`, `controllers/patrol.py`. Explicitly type and access entity attributes (`current_scale`, `render_y_offset`, `movement_controller.on_arrival`, etc.).
- [ ] **Block 3 (Presentation Layer):** Clean up `audio_coordinator.py`, `interaction_coordinator.py`, `narrative_coordinator.py`, `save_load_coordinator.py`, `scene_coordinator.py`, `hud_visibility_controller.py`, `camera_controller.py`, `commands/gameplay_control_commands.py`, `ui/manager.py`, `ui/scene_section.py`.
- [ ] **Block 4 (Rendering & Drawables):** Clean up `entity_sprite_renderer.py`, `drawables/animated_sprite.py`, `drawables/moving_image.py`. Rely on `DrawingBaseModel` and `Entity` properties without fallback `getattr`.
- [ ] All functional and unit test fixtures in `tests/` are updated to provide complete, realistic mock objects or real instances matching protocols.
- [ ] Full quality gate passes: `poetry run python run_qa.py` (0 Ruff issues, 0 Pyright issues, 100% compliance checks pass, functional tests pass with coverage >= 90%).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Governance & Policy Updates:**
  - Update `.agents/AGENTS.md`, `.agents/skills/create-task/SKILL.md`, and `.agents/skills/implement-python-logic/SKILL.md` to prevent future introduction of defensive dynamic attribute checks.
- **Guideline Update (`CDE-PYT-009`):**
  - Clarify that using `hasattr(obj, "attr")` or `getattr(obj, "attr", default)` to check whether an expected domain object, view, coordinator, or entity has a property is a form of backwards-compatibility shim and defensive programming against broken callers.
  - Required pattern: Callers must provide objects satisfying their typed protocol or class definition. If an attribute is optional by domain design, it must be explicitly defined as `Optional[T] = None` on the class/model and checked via `if obj.field is not None:`.
- **AST Compliance Check (`CDE-PYT-009-C-02`):**
  - Implement an AST visitor check in `NoBackwardsCompatibilityChecker` detecting `Call` nodes where `func` is `hasattr` or `getattr`.
  - Flag any usage in `src/` as a violation.
- **Refactoring Strategy (Block by Block):**
  1. **Block 1: Registries (`src/pacframework/core/registries/` & `events/`):**
     - Canonical Context Typing: Replace `Any` in `InkEventContext`, `HotspotActionContext`, `InputActionContext`, and `CutsceneContext` with specific types (`PlayerCharacterEntity`, `CameraController`, `SceneManager`, `InventoryManager`, `InkRunner`, `PACGameConfig`, `AudioManager | None`).
     - Update all handler functions to accept the typed context protocol (`context: InkEventContext`, etc.) instead of `context: Any`.
     - Remove redundant `if context.player:`, `if context.camera_controller:` checks; call mandatory subsystems directly. Check `if context.audio is not None:` only because audio is a genuinely optional subsystem.
     - Remove `hasattr(entity, "push_movement_controller")` in cutscene handlers; all controllable entities have movement controller management.
     - Cutscene handlers use explicit protocols/methods.
  2. **Block 2: Scene & Navigation (`src/pacframework/core/scene/` & `navigation/`):**
     - `Entity` attributes: `current_scale` and `render_y_offset` must be explicit attributes on `Entity` (defaulting to `scale` and `0.0`), eliminating `getattr(self, "render_y_offset", 0.0)`.
     - `SceneManager`: Eliminate `hasattr(entity, "get_relative_bounding_box")` — `Entity` provides `get_relative_bounding_box()`.
     - Drawing models: Attributes like `blocks_movement`, `obstacle_depth_y`, `drawbox`, `obstacle_width` are already defined on `DrawingBaseModel` / Pydantic models; access them directly via `drawing.blocks_movement`, etc.
  3. **Block 3: Presentation Coordinators & UI (`src/pacframework/presentation/`):**
     - Coordinators accept typed view / context interfaces. Eliminate `hasattr(view, "audio")`, `hasattr(view, "camera_controller")`, etc. A view or context injected into `AudioCoordinator` is guaranteed to have `audio` and `config`.
     - Eliminate `dialog = self.save_load_dialog or getattr(view, "save_load_dialog", None)` in `save_load_coordinator.py`.
     - `hud_visibility_controller.py`: Access `self.menu_ui.bar_height` directly.
  4. **Block 4: Rendering & Drawables (`src/pacframework/rendering/`):**
     - `entity_sprite_renderer.py`: Access `entity.current_action`, `entity.render_y_offset`, `entity.current_scale` directly. `entity.animator` defines `frame_width` and `frame_height` via `SpriteSheetAnimator` protocol.
     - `animated_sprite.py` / `moving_image.py`: Access `movement.render_y_offset` and movement model properties directly.
  5. **Block 5: Tests & Mocks:**
     - Run tests after each block. When a test fails because a mock lacks an attribute, update the test's mock/fixture to fulfill the canonical class/protocol contract.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Governance, Guidelines & Compliance Gate
- [x] **Agent Constitution:** Update `.agents/AGENTS.md` with explicit prohibition of defensive `hasattr`/`getattr` calls.
- [x] **Skills:**
  - [x] `.agents/skills/create-task/SKILL.md` (Add to Task Guardrails template)
  - [x] `.agents/skills/implement-python-logic/SKILL.md` (Add to Step 4)
- [x] **Guideline:** Update `docs/engineering/guidelines/code/python_coding_guideline.md` (add `CDE-PYT-009-C-02` and `CDE-PYT-009-C-03`).
- [x] **Compliance Test:** Update `tests/compliance/code/test_no_backwards_compatibility_shims.py` to add `hasattr` / `getattr` AST visitor check (`CDE-PYT-009-C-02`) and no-Any in context protocols/handlers check (`CDE-PYT-009-C-03`).

#### Phase 2: Block-by-Block Source Code Refactoring
- [x] **Block 1: Registries & Events**
  - [x] `src/pacframework/core/registries/ink_event.py` (Typed `InkEventContext`, no `Any`, direct subsystem access)
  - [x] `src/pacframework/core/registries/cutscene_handlers.py` (No `hasattr`/`getattr`, typed entity and context)
  - [x] `src/pacframework/core/registries/hotspot_action.py` (Typed `HotspotActionContext`, no `Any`, remove redundant checks)
  - [x] `src/pacframework/core/registries/input.py` (Typed `InputActionContext`, no `Any`, clean handlers)
  - [x] `src/pacframework/core/registries/registry.py` (Strict models, eliminate defensive lookups)
  - [x] `src/pacframework/core/events/bus.py` (Remove `getattr(handler, "__name__")`)
- [x] **Block 2: Scene & Navigation Models/Controllers**
  - [x] `src/pacframework/core/scene/entities.py`
  - [x] `src/pacframework/core/scene/scene_manager.py`
  - [x] `src/pacframework/core/navigation/controllers/destination.py`
  - [x] `src/pacframework/core/navigation/controllers/ellipse.py`
  - [x] `src/pacframework/core/navigation/controllers/patrol.py`
- [x] **Block 3: Presentation Layer & Coordinators**
  - [x] `src/pacframework/presentation/coordinators/audio_coordinator.py`
  - [x] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
  - [x] `src/pacframework/presentation/coordinators/narrative_coordinator.py`
  - [x] `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - [x] `src/pacframework/presentation/coordinators/scene_coordinator.py`
  - [x] `src/pacframework/presentation/ui/hud_visibility_controller.py`
  - [x] `src/pacframework/presentation/camera_controller.py`
  - [x] `src/pacframework/presentation/commands/gameplay_control_commands.py`
  - [x] `src/pacframework/presentation/ui/manager.py`
  - [x] `src/pacframework/presentation/ui/scene_section.py`
  - [x] `src/pacframework/builder/environment_builder.py`
- [x] **Block 4: Rendering & Drawables**
  - [x] `src/pacframework/rendering/entity_sprite_renderer.py`
  - [x] `src/pacframework/rendering/drawables/animated_sprite.py`
  - [x] `src/pacframework/rendering/drawables/moving_image.py`
  - [x] `src/pacframework/rendering/drawables/static_image.py`
  - [x] `src/pacframework/rendering/drawables/base.py`

#### Phase 3: Test Fixtures & Assertions
- [x] Update broken test mocks and fixtures across `tests/functional/` to provide fully specified objects.

### 3. Execution Log / Notes
- Replaced defensive `hasattr`/`getattr` across framework source modules with canonical protocol properties and direct subsystem delegation.
- Enforced strict non-`Any` typing on all `*Context` protocols and handlers (`InkEventContext`, `HotspotActionContext`, `InputActionContext`).
- Added AST compliance checks `CDE-PYT-009-C-02` and `CDE-PYT-009-C-03` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.
- Updated test fixtures (`test_audio_coordinator.py`, `test_hotspot_action.py`, `test_gameplay_control_commands.py`, `test_camera_zoom_effects.py`) to align with canonical protocols.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py` (3 passed)
- [x] **Unit & Functional Tests:** `poetry run pytest tests/functional/` (368 passed)
- [x] **Static Code Analysis (Linting/Formatting/Typechecking):** `poetry run python run_qa.py` (All checks passed)

### 2. Compliance Check
- [x] Zero `hasattr` or `getattr` calls in `src/`.
- [x] Zero untyped `Any` context parameters in handler functions or context protocols.
- [x] Test coverage >= 90%.

### 3. Test & Verification Output
```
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
- [ ] Zip the conversation log folder to `TASK-117-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
