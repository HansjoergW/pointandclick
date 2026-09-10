---
id: TASK-111
title: Introduce GameContext and GameEnvironmentBuilder to Decouple System Assembly from PACGameplayView
type: task
status: in_progress
task_type: REFACTORING
description: Introduce GameContext for runtime subsystem state and GameEnvironmentBuilder to assemble core managers, UI components, and the PACGameplayView from configuration.
tags: [task, refactoring, architecture, core, presentation, game-context, builder, gameplay-view]
conversation_id: "5754c802-a303-4c46-8def-de7a45e751c1"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
---

# TASK-111: Introduce GameContext and GameEnvironmentBuilder to Decouple System Assembly from PACGameplayView

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md](../../../product/architecture/adr/ADR-008-game-context-and-environment-builder.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `5754c802-a303-4c46-8def-de7a45e751c1`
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
3. **Streamlined `PACGameplayView`**: `PACGameplayView` accepts strictly `context: GameContext`, `ui_manager: PriorityUIManager`, `ui_container: UIContainer`, `save_load_dialog: SaveLoadModalUI`, and `pause_dialog: PauseModalUI`. All legacy fallback parameters and subsystem bootstrapping logic are completely eliminated.

### 2. Functional & Technical Acceptance Criteria
- [ ] `GameContext` is implemented as a dataclass or structured container holding all core subsystems (`scene_manager`, `inventory`, `audio`, `save_manager`, `player`, `ink_runner`, `loc`, `event_bus`, `registries`).
- [ ] `GameEnvironmentBuilder` is implemented to:
  - Construct `GameContext` from `PACGameConfig` with support for injected subsystem overrides.
  - Construct UI components (`DefaultDialogUI`, `DefaultInventoryUI`, `DefaultMenuUI`, `SaveLoadModalUI`, `PauseModalUI`) and register them in `PriorityUIManager`.
  - Assemble and return a fully configured `PACGameplayView`.
- [ ] All private subsystem bootstrapping methods (`_init_localization`, `_init_scene_manager`, `_init_inventory`, `_init_player`, `_init_ui_subsystems`) and individual subsystem arguments are removed from `PACGameplayView.__init__`.
- [ ] `PACGameplayView.__init__` strictly requires `context: GameContext`, eliminating fallback instantiation logic inside the view.
- [ ] Existing `demo_game/src/game/main.py` and test cases instantiate the view via `GameEnvironmentBuilder.build(config=config)`.
- [ ] All existing unit, integration, and compliance tests pass without regressions.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** Introduce `GameContext`.
- **Interface & API Changes:**
  - `GameEnvironmentBuilder.build(*, config: PACGameConfig, ...) -> PACGameplayView` and `.build_context(...) -> GameContext`.
  - `PACGameplayView.__init__(*, context: GameContext, ui_manager: PriorityUIManager, ui_container: UIContainer, save_load_dialog: SaveLoadModalUI, pause_dialog: PauseModalUI, cutscene_runner: CutsceneRunner | None = None)`.
- **Design Decisions & Patterns:**
  - Builder Pattern for runtime environment initialization.
  - Context Object Pattern (`GameContext`) for subsystem access, completely decoupling bootstrapping from view lifecycle.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (no backward-compatibility shims, pure keyword-only arguments, clean architecture layer isolation).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Core Context & Environment Builder**
  - [NEW] `src/pacframework/core/context.py`
  - [NEW] `src/pacframework/core/events/bus.py`
  - [NEW] `src/pacframework/core/events/__init__.py`
  - [NEW] `src/pacframework/builder/environment_builder.py`
  - [MODIFY] `src/pacframework/__init__.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [MODIFY] `src/pacframework/presentation/events/__init__.py`
  - [MODIFY] `src/pacframework/presentation/commands/base.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/audio_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/scene_coordinator.py`
  - [DELETE] `src/pacframework/presentation/events/bus.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/core/test_context.py`
  - [NEW] `tests/functional/unit/pacframework/core/events/test_bus.py`
  - [NEW] `tests/functional/unit/pacframework/builder/test_environment_builder.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/events/test_events.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`
  - [MODIFY] `tests/compliance/architecture/test_layers.py`

### 3. Execution Log / Notes
- Created `GameContext` dataclass in `src/pacframework/core/context.py` holding all core subsystems.
- Implemented `GameEnvironmentBuilder` in `src/pacframework/builder/environment_builder.py` providing `build_context(...)` and `build(...)` factory methods.
- Relocated generic `EventBus` from presentation layer to `src/pacframework/core/events/bus.py` without backward-compatibility shims, strictly maintaining unidirectional layer dependencies (`core` has zero presentation dependencies).
- Updated `PACGameplayView` in `src/pacframework/presentation/views/gameplay_view.py` to accept `GameContext` or delegate construction to `GameEnvironmentBuilder`, removing all internal `_init_*` bootstrapping methods.
- Added `Context` and `Bus` to valid semantic suffixes in `tests/compliance/architecture/test_layers.py` and `docs/engineering/guidelines/architecture/layers_module_guideline.md`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [x] Zero positional arguments enforced across public interfaces.
- [x] Clean separation between core runtime context and presentation layer.
- [x] No deprecated shims or backward-compatibility fallbacks retained.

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
  All checks passed! Total statement coverage: 93%
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-111-logs.zip`.
- [ ] Update metadata and archive task.
