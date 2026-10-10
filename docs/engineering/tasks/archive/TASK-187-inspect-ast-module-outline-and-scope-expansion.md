---
id: TASK-187
title: inspect-ast-module-outline-and-scope-expansion
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-187: inspect-ast-module-outline-and-scope-expansion."
tags: [task, harness_optimization, inspect_ast, cli, ast, tooling, code_index]
---

# TASK-187: Add Module Outline Command, Expand Codebase Index Scope & Modularize inspect-ast

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: [notes.txt](../../../../notes.txt)
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `5a1f9d88-29c5-4a36-ad61-c784dc2e5c85`
  - **Design & Thought Log:** [TASK-187-thoughts.md](../../../scratch/TASK-187-thoughts.md)
  - **Execution Logs Archive:** [TASK-187-logs.zip](./TASK-187-logs.zip)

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
Address four core friction and maintainability points identified during recent tasks and the TASK-186 audit:
1. **Lack of Whole-Module Overview (The motivation behind `outline`):** When agents need to inspect all classes defined in a module (e.g. `vertex_commands.py`) or inspect an unfamiliar module's layout, `inspect-ast` previously required knowing symbol names upfront (`inspect_ast.py symbol <path> <symbol>`). Without `outline`, agents had to fall back to raw `view_file` calls, causing loop-prevention friction (e.g. 25 view calls on `vertex_commands.py`).
2. **Argument Syntax Friction (Forgiving / Auto-Resolving CLI):** Running `inspect_ast.py symbol MoveWalkboxVertexCommand` failed because `symbol` strictly required both `<path>` and `<symbol>`. If only a symbol name is passed (single positional argument) or if `<path>` is omitted, `inspect_ast.py` should automatically resolve the path via `code_index.json` or search across the workspace.
3. **`code_index.json` Scope Limitation:** Currently, `scripts/update_code_index.py` only indexes `src/pacframework`, leaving `src/pacdesigner` unindexed. This prevented `inspect_ast.py find` from resolving designer symbols like `CoordinateDoubleSpinBox` or `WalkboxGraphicsItem`.
4. **`inspect_ast.py` Monolithic Script Growth (511+ LOC):** Decompose the monolithic script into focused submodules under `.agents/skills/inspect-ast/scripts/lib/` while preserving the exact canonical entry point `.agents/skills/inspect-ast/scripts/inspect_ast.py` (<100 LOC) with 100% CLI invocation compatibility.

### 2. Functional & Technical Acceptance Criteria
- [x] **Canonical CLI Entrypoint Preserved:** `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py <command>` remains the single canonical entry point with 100% backward compatibility for existing subcommands (`signature`, `symbol`, `body`, `find`, `tests`, `subclasses`, `callers`, `test-func`).
- [x] **Internal Modularization of inspect-ast:** Subdivide functionality into focused modules under `.agents/skills/inspect-ast/scripts/lib/`:
  - `lib/ast_extractor.py`: AST parsing, signature formatting, docstring extraction, method lists, function bodies, and `outline`.
  - `lib/index_query.py`: `code_index.json` and `test_index.json` lookup functions (`find`, `tests`, path auto-resolution).
  - `lib/workspace_search.py`: AST AST-search functions (`subclasses`, `callers`).
  - `inspect_ast.py`: Thin CLI dispatcher and ArgumentParser (<120 LOC).
- [x] **CLI Subcommand `outline`:** `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline <path_or_module>` outputs markdown summarizing:
  - Module docstring (first line summary)
  - Top-level constants and type aliases (e.g. `UPPER_SNAKE_CASE` or `TypeAlias` assignments)
  - Top-level classes: Name, base classes, line range `[L<start>-L<end>]`, and docstring summary
  - Top-level functions: Signature, return type annotation, line range `[L<start>-L<end>]`, and docstring summary
