---
id: TASK-101
title: Implement Hotspot Action Dispatcher and Prefix Registry
type: task
status: ready_to_implement
task_type: REFACTORING
description: Replace hardcoded action prefix if-elif branching in gameplay_view.py with an extensible HotspotActionRegistry supporting modular prefix handlers and default fallback.
tags: [task, hotspot, interactions, action-dispatcher, registry, refactoring]
conversation_id: "3e4ef0b5-1db2-4e86-96c7-aa3e918cf5ac"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-101: Implement Hotspot Action Dispatcher and Prefix Registry

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `3e4ef0b5-1db2-4e86-96c7-aa3e918cf5ac`
  - **Design & Thought Log:** [TASK-101-thoughts.md](../../../scratch/TASK-101-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-101-logs.zip](./TASK-101-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor hotspot action execution (`GameplayView._execute_hotspot_action`) from an inline `if-elif` prefix chain into a modular, extensible `HotspotActionRegistry` located in `pacframework.core.registries.hotspot_action` following the established `InkEventRegistry` design pattern.

### 2. Functional & Technical Acceptance Criteria
- [ ] **`HotspotActionContext` Protocol:**
  - Define runtime-checkable protocol `HotspotActionContext` in `pacframework.core.registries.hotspot_action` with required subsystem properties (`scene_manager`, `cutscene_runner`, `dialog_ui`, `audio`, `config`) and methods (`change_scene`, `trigger_dialog_or_knot`, `_resolve_audio_path`).
- [ ] **`HotspotActionRegistry` in `pacframework.core.registries.hotspot_action`:**
  - Support registering prefix handlers via `register(*, prefix: str, handler: HotspotActionHandler | None = None)`.
  - Decorator support `@register_hotspot_action(prefix="cutscene:")`.
  - Prefix matching and automatic stripping of prefix for `action_arg` (e.g. `cutscene:intro` -> prefix `cutscene:`, arg `intro`).
  - Support for a customizable `default_handler` (fallback when no prefix matches).
  - Dispatch method `dispatch(*, action_payload: str, context: HotspotActionContext, speaker_name: str | None = None) -> bool`.
- [ ] **Built-in Handlers in `hotspot_action.py`:**
  - `cutscene:`: Starts cutscene via `context.cutscene_runner` if defined on current scene.
  - `ink:`: Triggers Ink knot/dialog via `context.trigger_dialog_or_knot`.
  - `change_scene:`: Switches scene via `context.change_scene`.
  - `audio:`: Handles sub-actions (`play_sound:`, `play_music:`, `stop_music`, `play_ui:`).
  - Default Fallback Handler: Displays dialogue text via `context.dialog_ui.show_dialog(text=action_payload, speaker=speaker_name)`.
- [ ] **Clean Integration in `gameplay_view.py`:**
  - `GameplayView._execute_hotspot_action` delegates execution to `hotspot_action_registry.dispatch(action_payload=action_payload, context=self, speaker_name=speaker_name)`.
  - Export new symbols in `pacframework.core.registries.__init__.py`.
- [ ] **Architecture Documentation Synchronization:**
  - Update `docs/product/architecture/registry.md` with `HotspotActionRegistry` specification, handler table, and usage examples.
- [ ] **Unit & Compliance Testing:**
  - Dedicated unit tests under `tests/functional/unit/pacframework/core/registries/test_hotspot_action.py`.
  - All existing `GameplayView` hotspot tests and compliance checks remain green.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Module Path:** `src/pacframework/core/registries/hotspot_action.py`
- **Global Singleton:** `hotspot_action_registry = HotspotActionRegistry(name="hotspot_action")`
- **Helper Function:** `register_hotspot_action(*, prefix: str, handler: HotspotActionHandler | None = None)`
- **Handler Signature:** `Callable[..., None]` with keyword arguments `(*, action_arg: str, full_payload: str, context: Any, speaker_name: str | None = None, **kwargs: Any)`.
- **Dispatcher Logic:**
  1. Iterate registered prefix handlers (sorted by descending prefix length to support specific multi-part prefixes).
  2. If `action_payload.startswith(prefix)`: extract `action_arg = action_payload[len(prefix):].strip()` and execute handler.
  3. If no prefix matches, execute `default_handler(full_payload=action_payload, action_arg=action_payload, context=context, speaker_name=speaker_name)`.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-101-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
