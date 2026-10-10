---
id: TASK-187
title: inspect-ast-module-outline-and-scope-expansion
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-187: inspect-ast-module-outline-and-scope-expansion."
tags: [task, harness_optimization, inspect_ast, cli, ast, tooling, code_index]
---

# TASK-187: Add Module Outline Command & Expand Codebase Index Scope in inspect-ast

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: [notes.txt](../../../../notes.txt)
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `28a2dfec-6a86-407b-8eb3-bec20b6a93bb`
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
Address three core friction points identified during the execution and efficiency audit of TASK-186:
1. **Lack of Whole-Module Overview (The motivation behind `outline`):** When agents need to inspect all classes defined in a module (e.g. `vertex_commands.py`) or inspect an unfamiliar module's layout, `inspect-ast` previously required knowing symbol names upfront (`inspect_ast.py symbol <path> <symbol>`). Without `outline`, agents had to fall back to raw `view_file` calls, causing loop-prevention friction (e.g. 25 view calls on `vertex_commands.py`).
2. **Argument Syntax Friction (Forgiving / Auto-Resolving CLI):** Running `inspect_ast.py symbol MoveWalkboxVertexCommand` failed because `symbol` strictly required both `<path>` and `<symbol>`. If only a symbol name is passed (single positional argument) or if `<path>` is omitted, `inspect_ast.py` should automatically resolve the path via `code_index.json` or search across the workspace.
3. **`code_index.json` Scope Limitation:** Currently, `scripts/update_code_index.py` only indexes `src/pacframework`, leaving `src/pacdesigner` unindexed. This prevented `inspect_ast.py find` from resolving designer symbols like `CoordinateDoubleSpinBox` or `WalkboxGraphicsItem`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **CLI Subcommand `outline`:** `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py outline <path_or_module>` outputs markdown summarizing:
  - Module docstring (first line summary)
  - Top-level constants and type aliases (e.g. `UPPER_SNAKE_CASE` or `TypeAlias` assignments)
  - Top-level classes: Name, base classes, line range `[L<start>-L<end>]`, and docstring summary
  - Top-level functions: Signature, return type annotation, line range `[L<start>-L<end>]`, and docstring summary
- [ ] **Support File Paths and Dotted Module Names:** Accepts relative paths (e.g. `src/pacdesigner/inspector/coordinate_spinner.py`) or dotted module notation (e.g. `pacdesigner.inspector.coordinate_spinner`).
- [ ] **Forgiving `symbol` CLI Syntax:** Update `inspect_ast.py symbol` so that if only one argument is supplied (`inspect_ast.py symbol <SymbolName>`), it automatically attempts to look up the file path from `code_index.json` (or prints clear candidate locations) rather than failing with an unhandled argparse error.
- [ ] **Token-Efficient Compact Output:** Formats output in clean, token-efficient Markdown tables or lists (<50 lines for typical modules) avoiding token bloat.
- [ ] **Expand Codebase Index Scope:** `scripts/update_code_index.py` scans both `src/pacframework` and `src/pacdesigner` so symbols like `CoordinateDoubleSpinBox` and `WalkboxGraphicsItem` are discoverable via `inspect_ast.py find`.
- [ ] **Unit Tests:** Comprehensive test suite under `tests/functional/unit/skills/test_inspect_ast.py` verifying:
  - The `outline` output for classes, functions, constants, and edge cases (empty modules, syntax errors).
  - Single-argument auto-resolution for `inspect_ast.py symbol <SymbolName>`.
- [ ] **Documentation & Skill Sync:** Update `.agents/skills/inspect-ast/SKILL.md` to document the new `outline` subcommand and single-argument `symbol` lookup with example usage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface & API Changes:**
  - `inspect_ast.py`:
    - New function `get_module_outline_markdown(*, file_path: Path) -> str`
    - Subparser `outline` with argument `path`
    - Subparser `symbol` updated: make `path` optional when `symbol` is provided, with fallback auto-resolution via `code_index.json`
  - `update_code_index.py`:
    - Update `build_code_index` to scan `SRC_DIRS = [Path("src/pacframework"), Path("src/pacdesigner")]`
    - Layer resolution adapted for `pacdesigner` (e.g. layer `designer` or sub-packages `inspector`, `canvas`, `commands`)
- **Target Files & Work Packages:**
  - **WP1: CLI Subcommand `outline` in inspect_ast.py**
    - Source: `.agents/skills/inspect-ast/scripts/inspect_ast.py`
    - Tests: `tests/functional/unit/skills/test_inspect_ast.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Code Index Scope Expansion for pacdesigner**
    - Source: `scripts/update_code_index.py`
    - Verification: `poetry run python scripts/update_code_index.py` and verifying `find CoordinateDoubleSpinBox`
  - **WP3: Skill Documentation & Quality Gate**
    - Documentation: `.agents/skills/inspect-ast/SKILL.md`
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `.agents/skills/inspect-ast/scripts/inspect_ast.py` | Script/CLI | 511 | +60 | Standalone CLI script (skills/scripts exempt from CDE-PYT-018, kept focused) |
  | `scripts/update_code_index.py` | Script | 279 | +25 | Script (<320 LOC) |
  | `tests/functional/unit/skills/test_inspect_ast.py` | Test | ~180 | +50 | Stays ~230 LOC (below 400 ceiling) |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: .agents.skills.inspect_ast**
  - [MODIFY] [.agents/skills/inspect-ast/scripts/inspect_ast.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/inspect_ast.py)
  - [MODIFY] [.agents/skills/inspect-ast/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md)
- [ ] **Component: scripts.update_code_index**
  - [MODIFY] [scripts/update_code_index.py](file:///c:/ieu/projects/pointAndClick/scripts/update_code_index.py)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] [test_inspect_ast.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/skills/test_inspect_ast.py)

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/skills/test_inspect_ast.py`
- [ ] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] All modified source and test files remain <= 400 lines (`CDE-PYT-018` / `CDE-TST-011`).

### 3. Test & Verification Output
```bash
# Will be recorded upon successful execution
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** [Files inspected >= 4 times]
- **Inspection Loops:** [Repeated identical view ranges or redundant AST queries]

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-187-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