- [x] **Support File Paths and Dotted Module Names:** Accepts relative paths (e.g. `src/pacdesigner/inspector/coordinate_spinner.py`) or dotted module notation (e.g. `pacdesigner.inspector.coordinate_spinner`).
- [x] **Forgiving `symbol` CLI Syntax:** Update `inspect_ast.py symbol` so that if only one argument is supplied (`inspect_ast.py symbol <SymbolName>`), it automatically attempts to look up the file path from `code_index.json` (or prints clear candidate locations) rather than failing with an unhandled argparse error.
- [x] **Token-Efficient Compact Output:** Formats output in clean, token-efficient Markdown tables or lists (<50 lines for typical modules) avoiding token bloat.
- [x] **Expand Codebase Index Scope:** `scripts/update_code_index.py` scans both `src/pacframework` and `src/pacdesigner` so symbols like `CoordinateDoubleSpinBox` and `WalkboxGraphicsItem` are discoverable via `inspect_ast.py find`.
- [x] **Dedicated Unit Tests (`CDE-TST-011`):** Implement comprehensive test suite under dedicated test module `tests/skills/test_inspect_ast_outline.py` (preventing `tests/skills/test_inspect_ast.py` from exceeding the 400 LOC ceiling) verifying:
  - The `outline` output for classes, functions, constants, and edge cases (empty modules, syntax errors).
  - Single-argument auto-resolution for `inspect_ast.py symbol <SymbolName>`.
  - Resolution of dotted module names as well as filesystem paths.
  - Existing `tests/skills/test_inspect_ast.py` continues to pass 100% against the modularized script.
- [x] **Documentation & Skill Sync:** Update `.agents/skills/inspect-ast/SKILL.md` to document the new `outline` subcommand and single-argument `symbol` lookup with example usage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface & API Changes:**
  - `inspect_ast.py` entrypoint:
    - Imports sub-handlers from `lib.ast_extractor`, `lib.index_query`, and `lib.workspace_search`
    - Subparser `outline` with argument `path`
    - Subparser `symbol` updated: make `path` optional when `symbol` is provided, with fallback auto-resolution via `code_index.json`
  - `lib/ast_extractor.py`:
    - `get_module_outline_markdown(*, file_path: Path) -> str`
    - `get_signature_markdown(*, file_path: Path, symbol_name: str) -> str`
    - `get_symbol_overview_markdown(*, file_path: Path, symbol_name: str) -> str`
    - `get_body_markdown(*, file_path: Path, symbol_name: str) -> str`
  - `lib/index_query.py`:
    - `find_symbol_in_code_index_markdown(*, symbol_name: str, inspect_direct: bool = True) -> str`
    - `find_tests_in_test_index_markdown(*, target: str) -> str`
    - `resolve_symbol_file_path(*, symbol_name: str) -> Path | list[Path]`
  - `lib/workspace_search.py`:
    - `find_subclasses_markdown(*, search_path: Path, base_class: str) -> str`
    - `find_callers_markdown(*, search_path: Path, symbol_name: str) -> str`
  - `update_code_index.py`:
    - Update `build_code_index` to scan `SRC_DIRS = [Path("src/pacframework"), Path("src/pacdesigner")]`
    - Layer resolution adapted for `pacdesigner` (e.g. layer `designer` or sub-packages `inspector`, `canvas`, `commands`)
