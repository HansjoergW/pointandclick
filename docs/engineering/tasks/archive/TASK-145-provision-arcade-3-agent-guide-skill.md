---
id: TASK-145
title: Provision Arcade 3.x Agent Guide Skill & Dynamic API Inspector
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: Create a specialized local agent skill 'arcade-guide' with curated reference sheets for Arcade 3.x paradigms (Canvas, Shapes, Camera2D, GUI, Text, Events), version-pinned online docs, and a dynamic CLI inspection helper (--doc, --source) to eliminate API hallucination and signature mismatch errors during development.
tags: [task, skill, arcade, tooling, developer-experience]
conversation_id: "b55ca924-d224-49c5-bdc6-28ae800101c1"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-145: Provision Arcade 3.x Agent Guide Skill & Dynamic API Inspector

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `529879df-1ca5-4a6e-9eb2-d4f6c7d5541d`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-145-logs.zip](./TASK-145-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Arcade 3.x (currently pinned to `v3.3.3` in the environment) introduced breaking API changes compared to Arcade 2.x (e.g. `arcade.draw_rect_filled` requiring `arcade.types.Rect` instead of loose coordinates, `Camera2D` replacing `set_viewport`, new `arcade.gui` hierarchies). Because LLM base models possess predominant pre-training data on Arcade 2.x, agents regularly hallucinate deprecated parameter names and signatures during feature implementation (as observed in TASK-143).
This task provisions:
1. A dedicated local skill `.agents/skills/arcade-guide/` with:
   - High-leverage description to ensure reliable model triggering whenever rendering, viewports, or GUI are mentioned.
   - Version-pinned canonical documentation links for Arcade v3.3.3.
   - Progressive disclosure reference sheets under `references/` (`drawing_and_shapes.md`, `camera_and_viewport.md`, `gui_and_widgets.md`, `arcade2_vs_arcade3_migration.md`).
2. A lightweight CLI introspection tool `scripts/inspect_arcade.py` that queries exact parameter signatures, types, docstrings (`--doc`), and live source code (`--source`) directly from the installed `arcade` package in milliseconds.
3. Automated unit tests under `tests/skills/test_arcade_guide.py` verifying the CLI inspector and skill integrity.
4. Integration into the `analyze-task-efficiency` audit pipeline to track skill consultation and `inspect_arcade.py` invocations.

### 2. Functional & Technical Acceptance Criteria
- [x] Local skill `.agents/skills/arcade-guide/SKILL.md` is registered and documents:
  - Exact version specification (Arcade 3.3.3) and official version-pinned documentation links:
    - Version Documentation Root: `https://api.arcade.academy/en/3.3.3/`
    - Quick Index (All Symbols & Classes): `https://api.arcade.academy/en/3.3.3/api_docs/quick_index.html`
    - API Reference Index: `https://api.arcade.academy/en/3.3.3/api_docs/index.html`
    - Programming Guide Index: `https://api.arcade.academy/en/3.3.3/programming_guide/index.html`
    - Drawing Primitives: `https://api.arcade.academy/en/3.3.3/programming_guide/drawing_primitives.html`
    - Camera & Viewports: `https://api.arcade.academy/en/3.3.3/programming_guide/cameras.html`
    - GUI System Guide: `https://api.arcade.academy/en/3.3.3/programming_guide/gui/index.html`
  - High-level overview and pointers to modular reference documents in `references/`.
- [x] Modular reference sheets under `.agents/skills/arcade-guide/references/`:
  - `drawing_and_shapes.md`: `Rect`, `LRBT`, `XYWH`, `draw_rect_*`, `draw_circle_*`, `draw_line`, `draw_polygon_*`.
  - `camera_and_viewport.md`: `arcade.camera.Camera2D`, `use()`, `project()`, `unproject()`, window sizing.
  - `gui_and_widgets.md`: `arcade.gui.UIManager`, `UIWidget`, `UIBoxLayout`, events.
  - `arcade2_vs_arcade3_migration.md`: Direct side-by-side anti-pattern comparison (Hallucinated Arcade 2.x vs. Correct Arcade 3.x).
- [x] CLI tool `.agents/skills/arcade-guide/scripts/inspect_arcade.py` supports:
  - Looking up arbitrary symbols: e.g. `poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py arcade.draw_rect_filled`
  - Outputting exact signature, parameter kinds, default values, type hints.
  - `--doc`: Prints clean full docstrings extracted from the installed package.
  - `--source`: Prints the live Python source code of functions/classes via `inspect.getsource`.
  - `--list`: Lists module sub-members (e.g. `... inspect_arcade.py arcade.camera --list`).
- [x] Tracking & Audit Integration:
  - `.agents/skills/analyze-task-efficiency/scripts/log_parser.py` tracks `inspect_arcade.py` in script executions and `arcade-guide` in skill consultations.
  - `.agents/AGENTS.md` includes explicit directives under Section 6/8 reminding agents to use `arcade-guide` and `inspect_arcade.py` when touching rendering or view logic.
- [x] Unit tests in `tests/skills/test_arcade_guide.py` and `tests/skills/test_analyze_task_efficiency.py` pass.
- [x] Verification via `poetry run python run_qa.py` passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Skill Layout
- `.agents/skills/arcade-guide/SKILL.md`: Main entrypoint with progressive disclosure links.
- `.agents/skills/arcade-guide/references/`:
  - `drawing_and_shapes.md`
  - `camera_and_viewport.md`
  - `gui_and_widgets.md`
  - `arcade2_vs_arcade3_migration.md`
- `.agents/skills/arcade-guide/scripts/inspect_arcade.py`: Standalone CLI script importing `arcade` and using Python standard `inspect` module.

#### B. CLI Tool Specification
Command syntax:
```bash
poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py <symbol_path> [--doc] [--source] [--list]
```
Outputs formatted plain text:
- **Symbol:** Full dotted path
- **Type:** Function / Class / Module
- **Signature:** `(param1: type, *, kwarg: type = default) -> return_type`
- **Parameters Table:** Param name, kind (POS_OR_KW, KW_ONLY, VAR_POSITIONAL), default, annotation
- **Docstring Summary / Full Docstring:** (when `--doc` or default summary)
- **Source Code:** (when `--source`)

#### C. Work Packages
- **WP1: Implement Dynamic Arcade API Inspector & Tests**
  - Targets:
    - `.agents/skills/arcade-guide/scripts/inspect_arcade.py`
    - `tests/skills/test_arcade_guide.py`
- **WP2: Author Arcade 3.x Reference Guides (SKILL.md & references/) & Agent Directives**
  - Targets:
    - `.agents/skills/arcade-guide/SKILL.md`
    - `.agents/skills/arcade-guide/references/*.md`
    - `.agents/AGENTS.md` (Add mandate for Arcade 3.x verification via `inspect_arcade.py`)
- **WP3: Efficiency Audit Integration**
  - Targets:
    - `.agents/skills/analyze-task-efficiency/scripts/log_parser.py` (Add `inspect_arcade.py` to tracked scripts)
    - `tests/skills/test_analyze_task_efficiency.py` (Verify tracking)
- **WP4: Verification & Quality Gate**
  - Run `poetry run python run_qa.py` to ensure all tests pass and formatting/types are compliant.

---

## II. HOW (Execution & Implementation Log)

### 1. Pre-Flight Verification
- Clean workspace check: `git status --porcelain` passed (only notes.txt uncommitted before task start).
- Branch: Created and switched to `feat/task-145-arcade-guide-skill`.

### 2. Implementation Steps
- [x] WP1: Implement CLI inspector script `.agents/skills/arcade-guide/scripts/inspect_arcade.py` supporting symbols, signatures, parameter kinds, `--doc`, `--source`, and `--list`.
- [x] WP1: Implement unit test suite `tests/skills/test_arcade_guide.py` validating symbol resolution, signature formatting, doc extraction, and source inspection.
- [x] WP2: Author `.agents/skills/arcade-guide/SKILL.md` with version-pinned links for Arcade 3.3.3 (Quick Index, API index, Programming Guide).
- [x] WP2: Author progressive disclosure reference sheets:
  - `references/drawing_and_shapes.md`
  - `references/camera_and_viewport.md`
  - `references/gui_and_widgets.md`
  - `references/arcade2_vs_arcade3_migration.md`
- [x] WP2: Add Arcade 3.x Ground-Truth and Mandatory Skill Consultation directives to `.agents/AGENTS.md` (Section 6).
- [x] WP3: Update `.agents/skills/analyze-task-efficiency/scripts/log_parser.py` to track `inspect_arcade.py` and `arcade-guide` skill consultations.
- [x] WP3: Extend efficiency tests in `tests/skills/test_analyze_task_efficiency.py` and split heuristics into `tests/skills/test_analyze_task_efficiency_heuristics.py` to enforce rule `CDE-TST-011` (<400 lines).
- [x] WP4: Run full QA gate `poetry run python run_qa.py`.

### 3. Execution Log / Notes
- Successfully tested `inspect_arcade.py` against `arcade.draw_rect_filled`, `arcade.camera.Camera2D`, and `arcade.types`.
- Verified `test_test_module_size.py` passes after extracting heuristics tests to `tests/skills/test_analyze_task_efficiency_heuristics.py`.
- Formatted and linted all files with Ruff and Pyright.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run pytest tests/skills/test_arcade_guide.py -v` (6 passed)
- [x] `poetry run pytest tests/skills/test_analyze_task_efficiency.py tests/skills/test_analyze_task_efficiency_heuristics.py -v` (11 passed)
- [x] `poetry run python run_qa.py --preflight` (PASSED)
- [x] `poetry run python run_qa.py` (FULL QA PASSED)

### 2. Compliance Check
- [x] All compliance checks pass (Framework & Demo Game).
- [x] Test module size limit rule `CDE-TST-011` adhered to (<400 lines).
- [x] Pyright standard type check: 0 errors, 0 warnings.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - FULL QA CHECK
========================================================================
  SUMMARY (73.06s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip execution log to `TASK-145-logs.zip`.
- [ ] Finalize task and update index.
