---
id: TASK-103
title: Implement Keybinding and Input Action Registry
type: task
status: READY_TO_IMPLEMENT
task_type: REFACTORING
description: Decouple keyboard input branching (F5, F9, F3, F11, ESC) from gameplay_view.py into a configurable KeybindingRegistry supporting custom bindings and remapping.
tags: [task, input, keybindings, registry, shortcuts, refactoring]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-103: Implement Keybinding and Input Action Registry

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
  - **Design & Thought Log:** [TASK-103-thoughts.md](../../../scratch/TASK-103-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-103-logs.zip](./TASK-103-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace hardcoded key checks in `GameplayView`; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decouple keyboard shortcut evaluation in `GameplayView.on_key_press` into an extensible, configurable `InputActionRegistry` located in `pacframework.core.registries.input` (re-exported in `pacframework.core.registries`). 
Allow games and plugins to install custom input actions and key bindings seamlessly, support declarative keybindings via `ControlsConfig` in `PACGameConfig`, and synchronize architectural documentation in `docs/product/architecture/registry.md`.

### 2. Design Specification (Design-Freeze)

#### A. Input Context Protocol (`InputActionContext`)
```python
@runtime_checkable
class InputActionContext(Protocol):
    """Context protocol providing input action handlers access to gameplay subsystems."""

    @property
    def scene_manager(self) -> Any:
        """Scene manager instance."""
        ...

    @property
    def inventory(self) -> Any:
        """Inventory manager instance."""
        ...

    @property
    def audio(self) -> Any:
        """Audio manager instance."""
        ...

    @property
    def config(self) -> Any:
        """Game configuration instance."""
        ...

    @property
    def scene_section(self) -> Any:
        """Scene section containing debug_mode toggle."""
        ...

    def save_game(self, *, slot_id: str = "quicksave") -> Any:
        """Save gameplay state to a slot."""
        ...

    def load_game(self, *, slot_id: str = "quicksave") -> None:
        """Load gameplay state from a slot."""
        ...

    def toggle_fullscreen(self) -> None:
        """Toggle window fullscreen mode."""
        ...

    def open_save_dialog(self) -> None:
        """Open modal save dialogue."""
        ...

    def open_load_dialog(self) -> None:
        """Open modal load dialogue."""
        ...
```

#### B. Keybinding & Action Model
- `KeyBinding`: Dataclass or Pydantic model representing a key trigger:
  - `key: int` (e.g. `arcade.key.F5`)
  - `modifiers: int = 0` (optional bitmask e.g. `arcade.key.MOD_CTRL`)
  - Helper parsing method `KeyBinding.from_str(value: str)` supporting `"F5"`, `"F9"`, `"F3"`, `"F11"`, `"ESCAPE"`, `"CTRL+S"`, etc.
- `InputActionHandler`: `Callable[..., None]` taking `(*, action_name: str, context: InputActionContext)`.

#### C. `InputActionRegistry` & Registration API
```python
class InputActionRegistry:
    """Registry managing configurable input actions and their execution handlers."""

    def __init__(self, *, name: str = "input_action") -> None:
        ...

    def register_action(
        self,
        *,
        action_name: str,
        handler: InputActionHandler | None = None,
        default_binding: KeyBinding | str | None = None,
    ) -> Any:
        """Register an input action and its handler (directly or as decorator)."""
        ...

    def bind_key(self, *, action_name: str, binding: KeyBinding | str) -> None:
        """Assign or rebind a physical key combination to a logical action."""
        ...

    def handle_key_press(self, *, symbol: int, modifiers: int, context: InputActionContext) -> bool:
        """Match key press against registered bindings and execute the action handler."""
        ...
```
- Standard built-in actions registered by default:
  - `quick_save` -> default `F5` -> calls `context.save_game(slot_id="quicksave")`
  - `quick_load` -> default `F9` -> calls `context.load_game(slot_id="quicksave")`
  - `toggle_debug` -> default `F3` -> toggles `context.scene_section.debug_mode`
  - `toggle_fullscreen` -> default `F11` -> calls `context.toggle_fullscreen()`

#### D. Configuration Model (`ControlsConfig`)
Add `controls: ControlsConfig` in `pacframework.core.engine.game_config`:
```python
class ControlsConfig(BaseModel):
    """Declarative keybinding configuration mapping action IDs to key strings."""
    keybindings: dict[str, str] = Field(
        default_factory=lambda: {
            "quick_save": "F5",
            "quick_load": "F9",
            "toggle_debug": "F3",
            "toggle_fullscreen": "F11",
        },
        description="Map of logical action IDs to key names or combinations."
    )
```

#### E. Integration with `GameplayView`
- In `GameplayView.__init__`: Configure `input_action_registry` with `self.config.controls.keybindings`.
- In `GameplayView.on_key_press`:
  ```python
  if input_action_registry.handle_key_press(symbol=symbol, modifiers=modifiers, context=self):
      return
  self.scene_section.on_key_press(symbol, modifiers)
  ```

### 3. Functional & Technical Acceptance Criteria
- [ ] **`InputActionRegistry` in `pacframework.core.registries.input`:**
  - Implements `InputActionRegistry`, `InputActionContext`, `KeyBinding`, and `input_action_registry` singleton.
  - Re-exported cleanly in `pacframework.core.registries.__init__.py`.
  - Supports custom action registration via `@register_input_action` and `input_action_registry.register_action`.
  - Supports key parsing for standard keys (`F1`-`F12`, `ESCAPE`, `SPACE`, letters) and modifiers (`CTRL`, `SHIFT`, `ALT`).
- [ ] **Declarative Configuration in `PACGameConfig`:**
  - `ControlsConfig` added to `pacframework.core.engine.controls_config.py` and linked in `PACGameConfig`.
  - YAML / JSON deserialization tested.
- [ ] **Built-in Handlers & Extensibility:**
  - Default actions (`quick_save`, `quick_load`, `toggle_debug`, `toggle_fullscreen`) registered.
  - Custom game actions can be added without modifying framework files.
- [ ] **`GameplayView` Refactoring:**
  - Hardcoded key comparison branches in `GameplayView.on_key_press` replaced with `input_action_registry.handle_key_press`.
- [ ] **Architecture Documentation Synchronization:**
  - `docs/product/architecture/registry.md` updated with `InputActionRegistry` specification, contract table, and code examples.
- [ ] **Quality Gate & Compliance:**
  - Comprehensive unit tests under `tests/functional/unit/pacframework/core/registries/test_input.py` covering key parsing, remapping, dispatch, modifier handling, and custom action registration.
  - `poetry run python run_qa.py` passes with 100% clean check.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-103-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.

