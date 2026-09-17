---
id: TASK-117
title: Enforce Strict Context Typing and Eliminate Untyped Any and False Optionality
type: task
status: planned
task_type: REFACTORING
description: Ban untyped Any on context protocols and handler functions, enforce exact subsystem types, eliminate false optionality on mandatory context attributes, and add automated compliance verification.
tags: [task, refactoring, type-safety, compliance, clean-code, context-protocols]
conversation_id: "a0da6474-82af-4c7f-beeb-257d58355714"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-117: Enforce Strict Context Typing and Eliminate Untyped Any and False Optionality

## metadata
- **Status:** PLANNED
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
- 🚫 **No Untyped Contexts or Handlers:** Context protocols (`*Context`) and registration handlers must never use `Any` as parameter or property types when concrete types or canonical protocols are known.
- 🚫 **No False Optionality:** Mandatory subsystems (e.g. `scene_manager`, `inventory`, `player`, `ink_runner`, `camera_controller`) on context objects must NOT be declared as `Optional[T]` or `T | None` if they are guaranteed to exist during gameplay. Only truly optional services (e.g. `audio: AudioManager | None = None`) may be typed as optional.
- 🚫 **No Redundant Defensive Checks:** Callers must not guard mandatory context attributes with redundant null-checks (e.g. `if context.player and context.camera_controller:`). Access mandatory attributes directly.
- 🔒 **Zero Positional Arguments Policy:** Public methods, dataclasses, and function definitions must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Throughout the framework registries (such as `ink_event.py`, `hotspot_action.py`, `cutscene_handlers.py`, and `input.py`), handler functions and protocol parameters frequently use `context: Any`. Furthermore, attributes on context protocols were either omitted, left as `Any`, or typed as optional (`T | None`), causing downstream code to write defensive guards like:
```python
if context.player and context.camera_controller:
    context.camera_controller.set_target(context.player)
```
even though `player` and `camera_controller` are core, non-optional engine systems.

The goal of this task is:
1. **Governance & Standards:**
   - Update `.agents/AGENTS.md` to mandate strict typing on context protocols and handler functions.
   - Update `docs/engineering/guidelines/code/python_coding_guideline.md` under rule `CDE-PYT-009` by defining checkpoint `CDE-PYT-009-C-03`:
     > "Context protocols (`*Context`) and registry handler callables must strictly type execution contexts with concrete classes or runtime-checkable protocols instead of untyped `Any`."
2. **Automated Compliance Verification:**
   - Implement an AST-based compliance test in `tests/compliance/code/test_no_backwards_compatibility_shims.py` (`@pytest.mark.compliance("CDE-PYT-009-C-03")`) that:
     - Detects any function or property named `context` or within a class ending in `Context` annotated with `Any`.
     - Detects any handler in `src/pacframework/core/registries/` using `context: Any`.
3. **Refactor Registries & Context Protocols:**
   - **`InkEventContext`** in `src/pacframework/core/registries/ink_event.py`:
     - Strongly type `inventory`, `ink_runner`, `scene_manager`, `camera_controller`, `player`, and `audio`.
     - Define `CameraControllerProtocol` in `src/pacframework/core/navigation/geometry.py` to avoid architectural layer boundary violations (Core importing Presentation).
     - Remove redundant `if context.player and context.camera_controller:` guards in handlers (`CAMERA_ZOOM`, `CAMERA_RESET`).
   - **`HotspotActionContext`** in `src/pacframework/core/registries/hotspot_action.py`:
     - Strongly type `scene_manager`, `cutscene_runner`, `config`, and `audio`.
     - Remove unused/deprecated members from the protocol.
   - **`InputActionContext`** in `src/pacframework/core/registries/input.py`:
     - Strongly type `scene_manager`, `inventory`, `audio`, `config`, `scene_section`, `event_bus`.
     - Use `DebugToggleableProtocol` to decouple from presentation `SceneSection`.
   - **`CutsceneContext`** in `src/pacframework/core/registries/cutscene.py` / `cutscene_handlers.py`:
     - Strictly type `scene_manager`, `player`, `audio`, `camera_controller`.
