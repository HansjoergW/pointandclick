---
id: TASK-111
title: Introduce GameContext and GameEnvironmentBuilder to Decouple System Assembly from PACGameplayView
type: task
status: planned
task_type: REFACTORING
description: Introduce GameContext for runtime subsystem state and GameEnvironmentBuilder to assemble core managers, UI components, and the PACGameplayView from configuration.
tags: [task, refactoring, architecture, core, presentation, game-context, builder, gameplay-view]
conversation_id: "2e7fe33b-3dc8-4464-9092-e2cb85f97653"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
---

# TASK-111: Introduce GameContext and GameEnvironmentBuilder to Decouple System Assembly from PACGameplayView

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md](../../../product/architecture/adr/ADR-008-game-context-and-environment-builder.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `2e7fe33b-3dc8-4464-9092-e2cb85f97653`
  - **Design & Thought Log:** [TASK-111-thoughts.md](../../../scratch/TASK-111-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-111-logs.zip](./TASK-111-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `PACGameplayView.__init__` contains extensive setup and assembly logic (~250-300 lines) that bootstraps the entire runtime engine: resolving paths, instantiating and defaulting core subsystems (`SceneManager`, `InventoryManager`, `AudioManager`, `SaveGameManager`, `PlayerCharacterEntity`, `InkRunner`, `LocalizationManager`, `EventBus`, and Registries), creating default UI bars and modal dialogs, and registering them. This blurs the boundary between core engine runtime and presentation view lifecycle.

The goal is to introduce:
1. **`GameContext`** (in `pacframework.core.context` or `pacframework.core.engine`): A strongly-typed runtime container holding references to all active engine subsystems.
2. **`GameEnvironmentBuilder`**: A builder class that accepts a `PACGameConfig` (with optional subsystem overrides), builds the `GameContext`, instantiates required UI components, and constructs a fully wired `PACGameplayView`.
3. **Streamlined `PACGameplayView`**: `PACGameplayView` accepts a `GameContext` (or falls back to invoking `GameEnvironmentBuilder` if configured directly) and focuses purely on view lifecycle, input delegation, and presentation orchestration.

### 2. Functional & Technical Acceptance Criteria
- [ ] `GameContext` is implemented as a dataclass or structured container holding all core subsystems (`scene_manager`, `inventory`, `audio`, `save_manager`, `player`, `ink_runner`, `loc`, `event_bus`, `registries`).
- [ ] `GameEnvironmentBuilder` is implemented to:
  - Construct `GameContext` from `PACGameConfig` with support for injected subsystem overrides.
  - Construct UI components (`DefaultDialogUI`, `DefaultInventoryUI`, `DefaultMenuUI`, `SaveLoadModalUI`, `PauseModalUI`) and register them in `PriorityUIManager`.
  - Assemble and return a fully configured `PACGameplayView`.
- [ ] All private subsystem bootstrapping methods (`_init_localization`, `_init_scene_manager`, `_init_inventory`, `_init_player`, `_init_ui_subsystems`) are removed from `PACGameplayView` or delegated to `GameEnvironmentBuilder`.
- [ ] Existing `demo_game/src/game/main.py` and test cases can instantiate the view either directly or via `GameEnvironmentBuilder.build(config=config)`.
- [ ] All existing unit, integration, and compliance tests pass without regressions.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Introduce `GameContext`.
- **Interface & API Changes:**
  - `GameEnvironmentBuilder.build(*, config: PACGameConfig, ...) -> PACGameplayView` (and/or `.build_context(...) -> GameContext`).
  - `PACGameplayView.__init__` accepts `context: GameContext | None = None` in addition to or consolidating subsystem parameters.
- **Design Decisions & Patterns:**
  - Builder Pattern for runtime environment initialization.
  - Context Object Pattern (`GameContext`) for subsystem access, reducing view parameter sprawl and coupling.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Core Context & Environment Builder**
  - [NEW] `src/pacframework/core/context.py` (or `game_context.py`)
  - [NEW] `src/pacframework/builder/environment_builder.py` (or `core/builder.py`)
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [MODIFY] `demo_game/src/game/main.py` (if simplified to use builder)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/core/test_context.py`
  - [NEW] `tests/functional/builder/test_environment_builder.py`
  - [MODIFY] `tests/functional/presentation/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.
- [ ] Clean separation between core runtime context and presentation layer.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-111-logs.zip`.
- [ ] Update metadata and archive task.
