---
id: TASK-117
title: Enforce Strict Context Typing and Eliminate Untyped Any and False Optionality
type: task
status: in_progress
task_type: REFACTORING
description: Ban untyped Any on context protocols and handler functions, enforce exact subsystem types and canonical EventBus, eliminate false optionality on mandatory context attributes (including AudioManager and other core subsystems), and add automated compliance verification.
tags: [task, refactoring, type-safety, compliance, clean-code, context-protocols, event-bus]
conversation_id: "9854a24f-dbc5-4d9b-a250-d45260d47ea5"
references:
  requirement: null
  bug_report: null
  adr: docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-117: Enforce Strict Context Typing and Eliminate Untyped Any and False Optionality

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - Preceding Tasks:
    - [docs/engineering/tasks/archive/TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md](../../../engineering/tasks/archive/TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md)
    - [docs/engineering/tasks/archive/TASK-119-enforce-reactive-encapsulation-and-eliminate-direct-mutation-calls.md](../../../engineering/tasks/archive/TASK-119-enforce-reactive-encapsulation-and-eliminate-direct-mutation-calls.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a0da6474-82af-4c7f-beeb-257d58355714`
  - **Design & Thought Log:** [TASK-117-thoughts.md](../../../scratch/TASK-117-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-117-logs.zip](./TASK-117-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Untyped Contexts or Handlers:** Context protocols (`*Context`) and registration handlers must never use `Any` as parameter or property types when concrete types or canonical protocols are known.
- 🚫 **No False Optionality on Subsystems:** Subsystems (including `event_bus: EventBus`, `scene_manager: SceneManager`, `inventory: InventoryManager`, `ink_runner: InkRunner`, `audio: AudioManager`, `config: PACGameConfig`, `player: PlayerCharacterEntity`) on context objects must NOT be declared as `Optional[T]` or `T | None`. In `GameContext`, all these subsystems are guaranteed to exist during gameplay runtime. Only optional narrative parameters (e.g. `speaker_name: str | None = None`) or optional resolvers without guarantees (e.g. `camera_resolver: CameraResolver | None = None` in headless cutscene steps) may be typed as optional.
- 🚫 **No Redundant Defensive Checks:** Callers must not guard mandatory context attributes with redundant null-checks (e.g. `if hasattr(context, "audio") and context.audio:` or `if context.event_bus and context.scene_manager:`). Access mandatory attributes directly.
- 🔒 **Zero Positional Arguments Policy:** Public methods, dataclasses, and function definitions must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal & Alignment with TASK-115 & TASK-119
Following the establishment of the Event-Driven Action Architecture in **TASK-115** and Reactive Encapsulation in **TASK-119**, all presentation facades have been eliminated and cross-layer requests are published strictly via `EventBus`.

However, the context protocols and handler functions in `src/pacframework/core/registries/` still contain untyped `Any` returns and parameters, as well as false optionality (such as `audio: Any` or `audio: AudioManager | None` and `hasattr(context, "audio")`), despite all core subsystems being non-optional and guaranteed in `GameContext`.

The goal of TASK-117 is to establish complete, strict type safety across all context protocols, dispatchers, and handler functions:
1. **Governance & Standards:**
   - Update `docs/engineering/guidelines/code/python_coding_guideline.md` under rule `CDE-PYT-009` by defining checkpoint `CDE-PYT-009-C-03`:
     > "Context protocols (`*Context`) and registry handler callables must strictly type execution contexts with concrete classes or runtime-checkable protocols instead of untyped `Any`. Mandatory subsystems (such as `EventBus`, `SceneManager`, `AudioManager`, `InventoryManager`, `PACGameConfig`) must be typed non-optional without `| None`."
2. **Automated Compliance Verification:**
   - Implement an AST-based compliance test in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (`@pytest.mark.compliance("CDE-PYT-009-C-03")`) that:
     - Detects any function or property named `context` or within a class ending in `Context` annotated with `Any`.
     - Detects any handler in `src/pacframework/core/registries/` using `context: Any`.
3. **Refactor Registries & Context Protocols (Strict Non-Optional Typings):**
   - **`InkEventContext`** in `src/pacframework/core/registries/ink_event.py`:
     - Strictly type:
       - `event_bus: EventBus`
       - `inventory: InventoryManager`
       - `ink_runner: InkRunner`
       - `scene_manager: SceneManager`
       - `player: PlayerCharacterEntity`
       - `audio: AudioManager` (non-optional!)
       - `config: PACGameConfig`
     - Handlers (`_handle_camera_zoom`, `_handle_camera_reset`, `_handle_change_scene`, `_handle_play_sfx`, etc.) strictly type `*, context: InkEventContext`.
     - Remove redundant null-checks on `context.audio` or `context.event_bus`.
   - **`HotspotActionContext`** in `src/pacframework/core/registries/hotspot_action.py`:
     - Strictly type:
       - `event_bus: EventBus`
       - `scene_manager: SceneManager`
       - `cutscene_runner: CutsceneRunner`
       - `config: PACGameConfig`
       - `audio: AudioManager` (non-optional!)
     - Dispatcher: Update `dispatch(*, action_payload: str, context: HotspotActionContext, speaker_name: str | None = None) -> bool`.
     - Handlers (`_handle_cutscene`, `_handle_ink`, `_handle_change_scene`, `_handle_audio`) strictly type `*, context: HotspotActionContext`.
   - **`InputActionContext`** in `src/pacframework/core/registries/input.py`:
     - Strictly type:
       - `event_bus: EventBus`
       - `scene_manager: SceneManager`
       - `inventory: InventoryManager`
       - `config: PACGameConfig`
       - `audio: AudioManager` (non-optional!)
     - Handlers strictly type `*, context: InputActionContext`.
   - **`CutsceneContext` & `EntityResolver`** in `src/pacframework/core/registries/cutscene.py`:
     - In `EntityResolver`: Replace `get_entity(self, *, entity_id: str) -> Any | None` with `-> CharacterEntity | None` (or imported entity base class).
     - In `CutsceneContext`: Ensure all properties and methods (`entity_resolver: EntityResolver`, `camera_resolver: CameraResolver | None`, `entity_origins: dict[str, Point]`, `trigger_dialog`, `is_dialog_active`, `notify_step_finished`) are fully typed.
4. **Test Fixture & Mock Alignment:**
   - Ensure all test fixtures in `tests/functional/` and `tests/compliance/` provide fully-typed implementations or mock objects satisfying the non-optional contracts.

---

### 2. Functional & Technical Acceptance Criteria
- [ ] Rule `CDE-PYT-009` in `docs/engineering/guidelines/code/python_coding_guideline.md` contains checkpoint `CDE-PYT-009-C-03` banning `Any` and false optionality on mandatory context subsystems.
- [ ] Automated AST compliance test `test_no_untyped_context_handlers` in `tests/compliance/code/test_no_backwards_compatibility_shims.py` passes with 0 violations.
- [ ] All context protocols (`InkEventContext`, `HotspotActionContext`, `InputActionContext`, `CutsceneContext`) have zero `Any` return types and non-optional subsystem properties.
- [ ] All handlers in `ink_event.py`, `hotspot_action.py`, `input.py`, and `cutscene_handlers.py` have concrete, typed context parameters.
- [ ] Mandatory subsystems on context protocols are accessed directly without redundant `if hasattr(context, "audio") and context.audio:` or null guards.
- [ ] Full project verification suite passes (`poetry run python run_qa.py`) with 0 errors and >=90% test coverage.

---

### 3. Relevant Guidelines & Compliance Markers
- [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - `CDE-PYT-001`: Strict Type Annotations (Pyright in standard mode).
  - `CDE-PYT-009`: No Backwards Compatibility Shims or Legacy Aliases (Checkpoint `CDE-PYT-009-C-03`).
  - `ARC-LAY-005`: Clean Architecture & Dependency Direction (No Presentation imports into Core).
  - `ARC-LAY-009`: Event-Driven Inter-Subsystem Communication (TASK-115).
  - `ARC-LAY-011`: Reactive Encapsulation (TASK-119).

---

### 4. Implementation Details & Reference Code

#### Guideline Checkpoint Definition
```markdown
### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-009-C-03 | Verify that context protocols (*Context) and registry handler functions do not use untyped Any or false optionality (| None) on mandatory subsystems. | Test | `tests/compliance/code/test_no_backwards_compatibility_shims.py::test_no_untyped_context_handlers` |
```

#### Flexibility & Exception Rules (Non-Rigid Enforcement)
- **`**kwargs: Any` is Explicitly Permitted:** Registry handlers frequently use `**kwargs: Any` to remain forward-compatible with future event payload extensions without breaking existing signatures. The compliance check only inspects explicit `context` parameters (`arg.arg == "context"`) and ignores `node.args.kwarg` (`**kwargs`).
- **Selective Optionality Guard:** Only mandatory engine runtime subsystems (`event_bus`, `scene_manager`, `audio`, `inventory`, `config`, `ink_runner`, `player`) are guarded against false optionality (`| None`). Context properties for genuinely optional auxiliary resolvers (e.g. `camera_resolver: CameraResolver | None` for headless execution) remain permitted.
- **Whitelist Mechanism:** The AST visitor includes an explicit whitelist mapping `ALLOWED_ANY_PROPERTIES = {("ContextClass", "property_name")}` and supports inline suppression via `# compliance: allow-any` or `# noqa: CDE-PYT-009` for justified exceptions.

#### AST Compliance Visitor Pattern
```python
# Whitelist for justified dynamic lookups or external library interoperability
ALLOWED_ANY_PROPERTIES: set[tuple[str, str]] = {
    # e.g. ("CutsceneContext", "custom_data"),
}

# Subsystems guaranteed non-optional at runtime during gameplay
MANDATORY_NON_OPTIONAL_SUBSYSTEMS: set[str] = {
    "event_bus",
    "scene_manager",
    "audio",
    "inventory",
    "config",
    "ink_runner",
    "player",
}


class UntypedContextHandlerVisitor(ast.NodeVisitor):
    """AST visitor to detect untyped Any on context parameters and context protocols."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.errors: list[str] = []
        self._current_class_name: str | None = None

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        prev = self._current_class_name
        self._current_class_name = node.name
        self.generic_visit(node)
        self._current_class_name = prev

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # 1. Check properties inside *Context classes
        if self._current_class_name and self._current_class_name.endswith("Context"):
            prop_key = (self._current_class_name, node.name)
            if prop_key not in ALLOWED_ANY_PROPERTIES:
                if node.returns and self._is_any_annotation(node.returns):
                    self.errors.append(
                        f"{self.file_path}:{node.lineno}: Context protocol property '{self._current_class_name}.{node.name}' "
                        f"returns untyped Any. Strict typing is required (CDE-PYT-009-C-03)."
                    )
                if node.name in MANDATORY_NON_OPTIONAL_SUBSYSTEMS and node.returns and self._is_optional_annotation(node.returns):
                    self.errors.append(
                        f"{self.file_path}:{node.lineno}: Mandatory subsystem property '{self._current_class_name}.{node.name}' "
                        f"must not be Optional/None. Subsystem is guaranteed at runtime (CDE-PYT-009-C-03)."
                    )

        # 2. Check explicit 'context' parameter on functions/handlers (ignoring **kwargs)
        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            if arg.arg == "context" and arg.annotation and self._is_any_annotation(arg.annotation):
                self.errors.append(
                    f"{self.file_path}:{arg.lineno}: Function '{node.name}' parameter 'context' is typed as Any. "
                    f"A concrete type or Context Protocol is required (CDE-PYT-009-C-03)."
                )
        self.generic_visit(node)
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines and builds directly on TASK-115 and TASK-119.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Governance & Compliance Check
- [x] Update `docs/engineering/guidelines/code/python_coding_guideline.md` with `CDE-PYT-009-C-03`.
- [x] Implement `test_no_untyped_context_handlers` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.

#### Phase 2: Core Protocols & Registries
- [x] [MODIFY] `src/pacframework/core/registries/ink_event.py` (Typed `InkEventContext`, eliminate `Any` and false optionality, type handlers, remove redundant null guards).
- [x] [MODIFY] `src/pacframework/core/registries/hotspot_action.py` (Typed `HotspotActionContext`, eliminate `Any`, update `dispatch()` parameter, type handlers).
- [x] [MODIFY] `src/pacframework/core/registries/input.py` (Typed `InputActionContext`, eliminate `Any` and false optionality, type handlers).
- [x] [MODIFY] `src/pacframework/core/registries/cutscene.py` & `cutscene_handlers.py` (Typed `EntityResolver.get_entity` return type, verified `CutsceneContext`).

#### Phase 3: Test Suite Updates
- [x] Update test mocks in `tests/functional/` to conform to non-optional attributes on context objects.

### 3. Execution Log / Notes
- Added guideline checkpoint `CDE-PYT-009-C-03` and AST compliance test enforcing strict typing on context protocols and handler `context` parameters while preserving flexibility for `**kwargs: Any` and whitelist overrides.
- Updated `InkEventContext`, `HotspotActionContext`, and `InputActionContext` to define guaranteed engine subsystems (including `audio: AudioManager`, `event_bus`, `scene_manager`, `inventory`, `config`, `ink_runner`, `player`) without false optionality (`| None`).
- Handlers in `ink_event.py`, `hotspot_action.py`, and `input.py` now explicitly type `context` as their respective protocol. Removed redundant null-checks on guaranteed properties.
- Enhanced `EntityResolver.get_entity` return type with `MovingEntity` in `cutscene.py` to allow type-safe access in `cutscene_handlers.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py`
- [x] **Unit & Functional Tests:** `poetry run pytest tests/functional/`
- [x] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Zero `Any` on context parameters or context protocols.
- [x] Mandatory subsystems (including `audio`) are non-optional and accessed directly without redundant null guards.
- [x] Test coverage >= 90%.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure - QA Check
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
- [ ] Zip conversation log folder to `TASK-117-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