4. **Test Fixture & Mock Alignment:**
   - Ensure all test fixtures in `tests/functional/` and `tests/compliance/` provide fully-typed mock implementations satisfying the non-optional contracts.

---

### 2. Functional & Technical Acceptance Criteria
- [ ] Rule `CDE-PYT-009` in `docs/engineering/guidelines/code/python_coding_guideline.md` contains checkpoint `CDE-PYT-009-C-03` banning `Any` on contexts.
- [ ] Automated AST compliance test `test_no_untyped_context_handlers` in `tests/compliance/code/test_no_backwards_compatibility_shims.py` passes with 0 violations.
- [ ] All handlers in `ink_event.py`, `hotspot_action.py`, `input.py`, and `cutscene_handlers.py` have concrete, typed context parameters.
- [ ] Mandatory subsystems on context protocols are non-optional; redundant null-guards are removed.
- [ ] Full project verification suite passes (`poetry run python run_qa.py`) with 0 errors and >=90% test coverage.

---

### 3. Relevant Guidelines & Compliance Markers
- [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - `CDE-PYT-001`: Strict Type Annotations (Pyright in standard mode).
  - `CDE-PYT-009`: No Backwards Compatibility Shims or Legacy Aliases (Checkpoint `CDE-PYT-009-C-03`).
  - `ARC-LAY-005`: Clean Architecture & Dependency Direction (No Presentation imports into Core).

---

### 4. Implementation Details & Reference Code

#### Guideline Checkpoint Definition
```markdown
### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-009-C-03 | Verify that context protocols (*Context) and registry handler functions do not use untyped Any for context annotations. | Test | `tests/compliance/code/test_no_backwards_compatibility_shims.py::test_no_untyped_context_handlers` |
```

#### AST Compliance Visitor Pattern
```python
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
        if (
            self._current_class_name
            and self._current_class_name.endswith("Context")
            and (node.returns and self._is_any_annotation(node.returns))
        ):
            self.errors.append(
                f"{self.file_path}:{node.lineno}: Context protocol property '{self._current_class_name}.{node.name}' "
                f"returns untyped Any. Strict typing is required (CDE-PYT-009-C-03)."
            )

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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Governance & Compliance Check
- [ ] Update `docs/engineering/guidelines/code/python_coding_guideline.md` with `CDE-PYT-009-C-03`.
- [ ] Implement `test_no_untyped_context_handlers` in `tests/compliance/code/test_no_backwards_compatibility_shims.py`.

#### Phase 2: Core Protocols & Registries
- [ ] [MODIFY] `src/pacframework/core/navigation/geometry.py` (Add `CameraControllerProtocol` with Google docstrings).
- [ ] [MODIFY] `src/pacframework/core/registries/ink_event.py` (Typed `InkEventContext`, eliminate `Any`, remove redundant null guards).
- [ ] [MODIFY] `src/pacframework/core/registries/hotspot_action.py` (Typed `HotspotActionContext`, eliminate `Any`).
- [ ] [MODIFY] `src/pacframework/core/registries/input.py` (Typed `InputActionContext`, `DebugToggleableProtocol`).
- [ ] [MODIFY] `src/pacframework/core/registries/cutscene.py` & `cutscene_handlers.py` (Typed `CutsceneContext`).

#### Phase 3: Test Suite Updates
- [ ] Update test mocks in `tests/functional/` to conform to non-optional attributes on context objects.

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_no_backwards_compatibility_shims.py`
- [ ] **Unit & Functional Tests:** `poetry run pytest tests/functional/`
- [ ] **Static Code Analysis:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero `Any` on context parameters or context protocols.
- [ ] Mandatory subsystems accessed directly without redundant null guards.
- [ ] Test coverage >= 90%.

### 3. Test & Verification Output
```bash
# Output of QA run
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-117-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
