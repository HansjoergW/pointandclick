---
id: TASK-104
title: Refactor 4-Way and 8-Way Direction Calculation to Enum Lookup
type: task
status: planned
task_type: REFACTORING
description: Refactor angle-based if-elif angle threshold branching in entity_sprite_renderer.py and entities.py into a centralized, clean Direction.from_angle() enum method.
tags: [task, direction, geometry, refactoring, enum, math]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-104: Refactor 4-Way and 8-Way Direction Calculation to Enum Lookup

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
  - **Design & Thought Log:** [TASK-104-thoughts.md](../../../scratch/TASK-104-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-104-logs.zip](./TASK-104-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Consolidate repeated `if 45.0 <= angle_deg < 135.0 ... elif 135.0 <= angle_deg < 225.0 ...` branching in `entity_sprite_renderer.py:30` and `entities.py:219` into a single, well-tested method `Direction.from_angle(*, angle_deg: float) -> Direction` (or `Direction4.from_angle` / `Direction8.from_angle`) in geometry/navigation.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Method `Direction.from_angle`:**
  - Implement `@classmethod def from_angle(*, angle_deg: float) -> Direction` with proper normalization (`0.0 <= angle < 360.0`).
  - Correctly maps: `[45, 135) -> UP`, `[135, 225) -> LEFT`, `[225, 315) -> DOWN`, otherwise `RIGHT`.
- [ ] **Consolidation:**
  - Replace inline `if-elif` angle checks in `EntitySpriteRenderer` and `SceneEntity` with `Direction.from_angle(...)`.
- [ ] **Unit Tests:**
  - Comprehensive unit test covering edge angles (0°, 44.9°, 45.0°, 90°, 135°, 225°, 315°, 359.9°, 360°, negative angles).

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-104-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
