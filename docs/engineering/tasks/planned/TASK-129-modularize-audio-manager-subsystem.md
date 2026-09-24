---
id: TASK-129
title: Modularize AudioManager into Dedicated Sound Subsystem Controllers
type: task
status: planned
task_type: REFACTORING
description: Decompose audio_manager.py into focused sound subsystem controllers (emitter tracking, transition/fade controller, core sound engine) and reduce audio_manager module size strictly below 400 lines.
tags: [task, refactoring, audio, sound, emitter-tracking, fade-controller, audio-manager]
conversation_id: "72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-129: Modularize AudioManager into Dedicated Sound Subsystem Controllers

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-129-logs.zip](./TASK-129-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.

- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Decompose `src/pacframework/core/audio/audio_manager.py` (522 lines) into cohesive, granular controllers adhering to single-responsibility principles. Separate positional emitter tracking, volume fading / scene audio transitions, and core sound playback into distinct controllers. Reduce `audio_manager.py` strictly below 400 lines and remove the final legacy entry from the compliance whitelist.

### 2. Functional & Technical Acceptance Criteria
- [ ] `audio_manager.py` and all newly extracted audio submodules strictly adhere to `<= 400` lines of code.
- [ ] Granular balance:
  - Audio emitter tracking (panning, attenuation based on listener distance) is encapsulated in an emitter tracking controller/service.
  - Fade-in, fade-out, crossfades, and scene audio transition scheduling are encapsulated in an audio transition/fade controller.
  - `AudioManager` acts as the unified facade orchestrating sound effects, music playback, emitters, and channel master volumes.
- [ ] Whitelist in `tests/compliance/code/test_module_size.py` is reduced to 0 (or the whitelist test is updated to assert zero legacy exceptions).
- [ ] Full audio functional test suite passes (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition:**
  - `pacframework/core/audio/emitter_tracker.py`: Calculates distance, panning, and listener attenuation for spatial audio emitters.
  - `pacframework/core/audio/fade_controller.py`: Manages delta-time fade transitions and curve interpolation.
  - `pacframework/core/audio/audio_manager.py`: High-level facade for bus integration, sound playback, and config loading.
- **Target Files & Work Packages:**
  - WP1: Extract `emitter_tracker.py` and spatial calculations.
  - WP2: Extract `fade_controller.py` transition logic.
  - WP3: Streamline `audio_manager.py` facade.
  - WP4: Eliminate remaining whitelist entry in `test_module_size.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Audio Subsystem**
  - [NEW] `src/pacframework/core/audio/emitter_tracker.py`
  - [NEW] `src/pacframework/core/audio/fade_controller.py`
  - [MODIFY] `src/pacframework/core/audio/audio_manager.py`

#### Test Code Changes
- [ ] **Compliance & Audio Tests**
  - [MODIFY] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/core/audio/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Whitelist completely cleared.
- [ ] All modules <= 400 lines.

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-129-logs.zip`.
- [ ] Update metadata and archive task file.
