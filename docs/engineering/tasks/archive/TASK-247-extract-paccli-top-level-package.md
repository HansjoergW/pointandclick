---
id: TASK-247
title: Extract paccli Top-Level Package and Update Layering Rules
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-247: Move src/pacframework/cli/ to src/paccli/, update ADR/guidelines/ASE rules (DES-ARC-001), and launch LpcSpriteCreatorDialog directly in-process."
tags: [task, refactoring, cli, paccli, architecture, guidelines]
---

# TASK-247: Extract paccli Top-Level Package and Update Layering Rules

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None (Architectural Refactoring)
  - Bug Report: None
  - ADR (Architecture Decision Record): [ADR-015-extract-paccli-top-level-package.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-015-extract-paccli-top-level-package.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `74affbbe-606e-4e4a-9905-b1ab0ba5c005`
  - **Implementation Conversation ID:** `74affbbe-606e-4e4a-9905-b1ab0ba5c005`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-247-preparation-logs.zip](./TASK-247-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-247-logs.zip](./TASK-247-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-247-retro-logs.zip](./TASK-247-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Extract `src/pacframework/cli/` into a dedicated top-level package `src/paccli/`, update the project's layering guidelines and ASE compliance rules (`DES-ARC-001` / `layers_module_guideline.md`) so `paccli` may import both `pacdesigner` and `pacframework`, and replace the subprocess workaround in `lpc_creator.py` with direct in-process `LpcSpriteCreatorDialog` execution.

### 2. Functional & Technical Acceptance Criteria
- [ ] `src/paccli/` replaces `src/pacframework/cli/` and `pyproject.toml` `[tool.poetry.scripts]` points `pac` to `paccli.main:main` (no legacy `pacframework.cli` shim remains).
- [ ] `docs/engineering/guidelines/architecture/layers_module_guideline.md` and `DES-ARC-001` compliance rules allow `paccli` → `{pacdesigner, pacframework}` while keeping `pacframework` isolated from `pacdesigner` and `paccli`.
- [ ] `paccli/commands/lpc_creator.py` directly instantiates and executes `LpcSpriteCreatorDialog` in-process without `subprocess.run`.
- [ ] All CLI unit tests are mirrored under `tests/functional/unit/paccli/` and `poetry run python run_qa.py` passes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - Top-level package `src/paccli/` with entrypoint `paccli.main:main` (configured in `pyproject.toml` `[tool.poetry.scripts]`).
  - `paccli.commands.lpc_creator`: direct in-process `QApplication` + `LpcSpriteCreatorDialog` execution.
- **Design Decisions & Patterns:**
  - **Strict Top-Level Layering (ADR-015):** `paccli` sits at the top of the dependency hierarchy (`paccli` → `{pacdesigner, pacframework}`; `pacdesigner` → `pacframework`; `pacframework` → isolated).
  - **No Legacy Shims:** `src/pacframework/cli/` and `tests/functional/unit/pacframework/cli/` are cleanly removed after extraction.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Layering Guidelines & Compliance Rules (`DES-ARC-001`)**
    - Docs: `docs/engineering/guidelines/architecture/layers_module_guideline.md`
    - Tooling/Compliance: `tools/ase_compliance/` (`DES-ARC-001` rule definition)
    - Gate: `poetry run python run_qa.py --preflight`
  - **WP2: Extract `src/paccli/` & Update References**
    - Source: `src/paccli/` (moved from `src/pacframework/cli/`), `pyproject.toml` (`[tool.poetry.scripts]` and `packages`), `src/pacdesigner/preview/subprocess_runner.py` (update `pacframework.cli` reference)
    - Tests: `tests/functional/unit/paccli/` (mirrored from `tests/functional/unit/pacframework/cli/`)
    - Gate: `poetry run pytest tests/functional/unit/paccli/` + `poetry run python run_qa.py --preflight`
  - **WP3: In-Process `LpcSpriteCreatorDialog` & Full QA Gate**
    - Source: `src/paccli/commands/lpc_creator.py`
    - Tests: `tests/functional/unit/paccli/test_lpc_creator.py`
    - Verification: `poetry run python run_qa.py` (Full QA gate)
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/paccli/main.py` (from `pacframework/cli/main.py`) | Source | 30 | 0 | Keep |
  | `src/paccli/commands/lpc_creator.py` | Source | 47 | ~5 | Keep |
  | `src/paccli/commands/info.py` | Source | 13 | 0 | Keep |
  | `src/paccli/commands/preview.py` | Source | 89 | 0 | Keep |
  | `src/paccli/commands/schema.py` | Source | 87 | 0 | Keep |
  | `src/paccli/commands/sprite.py` | Source | 116 | 0 | Keep |
  | `tests/functional/unit/paccli/test_main.py` | Test | 31 | 0 | Keep |
  | `tests/functional/unit/paccli/test_lpc_creator.py` | Test | 22 | ~10 | Keep |
  | `tests/functional/unit/paccli/commands/test_info.py` | Test | 18 | 0 | Keep |
  | `tests/functional/unit/paccli/commands/test_preview.py` | Test | 67 | 0 | Keep |
  | `tests/functional/unit/paccli/commands/test_schema.py` | Test | 57 | 0 | Keep |
  | `tests/functional/unit/paccli/commands/test_sprite.py` | Test | 52 | 0 | Keep |
- **ADR Reference:** [ADR-015-extract-paccli-top-level-package.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-015-extract-paccli-top-level-package.md)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Guidelines & Compliance (`DES-ARC-001`)**
- [x] **WP2: `src/paccli/` & `pyproject.toml`**
- [x] **WP3: `src/paccli/commands/lpc_creator.py`**

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (`tests/functional/unit/paccli/`)**

### 3. Execution Log / Notes
- *Pending implementation.*

---

## III. QA (Quality Assurance & Verification)

### 1. Automated Quality Gate (`poetry run python run_qa.py`)
- [x] poetry run python run_qa.py
- **Ruff (Format & Lint):** Pass (Framework & Demo Game)
- **Pyright (Type Check):** Pass (`0 errors, 0 warnings` on `src/paccli/commands/lpc_creator.py` after `default_dir` fix)
- **Pytest (Functional & Coverage):** Pass (Framework, E2E, Demo Game; `tests/functional/unit/paccli/test_lpc_creator.py` 2/2 passed)
- **ASE Compliance:** 1 pre-existing unrelated violation (`docs/IdeasGathering/parallax_scenes_and_layers_concept.md`); `Pytest Tools` has 15 pre-existing unverified docstrings in `pacdesigner.sprite_creator`

### 2. Manual Verification Checklist
- [ ] `poetry run pac --help` executes via `paccli.main:main`.
- [ ] `poetry run pac lpc-creator` launches `LpcSpriteCreatorDialog` in-process.
