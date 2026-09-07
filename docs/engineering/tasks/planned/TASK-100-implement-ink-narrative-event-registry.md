---
id: TASK-100
title: Implement Ink Narrative Event Handler Registry
type: task
status: planned
task_type: REFACTORING
description: Decouple Ink narrative story tags and events from hardcoded if-elif branches in gameplay_view.py into an extensible, pluggable InkEventHandlerRegistry.
tags: [task, ink, narrative, event-registry, refactoring, gameplay-view]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-100: Implement Ink Narrative Event Handler Registry

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
  - **Design & Thought Log:** [TASK-100-thoughts.md](../../../scratch/TASK-100-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-100-logs.zip](./TASK-100-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace the hardcoded 11-branch `if-elif` event dispatching in `GameplayView._handle_ink_event` and `_handle_audio_event` with an extensible `InkEventRegistry`. This allows games and framework plugins to register custom event handlers (both via story script `# EVENT:` tags and directly via code).

### 2. Functional & Technical Acceptance Criteria
- [ ] **`InkEventRegistry` Core:**
  - Define `InkEventHandler` protocol `Callable[[str, "GameplayView"], None]`.
  - Method `register_event(event_name: str, handler: InkEventHandler)`.
  - Method `dispatch(event_name: str, event_arg: str, context: GameplayView)`.
- [ ] **Built-in Standard Event Handlers:**
  - Register built-in handlers: `ADD_ITEM`, `CHANGE_SCENE`, `CAMERA_ZOOM`, `CAMERA_RESET`, `PLAY_SOUND`, `PLAY_SFX`, `PLAY_MUSIC`, `STOP_MUSIC`, `PLAY_UI`, `PLAY_JINGLE`, `PLAY_AMBIENCE`, `STOP_AMBIENCE`.
- [ ] **Extensibility from Game Projects:**
  - `demo_game` can register custom story events (e.g. `SPAWN_NPC`, `SCREEN_SHAKE`) during game initialization.
- [ ] **Elimination of Hardcoded Branches:**
  - Completely remove `_handle_ink_event` and `_handle_audio_event` `if-elif` chains in `gameplay_view.py`.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-100-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
