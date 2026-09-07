---
id: TASK-100
title: Implement Ink Narrative Event Handler Registry
type: task
status: COMPLETED
task_type: REFACTORING
description: Decouple Ink narrative story tags and events from hardcoded if-elif branches in gameplay_view.py into an extensible, pluggable InkEventRegistry under pacframework.core.registries.
tags: [task, ink, narrative, event-registry, refactoring, gameplay-view, registries]
conversation_id: "d1fb8ef5-9be3-400c-82c5-17735d92dbda"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-100: Implement Ink Narrative Event Handler Registry

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `d1fb8ef5-9be3-400c-82c5-17735d92dbda`
  - **Design & Thought Log:** [TASK-100-thoughts.md](../../../scratch/TASK-100-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-100-logs.zip](./TASK-100-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
1. Refactor and rename package `pacframework.core.components` to `pacframework.core.registries` across the engine and tests.
2. Replace the hardcoded 11-branch `if-elif` event dispatching in `GameplayView._handle_ink_event` and `_handle_audio_event` with an extensible `InkEventRegistry` in `pacframework.core.registries.ink_event`.
3. Allow games and framework plugins to register custom event handlers (via story script `# EVENT:` tags and directly via Python code / `@register_ink_event`).

### 2. Functional & Technical Acceptance Criteria
- [x] **Package Renaming:**
  - Renamed `src/pacframework/core/components/` to `src/pacframework/core/registries/`.
  - Renamed `tests/functional/unit/pacframework/core/components/` to `tests/functional/unit/pacframework/core/registries/`.
  - Updated all imports via AST refactoring without breaking existing tests.
- [x] **`InkEventRegistry` Core (`pacframework.core.registries.ink_event`):**
  - Defined `InkEventHandler` protocol `Callable[..., None]` taking keyword-only arguments `(*, event_arg: str, context: Any)`.
  - Method `register_ink_event(event_name: str, handler: InkEventHandler)` and decorator `@register_ink_event(event_name)`.
  - Method `dispatch(*, event_name: str, event_arg: str, context: Any)`.
- [x] **Built-in Standard Event Handlers:**
  - Registered built-in handlers: `ADD_ITEM`, `CHANGE_SCENE`, `CAMERA_ZOOM`, `CAMERA_RESET`, `PLAY_SOUND`, `PLAY_SFX`, `PLAY_MUSIC`, `STOP_MUSIC`, `PLAY_UI`, `PLAY_JINGLE`, `PLAY_AMBIENCE`, `STOP_AMBIENCE`.
- [x] **Extensibility from Game Projects:**
  - `demo_game` can register custom story events (e.g. `SPAWN_NPC`, `SCREEN_SHAKE`) during game initialization.
- [x] **Elimination of Hardcoded Branches:**
  - Completely removed `_handle_ink_event` and `_handle_audio_event` `if-elif` chains in `gameplay_view.py`.
- [x] **Architecture Documentation Synchronization:**
  - Updated `docs/product/architecture/registry.md` to reflect `core.registries` and documented `InkEventRegistry`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Registry Location:** `pacframework.core.registries.ink_event` (singleton `ink_event_registry` and helper `register_ink_event`).
- **Context Protocol / Type:** Context passed to handler gives access to `inventory`, `ink_runner`, `scene_manager`, `camera_controller`, and `audio` (e.g. `GameplayView` or a typed context facade `InkEventContext`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed
- [x] Renamed package `src/pacframework/core/components/` to `src/pacframework/core/registries/`
- [x] Renamed test folder `tests/functional/unit/pacframework/core/components/` to `tests/functional/unit/pacframework/core/registries/`
- [x] Created `src/pacframework/core/registries/ink_event.py` (`InkEventRegistry`, `InkEventContext`, standard built-in handlers)
- [x] Updated `src/pacframework/core/registries/__init__.py` to export `ink_event_registry`, `register_ink_event`, `InkEventRegistry`, `InkEventContext`
- [x] Modified `src/pacframework/presentation/views/gameplay_view.py` to use `self.ink_event_registry.dispatch(...)` instead of hardcoded `if-elif` branches
- [x] Updated `src/pacframework/presentation/ui/protocols.py` to fix `DialogUIProtocol.show_dialog` callback type annotation
- [x] Created `tests/functional/unit/pacframework/core/registries/test_ink_event.py` (unit tests for registration and built-in dispatching)
- [x] Updated `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
- [x] Updated compliance test `tests/compliance/architecture/test_game_architecture_rules.py`
- [x] Updated architecture documentation `docs/product/architecture/registry.md`

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py`

### 2. QA Gate Execution Result
```
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework) (4609 stmts, 93% coverage)
  [PASS]  Pytest Compliance (Framework) (48/48 passed)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game) (3/3 passed)
  [PASS]  Pytest Compliance (Demo Game) (4/4 passed)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-100-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