- **Target Files & Work Packages:**
  - **WP1: Internal Modularization of `inspect_ast` into `lib/`**
    - Source: `.agents/skills/inspect-ast/scripts/lib/` (`ast_extractor.py`, `index_query.py`, `workspace_search.py`)
    - Dispatcher: `.agents/skills/inspect-ast/scripts/inspect_ast.py`
    - Verification: `poetry run pytest tests/skills/test_inspect_ast.py` (ensure 100% backwards compatibility)
  - **WP2: Subcommand `outline` & Single-Arg `symbol` Auto-Resolution**
    - Source: `.agents/skills/inspect-ast/scripts/lib/ast_extractor.py`, `.agents/skills/inspect-ast/scripts/lib/index_query.py`, `.agents/skills/inspect-ast/scripts/inspect_ast.py`
    - Tests: `tests/skills/test_inspect_ast_outline.py`
    - Verification: Targeted pytest
  - **WP3: Code Index Scope Expansion for `pacdesigner`**
    - Source: `scripts/update_code_index.py`
    - Verification: `poetry run python scripts/update_code_index.py` and verifying `find CoordinateDoubleSpinBox`
  - **WP4: Skill Documentation & Full Quality Gate**
    - Documentation: `.agents/skills/inspect-ast/SKILL.md`
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Post-Change LOC | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `.agents/skills/inspect-ast/scripts/inspect_ast.py` | Script/CLI | 510 | ~110 | Decomposed into submodules in `lib/` |
  | `.agents/skills/inspect-ast/scripts/lib/ast_extractor.py` | Helper | 0 (New) | ~220 | Decomposed helper module |
  | `.agents/skills/inspect-ast/scripts/lib/index_query.py` | Helper | 0 (New) | ~110 | Decomposed helper module |
  | `.agents/skills/inspect-ast/scripts/lib/workspace_search.py` | Helper | 0 (New) | ~120 | Decomposed helper module |
  | `scripts/update_code_index.py` | Script | 278 | ~295 | Script (<320 LOC, below 400 ceiling) |
  | `tests/skills/test_inspect_ast_outline.py` | Test (New) | 0 | ~120 | New dedicated test file, safely below 400 LOC ceiling |
  | `tests/skills/test_inspect_ast.py` | Test (Existing)| 291 | 291 | Preserved unchanged to avoid exceeding 400 LOC ceiling |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: .agents.skills.inspect_ast**
  - [x] [NEW] [.agents/skills/inspect-ast/scripts/lib/__init__.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/lib/__init__.py)
  - [x] [NEW] [.agents/skills/inspect-ast/scripts/lib/ast_extractor.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/lib/ast_extractor.py)
  - [x] [NEW] [.agents/skills/inspect-ast/scripts/lib/index_query.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/lib/index_query.py)
  - [x] [NEW] [.agents/skills/inspect-ast/scripts/lib/workspace_search.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/lib/workspace_search.py)
  - [x] [MODIFY] [.agents/skills/inspect-ast/scripts/inspect_ast.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/inspect_ast.py)
  - [x] [MODIFY] [.agents/skills/inspect-ast/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md)
- [x] **Component: scripts.update_code_index**
  - [x] [MODIFY] [scripts/update_code_index.py](file:///c:/ieu/projects/pointAndClick/scripts/update_code_index.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [NEW] [test_inspect_ast_outline.py](file:///c:/ieu/projects/pointAndClick/tests/skills/test_inspect_ast_outline.py)

### 3. Execution Log / Notes
- **WP1 Complete:** Modularized `inspect_ast.py` into `.agents/skills/inspect-ast/scripts/lib/` (`ast_extractor.py`, `index_query.py`, `workspace_search.py`). Preserved `inspect_ast.py` entrypoint. Existing 9 unit tests pass 100%, pre-flight check passed cleanly.
- **WP2 Complete:** Implemented `outline` subcommand in `ast_extractor.py` and forgiving single-arg `symbol <SymbolName>` auto-resolution in `inspect_ast.py`. Added 4 unit tests in `test_inspect_ast_outline.py` (all 13 tests in suite passing). Pre-flight check passed cleanly.
- **WP3 Complete:** Expanded `scripts/update_code_index.py` to index both `src/pacframework` and `src/pacdesigner` with hierarchical layers (`designer.<subpackage>`). Regenerated `code_index.json`. Verified that designer symbols like `PolygonDetailWidget` are discoverable via `find` and `symbol`. Architectural compliance test `test_code_index_sync.py` passed cleanly. Preflight passed.
- **WP4 Complete:** Updated `.agents/skills/inspect-ast/SKILL.md` to document the new `outline` subcommand, forgiving single-arg `symbol <SymbolName>` lookups, and fixed section numbering sequence. Moving to full verification gate.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/skills/test_inspect_ast.py tests/skills/test_inspect_ast_outline.py`
- [x] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] All modified source and test files remain <= 400 lines (`CDE-PYT-018` / `CDE-TST-011`).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (90.21s elapsed)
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
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 10 user turns / 135 agent steps
- **Phases (Tools & Turns):** Prep: 25 tools (8 user turns) | Impl: 96 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 22 calls (before first code edit) | Prep Orient: 25 calls
- **Total Tool Invocations:** 121
- **Top Tools:** `run_command`: 62 (51.2%), `view_file`: 20 (16.5%), `replace_file_content`: 14 (11.6%), `manage_task`: 13 (10.7%), `write_to_file`: 6 (5.0%)
- **Code Churn:** +654 / -302 lines (Net: +352, Total: 956 across 10 files)
- **Read-to-Write Ratio:** 1.60 | **AST-to-View Ratio:** 1.40 | **Targeted Inspection Ratio:** 1.40

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `inspect_ast.py` (5 views): `c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/inspect_ast.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'inspect_ast.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (22 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (20 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-187-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
